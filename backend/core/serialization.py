from abc import ABC, abstractmethod
from typing import Dict, Any, List
import json
import logging

logger = logging.getLogger(__name__)

class ISerializer(ABC):
    """
    Abstract Base Class for Binary Serialization.
    Enables swapping between JSON, MsgPack, Protobuf, or Apache Arrow.
    """
    @abstractmethod
    def serialize(self, data: Any) -> bytes:
        pass

    @abstractmethod
    def deserialize(self, data: bytes) -> Any:
        pass

class JsonSerializer(ISerializer):
    """
    Standard JSON Serializer.
    Note: For true HFT, replace this with MsgPackSerializer or ArrowSerializer.
    """
    def serialize(self, data: Any) -> bytes:
        # Default fallback to handle datetime and numpy types safely
        def default_encoder(obj):
            if hasattr(obj, 'isoformat'):
                return obj.isoformat()
            if hasattr(obj, 'item'):  # Numpy types
                return obj.item()
            raise TypeError(f"Object of type {type(obj)} is not JSON serializable")
            
        return json.dumps(data, default=default_encoder).encode('utf-8')

    def deserialize(self, data: bytes) -> Any:
        return json.loads(data.decode('utf-8'))

class MsgPackSerializer(ISerializer):
    """
    High-Performance Zero-Copy Serializer using MessagePack.
    Requires: pip install msgpack
    """
    def __init__(self):
        try:
            import msgpack  # type: ignore
            self.msgpack = msgpack
        except ImportError:
            logger.error("msgpack not installed. Please run: pip install msgpack")
            raise

    def serialize(self, data: Any) -> bytes:
        def default_encoder(obj):
            if hasattr(obj, 'isoformat'):
                return obj.isoformat()
            if hasattr(obj, 'item'):  # Numpy types
                return obj.item()
            return obj
            
        return self.msgpack.packb(data, use_bin_type=True, default=default_encoder)

    def deserialize(self, data: bytes) -> Any:
        return self.msgpack.unpackb(data, raw=False)
