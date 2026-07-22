import zmq
import zmq.asyncio
import json
import logging
import asyncio
from infra.hybrid_broker.kafka_client import KafkaProducerManager

logger = logging.getLogger(__name__)

class MT5ZeroMQStreamer:
    """
    Ultra-Fast MT5 ZeroMQ (IPC) bridge.
    Operates in Standby mode to conserve Kafka resources, 
    activates instantly if Fallback is triggered.
    """
    def __init__(self, pull_port: int, kafka_producer: KafkaProducerManager):
        self.pull_port = pull_port
        self.kafka_producer = kafka_producer
        
        self.ctx = zmq.asyncio.Context()
        self.socket = self.ctx.socket(zmq.PULL)
        self.socket.bind(f"tcp://127.0.0.1:{self.pull_port}")
        
        self.running = False
        self.active = False # Standby mode by default

    def activate(self):
        """Enable pushing data to Kafka (Fallback Triggered)"""
        logger.info("MT5 ZMQ Streamer ACTIVATED (Fallback Mode engaged).")
        self.active = True

    def deactivate(self):
        """Disable pushing data to Kafka (Standby Mode)"""
        logger.info("MT5 ZMQ Streamer DEACTIVATED (Standby Mode engaged).")
        self.active = False

    async def start_standby(self):
        """Continuously pulls data to keep socket clear, but only processes if active."""
        self.running = True
        logger.info(f"MT5 ZMQ Streamer listening on port {self.pull_port} (Standby Mode).")
        
        while self.running:
            try:
                # Wait for data pushed from MT5 EA (Expert Advisor)
                message = await self.socket.recv_string()
                
                # Only push to Kafka if Oanda is down
                if self.active:
                    data = json.loads(message)
                    tick = {
                        "timestamp": data['time'],
                        "symbol": data['symbol'],
                        "price": float(data['ask']),
                        "qty": float(data['volume']),
                        "is_buyer_maker": 0,
                        "liquidation_flag": 0
                    }
                    self.kafka_producer.produce('raw_ticks_topic', tick, key=tick['symbol'])
            except Exception as e:
                logger.error(f"MT5 ZMQ Error: {e}")
                
    async def stop(self):
        self.running = False
        self.socket.close()
        self.ctx.term()
