import logging
import os
import json

logger = logging.getLogger(__name__)

class Layer10QueryEngine:
    """
    Layer 10: Query & Formatting Engine (Data Vault Reader).
    Responsible for fetching and filtering historical data from Layer 9 storage.
    """
    
    def __init__(self):
        self.storage_dir = os.path.join(os.getcwd(), "data_vault", "raw")
        
    def query_historical_data(self, symbol: str = None, start_time_ns: int = None, end_time_ns: int = None) -> list:
        """
        Reads from raw chunked files and filters based on parameters.
        Note: In a real DB, this is a SQL query. Here, it's a file scanner.
        """
        if not os.path.exists(self.storage_dir):
            return []
            
        results = []
        # Basic scanning logic (for demonstration/local robust usage)
        for filename in os.listdir(self.storage_dir):
            if not filename.endswith(".jsonl"):
                continue
                
            filepath = os.path.join(self.storage_dir, filename)
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    for line in f:
                        record = json.loads(line.strip())
                        
                        # Filter conditions
                        if symbol and record.get("symbol") != symbol:
                            continue
                        if start_time_ns and record.get("timestamp_ns", 0) < start_time_ns:
                            continue
                        if end_time_ns and record.get("timestamp_ns", 0) > end_time_ns:
                            continue
                            
                        results.append(record)
            except Exception as e:
                logger.error(f"Error querying file {filepath}: {e}")
                
        return results

# Global Instance
query_engine = Layer10QueryEngine()
