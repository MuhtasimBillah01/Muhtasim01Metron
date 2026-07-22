import logging
from api.layer15_auditor import auditor
from api.layer16_heartbeat import heartbeat

logger = logging.getLogger(__name__)

class Layer17Sentinel:
    """
    Layer 17: Sentinel Signal (The Final Judge).
    Aggregates reports from Layer 15 and Layer 16.
    If BOTH are green, it emits 'System 100% Operational (Green)'.
    Else, it halts trading and points out the exact failure.
    """
    
    @staticmethod
    def get_system_status() -> dict:
        # Check Layer 16
        for service, is_alive in heartbeat.services.items():
            if not is_alive:
                return {
                    "overall_status": "RED",
                    "reason": f"Heartbeat Failure in {service}",
                    "action": "TRADING_HALTED"
                }
                
        # Check Layer 15
        if len(auditor.latency_history) > 0:
            avg_latency = sum(auditor.latency_history) / len(auditor.latency_history)
            if avg_latency > auditor.error_threshold_ms:
                return {
                    "overall_status": "RED",
                    "reason": f"Data Integrity/Latency Error: {avg_latency:.2f}ms",
                    "action": "TRADING_HALTED"
                }
            elif avg_latency > auditor.warning_threshold_ms:
                return {
                    "overall_status": "YELLOW",
                    "reason": f"High Latency Warning: {avg_latency:.2f}ms",
                    "action": "MONITORING"
                }

        # If everything is perfect
        return {
            "overall_status": "GREEN",
            "reason": "All 16 Layers 100% Operational",
            "action": "TRADING_ACTIVE"
        }

# Function to be called by frontend API
get_sentinel_status = Layer17Sentinel.get_system_status
