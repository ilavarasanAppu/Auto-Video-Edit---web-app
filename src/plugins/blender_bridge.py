"""
Antigravity Blender Bridge — Python script generation for 3D motion graphics.
"""

import subprocess
from typing import Dict
from src.plugins.plugin_base import PluginBase, PluginMessage, PluginStatus
from src.utils.logger import get_logger

logger = get_logger("antigravity.plugins.blender")


class BlenderPlugin(PluginBase):
    name = "blender"
    version = "1.0.0"
    description = "Blender automation for 3D text and motion graphics"

    def __init__(self, blender_path: str = ""):
        super().__init__()
        self.blender_path = blender_path or "blender"

    def connect(self) -> bool:
        try:
            result = subprocess.run(
                [self.blender_path, "--version"],
                capture_output=True, text=True, timeout=10,
            )
            if result.returncode == 0:
                self._status = PluginStatus.CONNECTED
                version = result.stdout.strip().split("\n")[0]
                logger.info(f"✓ Blender connected: {version}")
                return True
        except (FileNotFoundError, Exception):
            pass
        self._status = PluginStatus.AVAILABLE
        logger.info("ℹ Blender not available")
        return False

    def health_check(self) -> bool:
        return self._status == PluginStatus.CONNECTED

    def execute(self, message: PluginMessage) -> Dict:
        action = message.action
        params = message.params

        if action == "render_3d_text":
            return self._render_3d_text(params)
        elif action == "generate_script":
            return self._generate_script(params)
        else:
            return {"error": f"Unknown action: {action}"}

    def _render_3d_text(self, params: Dict) -> Dict:
        text = params.get("text", "TITLE")
        font_size = params.get("font_size", 2.0)

        script = f"""
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

bpy.ops.object.text_add(location=(0, 0, 0))
text_obj = bpy.context.active_object
text_obj.data.body = "{text}"
text_obj.data.size = {font_size}
text_obj.data.extrude = 0.15
text_obj.data.bevel_depth = 0.02

mat = bpy.data.materials.new(name="TextMat")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs['Base Color'].default_value = (1, 1, 1, 1)
bsdf.inputs['Metallic'].default_value = 0.8
text_obj.data.materials.append(mat)

bpy.context.scene.render.engine = 'BLENDER_EEVEE'
bpy.context.scene.render.resolution_x = 1920
bpy.context.scene.render.resolution_y = 1080
bpy.context.scene.render.film_transparent = True
"""
        return {"script": script, "text": text}

    def _generate_script(self, params: Dict) -> Dict:
        return {"status": "generated", "script": "# Blender script placeholder"}
