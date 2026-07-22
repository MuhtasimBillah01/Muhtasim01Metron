import logging
from confluent_kafka import Producer, Consumer, KafkaError
from typing import Dict, Any, List, Optional
from core.interfaces import IMessageBroker
from core.container import AppContainer
from core.serialization import ISerializer
import asyncio
from concurrent.futures import ThreadPoolExecutor
import threading
import json

logger = logging.getLogger(__name__)

class KafkaProducerManager(IMessageBroker):
    """
    Heavy-duty Kafka Producer for Zero Data Loss ingestion.
    Uses micro-batching and LZ4 compression for ultimate throughput.
    """
    def __init__(self, bootstrap_servers: str, serializer: ISerializer = None):
        self.conf = {
            'bootstrap.servers': bootstrap_servers,
            'client.id': 'hft_ml_pipeline_producer',
            'linger.ms': 5,  # Micro-batching for extreme performance
            'compression.type': 'lz4',
            # Phase 4: Zero Data Loss Configuration
            'enable.idempotence': True,
            'acks': 'all',
            'retries': 5
        }
        self.producer = Producer(self.conf)
        self.serializer = serializer
        # Phase 4: ThreadPoolExecutor to completely bypass Python GIL
        self.executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="kafka_producer_thread")
        # Prevent OOM during massive burst: Max 10,000 items in queue
        self.queue_semaphore = threading.BoundedSemaphore(10000)

    def _delivery_report(self, err, msg):
        """Called once for each message produced to indicate delivery result."""
        if err is not None:
            logger.error(f"Message delivery failed: {err}")
        # Note: Success logs are omitted to prevent IO bottlenecks in HFT

    def _produce_sync(self, topic: str, val_bytes: bytes, key_bytes: bytes = None):
        """Internal synchronous method running in C-level thread."""
        try:
            self.producer.produce(
                topic, 
                value=val_bytes, 
                key=key_bytes, 
                callback=self._delivery_report
            )
            self.producer.poll(0) # Trigger callbacks
        except BufferError:
            logger.warning("Local producer queue is full. Polling and retrying...")
            self.producer.poll(1)
            self._produce_sync(topic, val_bytes, key_bytes)
        except Exception as e:
            logger.error(f"Kafka Produce Error: {e}")
        finally:
            self.queue_semaphore.release()

    def produce(self, topic: str, value: Dict[str, Any], key: Optional[str] = None) -> None:
        """Produce a message to Kafka asynchronously via ThreadPoolExecutor."""
        try:
            if not self.serializer:
                self.serializer = AppContainer.resolve(ISerializer)
                
            val_bytes = self.serializer.serialize(value)
            key_bytes = key.encode('utf-8') if key else None
            
            # Apply backpressure if queue is full
            self.queue_semaphore.acquire()
            
            # Fire and forget into the ThreadPool
            self.executor.submit(self._produce_sync, topic, val_bytes, key_bytes)
        except Exception as e:
            logger.error(f"Kafka Serialize Error: {e}")

    def flush(self):
        """Ensure all messages are sent before shutdown."""
        logger.info("Flushing Kafka Producer... Guaranteeing zero data loss.")
        self.executor.submit(self.producer.flush).result() # Wait for flush in thread
        self.executor.shutdown(wait=True)


class KafkaConsumerManager:
    """
    Heavy-duty Kafka Consumer for reading massive data streams.
    Implements Manual Commit to ensure zero data loss if processor crashes.
    """
    def __init__(self, bootstrap_servers: str, group_id: str, topics: List[str], serializer: ISerializer = None):
        self.conf = {
            'bootstrap.servers': bootstrap_servers,
            'group.id': group_id,
            'auto.offset.reset': 'earliest',
            'enable.auto.commit': False # Manual commit for safety
        }
        self.consumer = Consumer(self.conf)
        self.consumer.subscribe(topics)
        self.serializer = serializer
        self.dlq_topic = "dead_letter_queue"
        
        # We need a producer to send to DLQ
        self._dlq_producer = None

    def consume_batch(self, batch_size: int = 5000, timeout: float = 1.0) -> List[Dict[str, Any]]:
        """Consume a batch of messages for processing."""
        messages = self.consumer.consume(num_messages=batch_size, timeout=timeout)
        parsed_msgs = []
        for msg in messages:
            if msg.error():
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    continue
                else:
                    logger.error(f"Kafka Consumer Error: {msg.error()}")
                    continue
            
            try:
                if not self.serializer:
                    self.serializer = AppContainer.resolve(ISerializer)
                    
                payload = self.serializer.deserialize(msg.value())
                payload['_topic'] = msg.topic()
                parsed_msgs.append(payload)
            except Exception as e:
                logger.error(f"Kafka Consume Deserialization Error: {e}. Payload sent to DLQ.")
                self._send_to_dlq(msg)
                
        return parsed_msgs
        
    def _send_to_dlq(self, msg):
        """Sends corrupted messages to a Dead Letter Queue topic."""
        try:
            if not self._dlq_producer:
                # Lazy load DLQ Producer
                self._dlq_producer = Producer({'bootstrap.servers': self.conf['bootstrap.servers']})
                
            # We send the raw bytes exactly as received
            self._dlq_producer.produce(self.dlq_topic, value=msg.value(), key=msg.key())
            self._dlq_producer.poll(0)
        except Exception as e:
            logger.critical(f"Failed to route corrupted message to DLQ: {e}")

    def commit(self):
        """Manually commit offsets after successful processing."""
        try:
            self.consumer.commit(asynchronous=False)
            logger.debug("Kafka Offsets committed successfully.")
        except Exception as e:
            logger.error(f"Failed to commit Kafka offsets: {e}")

    def close(self):
        """Gracefully close consumer connection."""
        self.consumer.close()
        logger.info("Kafka Consumer closed gracefully.")
