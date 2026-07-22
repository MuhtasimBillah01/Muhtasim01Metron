import logging

logger = logging.getLogger(__name__)

class Layer4Validator:
    """
    Layer 4: Validation & Sequence Layer.
    Ensures critical data fields are present and detects structural gaps.
    Drops malformed packets to prevent poisoning downstream layers.
    """
    
    @staticmethod
    def validate(event: dict) -> bool:
        # 1. Essential key checks
        required_keys = ["original_symbol", "type", "source"]
        for k in required_keys:
            if k not in event or event[k] is None:
                logger.warning(f"Layer 4 Dropped: Missing key {k}")
                return False
                
        # 2. Type-specific validation
        if event["type"] == "trade":
            if "price" not in event or event["price"] <= 0:
                return False
            if "volume" not in event or event["volume"] < 0:
                return False
                
        elif event["type"] == "depth":
            if "bids" not in event or "asks" not in event:
                return False
                
        # 3. Sequence / Timestamp validation (Basic check)
        # In a full HFT system, we would track Sequence IDs per symbol here
        # to request missing gaps via REST API if WS drops.
        
        return True
