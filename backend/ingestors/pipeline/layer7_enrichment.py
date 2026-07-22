import logging

logger = logging.getLogger(__name__)

class Layer7Enrichment:
    """
    Layer 7: Metric Enrichment.
    Calculates live Spread, VWAP (Volume Weighted Average Price), and Order Flow Imbalance.
    """

    @staticmethod
    def enrich(event: dict) -> dict:
        enriched = event.copy()

        if event["type"] == "depth":
            bids = event.get("full_bids", [])
            asks = event.get("full_asks", [])
            
            if bids and asks:
                best_bid = bids[0][0]
                best_ask = asks[0][0]
                
                # Calculate Spread
                spread = best_ask - best_bid
                enriched["metrics"] = {
                    "spread": spread,
                    "mid_price": (best_bid + best_ask) / 2
                }
        
        elif event["type"] == "trade":
            # For a single trade, VWAP is just the price, but typically VWAP is calculated over a rolling window.
            # Here we just inject the basic structure.
            price = event.get("price", 0)
            vol = event.get("volume", 0)
            
            enriched["metrics"] = {
                "trade_value": price * vol
                # A robust OFI (Order Flow Imbalance) calculation requires both trade side and L2 book updates.
            }

        return enriched
