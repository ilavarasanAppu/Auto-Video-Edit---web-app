"""
Antigravity Plugins API — Plugin management endpoints.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from src.plugins.plugin_base import PluginRegistry, PluginMessage, plugin_registry
from src.plugins.after_effects import AfterEffectsPlugin
from src.plugins.davinci_resolve import DaVinciResolvePlugin
from src.plugins.blender_bridge import BlenderPlugin
from src.utils.logger import get_logger

router = APIRouter(prefix="/api/v1/plugins", tags=["plugins"])
logger = get_logger("antigravity.api.plugins")

# Register available plugins
plugin_registry.register(AfterEffectsPlugin())
plugin_registry.register(DaVinciResolvePlugin())
plugin_registry.register(BlenderPlugin())


class PluginExecuteRequest(BaseModel):
    action: str
    params: Optional[dict] = {}


@router.get("")
async def list_plugins():
    """List all available plugins."""
    return {
        "status": "success",
        "plugins": plugin_registry.list_plugins(),
    }


@router.post("/{name}/connect")
async def connect_plugin(name: str):
    """Connect to a plugin."""
    plugin = plugin_registry.get(name)
    if not plugin:
        raise HTTPException(status_code=404, detail=f"Plugin not found: {name}")

    success = plugin.connect()
    return {
        "status": "success" if success else "unavailable",
        "plugin": plugin.get_info(),
    }


@router.post("/{name}/execute")
async def execute_plugin(name: str, request: PluginExecuteRequest):
    """Execute a plugin action."""
    plugin = plugin_registry.get(name)
    if not plugin:
        raise HTTPException(status_code=404, detail=f"Plugin not found: {name}")

    message = PluginMessage(
        plugin=name,
        action=request.action,
        params=request.params or {},
    )

    result = plugin_registry.execute(name, message)
    return {"status": "success", "result": result}
