import logging
import time
from collections import deque

logger = logging.getLogger(__name__)

class Layer15Auditor:
    """
    Layer 15: Latency-Aware Integrity Auditor.
    Instead of checking volatile prices directly, it tracks Sequences and Time-to-Glass latency.
    It uses a rolling average to prevent false alarms during microsecond volatility.
    """
    def __init__(self):
        # User-configurable dynamic thresholds
        self.warning_threshold_ms = 300
        self.error_threshold_ms = 1000
        
        # Keep last 100 latency records for rolling average (approx 1-10 seconds depending on tick rate)
        self.latency_history = deque(maxlen=100)
        self.expected_sequence = {}

    def audit_tick(self, symbol: str, sequence_id: int, ingress_timestamp_ns: int) -> dict:
        """
        Called when the frontend confirms receipt of a tick, or right before sending it out.
        We calculate latency from Layer 1 to Layer 14 (or Layer 12 exit).
        """
        current_time_ns = time.time_ns()
        latency_ms = (current_time_ns - ingress_timestamp_ns) / 1_000_000
        
        self.latency_history.append(latency_ms)
        
        # Sequence Check (Detect Missing Packets)
        if symbol in self.expected_sequence:
            if sequence_id > self.expected_sequence[symbol]:
                logger.error(f"[Layer 15] Data Leak/Drop Detected! Expected {self.expected_sequence[symbol]}, got {sequence_id}")
                
        self.expected_sequence[symbol] = sequence_id + 1
        
        # Rolling Average Latency Check
        avg_latency = sum(self.latency_history) / len(self.latency_history)
        
        status = "GREEN"
        if avg_latency > self.error_threshold_ms:
            status = "RED (ERROR)"
            logger.error(f"[Layer 15] High Latency Detected! Avg: {avg_latency:.2f}ms")
        elif avg_latency > self.warning_threshold_ms:
            status = "YELLOW (WARNING)"
            logger.warning(f"[Layer 15] Elevated Latency! Avg: {avg_latency:.2f}ms")
            
        return {
            "status": status,
            "avg_latency_ms": avg_latency,
            "latest_sequence": sequence_id
        }

# Global Instance
auditor = Layer15Auditor()
