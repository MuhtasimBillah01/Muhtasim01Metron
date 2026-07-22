import os
import yaml
import asyncio
import logging
from typing import Dict, Any, Callable, List

logger = logging.getLogger(__name__)

class HotConfig:
    """
    1000% Professional Dynamic Configuration Watcher.
    Monitors a YAML file for changes and reloads it in real-time
    without requiring a server restart. No RAM leaks.
    """
    def __init__(self, config_path: str):
        self.config_path = config_path
        self.config: Dict[str, Any] = {}
        self._last_mtime: float = 0
        self._callbacks: List[Callable[[Dict[str, Any]], None]] = []
        self._load_config()

    def _load_config(self):
        try:
            with open(self.config_path, 'r') as f:
                self.config = yaml.safe_load(f) or {}
            self._last_mtime = os.path.getmtime(self.config_path)
            logger.info("Configuration loaded successfully.")
            self._notify_callbacks()
        except Exception as e:
            logger.error(f"Error loading config: {e}")

    def register_callback(self, callback: Callable[[Dict[str, Any]], None]):
        """Register a function to be called when config changes."""
        self._callbacks.append(callback)
        # Call it immediately with current config
        callback(self.config)

    def _notify_callbacks(self):
        """Notify all subscribed modules about the new configuration."""
        for cb in self._callbacks:
            try:
                cb(self.config)
            except Exception as e:
                logger.error(f"Error in config callback: {e}")

    async def watch(self, check_interval: float = 1.0):
        """Asynchronous watcher to be run as a background task. Zero CPU bottleneck."""
        logger.info(f"Started watching config file: {self.config_path}")
        while True:
            try:
                current_mtime = os.path.getmtime(self.config_path)
                if current_mtime != self._last_mtime:
                    logger.warning("Config file modification detected. Hot Reloading...")
                    self._load_config()
            except FileNotFoundError:
                logger.error(f"Config file {self.config_path} not found!")
            except Exception as e:
                logger.error(f"Error checking config file: {e}")
            
            await asyncio.sleep(check_interval)

