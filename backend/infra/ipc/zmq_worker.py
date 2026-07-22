import logging
import zmq
import multiprocessing
import signal
from infra.hybrid_broker.kafka_client import KafkaProducerManager
from core.serialization import ISerializer
from core.container import AppContainer
from core.hot_config import config_manager

logger = logging.getLogger("ZmqWorkerProcess")

class ZmqWorkerProcess(multiprocessing.Process):
    """
    Phase 4: The Isolated Kafka Producer Process.
    Runs entirely outside the FastAPI/Event-Loop process, completely bypassing the GIL.
    Pulls from ZeroMQ IPC and pushes to Kafka.
    """
    def __init__(self, ipc_url: str = "tcp://127.0.0.1:5555"):
        super().__init__(name="ZmqKafkaWorker")
        self.ipc_url = ipc_url
        self.running = True

    def _handle_exit(self, signum, frame):
        self.running = False
        logger.info("ZmqWorkerProcess shutting down...")

    def run(self):
        # Setup signals inside the new process
        signal.signal(signal.SIGINT, self._handle_exit)
        signal.signal(signal.SIGTERM, self._handle_exit)
        
        # Initialize Kafka inside the new process!
        brokers = config_manager.env.kafka_brokers
        kafka_manager = KafkaProducerManager(bootstrap_servers=brokers)
        if hasattr(kafka_manager, 'connect'):
            kafka_manager.connect()
        
        context = zmq.Context()
        socket = context.socket(zmq.PULL)
        socket.setsockopt(zmq.RCVHWM, 10000)
        
        try:
            # Worker CONNECTS to the bound IPC port
            socket.connect(self.ipc_url)
            logger.info(f"Isolated ZmqWorkerProcess connected to IPC: {self.ipc_url}")
        except Exception as e:
            logger.error(f"ZmqWorker failed to connect to IPC: {e}")
            return

        serializer = AppContainer.resolve(ISerializer)

        while self.running:
            try:
                # Wait for data with 1s timeout to allow clean exit checking
                if socket.poll(1000):
                    raw_bytes = socket.recv()
                    # Deserialize
                    payload = serializer.deserialize(raw_bytes)
                    topic = payload.get("topic")
                    value = payload.get("value")
                    key = payload.get("key")
                    
                    if topic and value:
                        kafka_manager.produce(topic, value, key)
            except zmq.error.ContextTerminated:
                break
            except Exception as e:
                logger.error(f"ZmqWorker Processing Error: {e}")
                
        kafka_manager.flush()
        socket.close()
        context.term()
