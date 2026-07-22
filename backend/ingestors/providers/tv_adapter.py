import re
import random
import string
import orjson
import logging
from typing import Any
from ingestors.core.interfaces import BaseAdapter

logger = logging.getLogger(__name__)

class TVProtocolError(Exception):
    pass

class TradingViewAdapter(BaseAdapter):
    """
    Layer 2: Protocol Adapter for TradingView.
    Handles ~m~ delimiters, session generation, and parsing logic.
    """
    def __init__(self):
        self.session_id = self._generate_session_id()

    def _generate_session_id(self) -> str:
        """Generates a random 12-char string prefixed with 'qs_'."""
        random_str = ''.join(random.choices(string.ascii_lowercase + string.digits, k=12))
        return f"qs_{random_str}"

    def _format_message(self, message_type: str, payloads: list[Any]) -> str:
        """
        Formats a message into TradingView's ~m~ protocol format.
        Example: ~m~54~m~{"m":"set_auth_token","p":["unauthorized_user_token"]}
        """
        payload_dict = {"m": message_type, "p": payloads}
        payload_json = orjson.dumps(payload_dict).decode('utf-8')
        length = len(payload_json)
        return f"~m~{length}~m~{payload_json}"

    def build_auth_payload(self) -> str:
        """Anonymous authentication."""
        return self._format_message("set_auth_token", ["unauthorized_user_token"])

    def build_create_session_payload(self) -> str:
        return self._format_message("quote_create_session", [self.session_id])

    def build_set_fields_payload(self) -> str:
        fields = ["ch", "chp", "lp", "volume", "bid", "ask"]
        return self._format_message("quote_set_fields", [self.session_id] + fields)

    def build_subscribe_payload(self, symbol: str) -> str:
        """Example: OANDA:EURUSD"""
        # ={"adjustment":"splits","currency-id":"EUR","session":"regular","symbol":"OANDA:EURUSD"}
        # Or simple string: "OANDA:EURUSD"
        return self._format_message("quote_add_symbols", [self.session_id, symbol])

    def parse_message(self, raw_message: str | bytes) -> list[Any]:
        """
        Parses TradingView ~m~ delimited messages.
        If the server responds with a completely unexpected format, raises TVProtocolError.
        
        MAINTENANCE INSTRUCTION:
        If TradingView changes their protocol, they might remove the ~m~ delimiter
        or change the structure of the JSON payload.
        To fix: 
        1. Open Chrome DevTools -> Network -> WS.
        2. Inspect messages from data.tradingview.com.
        3. See the new delimiter/format and update this Regex logic below.
        """
        if isinstance(raw_message, bytes):
            raw_message = raw_message.decode('utf-8')

        # Detect protocol change (L2.5)
        # We expect a heartbeat "~h~[number]" or "~m~[length]~m~[payload]"
        if not re.search(r'~m~\d+~m~|~h~\d+', raw_message):
            # Critical Alert!
            raise TVProtocolError(f"Protocol changed or unexpected response format: {raw_message[:100]}")

        # Split multiple messages in one string (TV sends batched payloads)
        packets = re.split(r'~m~\d+~m~', raw_message)
        
        parsed_events = []
        for packet in packets:
            if not packet:
                continue
            
            # Handle heartbeat keep-alive
            if packet.startswith('~h~'):
                parsed_events.append({"type": "heartbeat", "data": packet})
                continue
                
            try:
                data = orjson.loads(packet)
                parsed_events.append({"type": "data", "data": data})
            except Exception:
                logger.warning(f"Could not parse packet: {packet[:100]}")
                
        return parsed_events
