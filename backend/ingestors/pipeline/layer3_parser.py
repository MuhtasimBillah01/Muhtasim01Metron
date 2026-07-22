import logging

logger = logging.getLogger(__name__)

class Layer3Parser:
    """
    Layer 3: Parsing & Decoding.
    Translates raw broker-specific JSON/Dict formats into a unified Standard Schema.
    """
    
    @staticmethod
    def parse(packet: dict) -> list:
        source = packet.get("source")
        raw = packet.get("raw_payload")
        
        parsed_events = []
        
        if source == "Binance":
            # Binance WS payload parsing
            if "stream" in raw and "data" in raw:
                stream = raw["stream"]
                data = raw["data"]
                
                if "@trade" in stream:
                    parsed_events.append({
                        "original_symbol": data.get("s"),
                        "raw_timestamp": data.get("E"), # ms
                        "type": "trade",
                        "price": float(data.get("p", 0)),
                        "volume": float(data.get("q", 0)),
                        "side": "sell" if data.get("m") else "buy",
                        "source": source
                    })
                elif "@depth" in stream:
                    # Parse Orderbook snapshot/delta
                    parsed_events.append({
                        "original_symbol": stream.split("@")[0].upper(),
                        "raw_timestamp": raw.get("data", {}).get("E", 0), # ms fallback, often in payload
                        "type": "depth",
                        "bids": [[float(p), float(q)] for p, q in data.get("bids", [])],
                        "asks": [[float(p), float(q)] for p, q in data.get("asks", [])],
                        "source": source
                    })
                    
        elif source == "MT5":
            # MT5 polling payload parsing
            if raw.get("type") == "tick":
                parsed_events.append({
                    "original_symbol": raw.get("symbol"),
                    "raw_timestamp": raw.get("time_msc", 0), # ms
                    "type": "trade",
                    "price": raw.get("last", raw.get("bid", 0)), # Fallback to bid if no last price
                    "volume": raw.get("volume", 0),
                    "source": source
                })
            elif raw.get("type") == "depth":
                bids = []
                asks = []
                for b in raw.get("book", []):
                    # MT5 book type: 1 = SELL (ask), 2 = BUY (bid)
                    if b.get("type") == 2:
                        bids.append([b.get("price", 0), b.get("volume", 0)])
                    elif b.get("type") == 1:
                        asks.append([b.get("price", 0), b.get("volume", 0)])
                        
                parsed_events.append({
                    "original_symbol": raw.get("symbol"),
                    "raw_timestamp": 0, # MT5 book doesn't strictly provide TS in the struct, we add it later
                    "type": "depth",
                    "bids": bids,
                    "asks": asks,
                    "source": source
                })

        return parsed_events
