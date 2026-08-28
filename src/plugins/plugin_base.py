"""
Antigravity Plugin Base — Abstract plugin interface and registry.
"""

from abc import ABC, abstractmethod
from typing import Dict, Optional, List, Any
from dataclasses import dataclass, field
from enum import Enum

from src.utils.logger import get_logger

logger = get_logger("antigravity.plugins")


class PluginStatus(str, Enum):
    AVAILABLE = "available"
    CONNECTED = "connected"
    DISABLED = "disabled"
    ERROR = "error"


@dataclass
class PluginMessage:
    """Standardized message format for plugin communication."""
    plugin: str
    action: str
    params: Dict = field(default_factory=dict)
    callback: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "plugin": self.plugin,
            "action": self.action,
            "params": self.params,
            "callback": self.callback,
        }


class PluginBase(ABC):
    """Abstract base class for all plugins."""

    name: str = "base"
    version: str = "1.0.0"
    description: str = ""

    def __init__(self):
        self._status = PluginStatus.DISABLED
        self._error: Optional[str] = None

    @property
    def status(self) -> PluginStatus:
        return self._status

    @abstractmethod
    def connect(self) -> bool:
        """Connect to the external application."""
        pass

    @abstractmethod
    def health_check(self) -> bool:
        """Check if the external application is available."""
        pass

    @abstractmethod
    def execute(self, message: PluginMessage) -> Dict:
        """Execute a plugin action."""
        pass

    def disconnect(self):
        """Disconnect from the external application."""
        self._status = PluginStatus.DISABLED

    def get_info(self) -> Dict:
        return {
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "status": self._status.value,
            "error": self._error,
        }


class PluginRegistry:
    """Registry and manager for all plugins."""

    def __init__(self):
        self._plugins: Dict[str, PluginBase] = {}

    def register(self, plugin: PluginBase):
        """Register a plugin."""
        self._plugins[plugin.name] = plugin
        logger.info(f"✓ Plugin registered: {plugin.name} v{plugin.version}")

    def get(self, name: str) -> Optional[PluginBase]:
        return self._plugins.get(name)

    def list_plugins(self) -> List[Dict]:
        return [p.get_info() for p in self._plugins.values()]

    def execute(self, name: str, message: PluginMessage) -> Dict:
        plugin = self._plugins.get(name)
        if not plugin:
            return {"error": f"Plugin not found: {name}"}
        if plugin.status != PluginStatus.CONNECTED:
            return {"error": f"Plugin not connected: {name}"}
        try:
            return plugin.execute(message)
        except Exception as e:
            logger.error(f"✗ Plugin {name} error: {e}")
            return {"error": str(e)}


# Global registry
plugin_registry = PluginRegistry()
