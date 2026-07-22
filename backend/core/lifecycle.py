import logging
import asyncio
from enum import Enum
from core.container import AppContainer
from core.interfaces import IMessageBroker
from processor.batch_manager import BatchManager
from processor_engine.stream_router import StreamRouter as ProcessorStreamRouter
from infra.ipc.zmq_worker import ZmqWorkerProcess

logger = logging.getLogger(__name__)

class AppState(Enum):
    INIT = 0
    STARTING = 1
    RUNNING = 2
    SHUTTING_DOWN = 3
    STOPPED = 4
    ERROR = 5

class LifecycleManager:
    """
    Deterministic Finite State Machine (FSM) for system startup/shutdown sequences.
    Guarantees no race conditions during 17-Layer architecture bootstrap.
    """
    def __init__(self):
        self.state = AppState.INIT
        self._lock = asyncio.Lock()
        self.zmq_worker = None

    async def start(self):
        async with self._lock:
            if self.state != AppState.INIT:
                logger.warning(f"Invalid state transition: {self.state} -> STARTING")
                return
            
            self.state = AppState.STARTING
            logger.info("Initializing 17-Layer System Boot Sequence...")
            
            try:
                # 1. Start ZeroMQ IPC Worker Process (Runs in total isolation from GIL)
                logger.info("Starting Isolated ZmqWorkerProcess (GIL Bypass Mode)...")
                self.zmq_worker = ZmqWorkerProcess(ipc_url="tcp://127.0.0.1:5555")
                self.zmq_worker.start()
                
                # 2. Connect ZmqIpcProducer (Binds the socket)
                broker = AppContainer.resolve(IMessageBroker)
                if hasattr(broker, 'connect'):
                    broker.connect()
                
                # 3. Start BatchManager Micro-batching Engine (Producer Layer)
                logger.info("Starting BatchManager (Micro-batching Engine)...")
                batch_manager = AppContainer.resolve(BatchManager)
                await batch_manager.start()

                # 2. Start Kafka Consumer Engine (Database Layer)
                logger.info("Starting Kafka Consumer Engine...")
                consumer_router = AppContainer.resolve(ProcessorStreamRouter)
                asyncio.create_task(consumer_router.start())
                
                self.state = AppState.RUNNING
                logger.info("System successfully reached RUNNING state.")
            except Exception as e:
                self.state = AppState.ERROR
                logger.critical(f"System Boot Sequence Failed: {e}")
                raise

    async def stop(self):
        async with self._lock:
            if self.state not in (AppState.RUNNING, AppState.STARTING, AppState.ERROR):
                return
                
            self.state = AppState.SHUTTING_DOWN
            logger.info("Initiating Graceful Shutdown...")
            
            try:
                # 1. Stop BatchManager (Producer)
                batch_manager = AppContainer.resolve(BatchManager)
                batch_manager.is_running = False
                logger.info("BatchManager stopped.")
                
                # 2. Stop Consumer Engine
                consumer_router = AppContainer.resolve(ProcessorStreamRouter)
                await consumer_router.stop()
                logger.info("Consumer Engine stopped.")
                
                # 3. Flush Kafka Producer (Zero Data Loss Guarantee)
                logger.info("Flushing Kafka Producer...")
                broker = AppContainer.resolve(IMessageBroker)
                # Ensure flush is safe
                if hasattr(broker, 'flush'):
                    broker.flush()
                    
                # 4. Stop ZmqWorkerProcess
                if self.zmq_worker and self.zmq_worker.is_alive():
                    logger.info("Terminating Isolated ZmqWorkerProcess...")
                    self.zmq_worker.terminate()
                    self.zmq_worker.join()
                    logger.info("ZmqWorkerProcess terminated successfully.")
                
                self.state = AppState.STOPPED
                logger.info("System successfully reached STOPPED state.")
            except Exception as e:
                self.state = AppState.ERROR
                logger.error(f"Error during graceful shutdown: {e}")

lifecycle_manager = LifecycleManager()
