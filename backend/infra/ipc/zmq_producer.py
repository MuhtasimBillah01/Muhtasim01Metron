import logging
import zmq
import json
import asyncio
from core.interfaces import IMessageBroker
from core.serialization import ISerializer
from core.container import AppContainer

logger = logging.getLogger("ZmqIpcProducer")

class ZmqIpcProducer(IMessageBroker):
    """
    Phase 4: True GIL Bypassing via IPC.
    Pushes messages to a ZeroMQ socket instead of running a ThreadPool inside the main process.
    The isolated ZmqWorker process will pull these messages and push them to Kafka.
    """
    def __init__(self, ipc_url: str = "tcp://127.0.0.1:5555"):
        self.ipc_url = ipc_url
        self.context = zmq.Context()
        self.socket = self.context.socket(zmq.PUSH)
        # Setting High Water Mark (HWM) for Backpressure at the IPC level
        self.socket.setsockopt(zmq.SNDHWM, 10000)
        self.serializer = AppContainer.resolve(ISerializer)
        
    def connect(self):
        try:
            # Main process BINDs the port
            self.socket.bind(self.ipc_url)
            logger.info(f"ZmqIpcProducer bound to {self.ipc_url}")
        except Exception as e:
            logger.error(f"Failed to bind ZMQ socket: {e}")

    def produce(self, topic: str, value: dict, key: str | None = None) -> None:
        """Serializes and sends payload over ZMQ bypassing GIL overhead for networking."""
        payload = {
            "topic": topic,
            "value": value,
            "key": key
        }
        # ZeroMQ send (non-blocking if not full)
        try:
            # We encode to bytes explicitly
            raw_bytes = self.serializer.serialize(payload)
            self.socket.send(raw_bytes, zmq.NOBLOCK)
        except zmq.error.Again:
            logger.warning("ZMQ Socket Full (Backpressure triggered). Dropping payload to prevent IPC memory crash!")
        except Exception as e:
            logger.error(f"ZMQ IPC Send Error: {e}")

    def flush(self) -> None:
        pass
        
    def close(self) -> None:
        self.socket.close()
        self.context.term()
