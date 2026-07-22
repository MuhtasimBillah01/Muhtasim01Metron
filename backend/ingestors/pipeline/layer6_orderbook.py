import logging
from collections import defaultdict

logger = logging.getLogger(__name__)

class Layer6OrderbookEngine:
    """
    Layer 6: L2 Orderbook State Engine.
    Maintains a local in-memory orderbook reconstructed from delta streams.
    Ensures that downstream layers can always request a full Snapshot.
    """
    
    def __init__(self):
        # Structure: { "BTC/USDT": { "bids": { price: volume }, "asks": { price: volume } } }
        self.orderbooks = defaultdict(lambda: {"bids": {}, "asks": {}})

    def process(self, event: dict) -> dict:
        """
        Updates internal orderbook state if the event is a depth update.
        Returns the event augmented with full orderbook state if necessary.
        """
        if event["type"] != "depth":
            return event # Pass through trades without modifying L2 state

        symbol = event["symbol"]
        book = self.orderbooks[symbol]
        
        # In a real HFT, we process deltas (where volume 0 means remove level)
        # Here we just naively merge bids and asks
        for price, vol in event.get("bids", []):
            if vol == 0:
                book["bids"].pop(price, None)
            else:
                book["bids"][price] = vol
                
        for price, vol in event.get("asks", []):
            if vol == 0:
                book["asks"].pop(price, None)
            else:
                book["asks"][price] = vol

        # Sort and take top 20 levels to prevent memory bloat
        # Sorting is expensive, so in C++/Rust this is a B-Tree. In Python, we do it periodically or on demand.
        sorted_bids = sorted(book["bids"].items(), key=lambda x: -x[0])[:20]
        sorted_asks = sorted(book["asks"].items(), key=lambda x: x[0])[:20]

        event["full_bids"] = sorted_bids
        event["full_asks"] = sorted_asks
        
        return event

# Global instance for the pipeline
orderbook_engine = Layer6OrderbookEngine()
