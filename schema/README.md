# 🤖 Antigravity AI Agent & Feather API Integration Guide

This directory contains schemas, tool definitions, and SDK wrappers for **AI Agents** (OpenAI Assistants, Claude, LangChain, CrewAI, AutoGen, MCP) to autonomously trigger video editing workflows in Antigravity.

---

## 📁 Schema Files Summary

| File | Purpose |
|------|---------|
| [antigravity_agent_schema.json](file:///c:/Users/ela/Downloads/Github/Auto-Video-Edit---web-app/schema/antigravity_agent_schema.json) | Standard JSON Schema & OpenAI tool definitions for function calling |
| [agent_tools.py](file:///c:/Users/ela/Downloads/Github/Auto-Video-Edit---web-app/schema/agent_tools.py) | Ready-to-import Python SDK (`AntigravityAgentSDK`) with direct variable methods |
| [feathers_api_spec.yaml](file:///c:/Users/ela/Downloads/Github/Auto-Video-Edit---web-app/schema/feathers_api_spec.yaml) | OpenAPI 3.1 specification for Feather API / REST client generators |

---

## ⚡ Integration Examples

### 1. Python Direct Method Call (Zero Setup)

```python
from schema.agent_tools import AntigravityAgentSDK

sdk = AntigravityAgentSDK(base_url="http://localhost:8000/api/v1")

# Step 1: Check system & AI model status
system = sdk.check_system_status()
print("System Status:", system["data"]["status"])

# Step 2: Create a project
project = sdk.create_project(name="AI Showcase Video", platform="tiktok")
project_id = project["project"]["id"]

# Step 3: Ingest media file
sdk.ingest_video_file(project_id=project_id, file_path="C:/Footage/raw_clip.mp4")

# Step 4: Run AI Scene Analysis & Speech-to-Text
analysis = sdk.analyze_video(project_id=project_id)

# Step 5: Generate Autonomous Edit (EDL)
edl = sdk.generate_auto_edit(
    project_id=project_id,
    platform="tiktok",
    style="energetic"
)

# Step 6: Render & Export Video Master
render_job = sdk.export_video_master(project_id=project_id, platform="tiktok")
print("Render Job ID:", render_job["job_id"])
```

---

### 2. OpenAI Function Calling / Assistants API

Pass the tools defined in [antigravity_agent_schema.json](file:///c:/Users/ela/Downloads/Github/Auto-Video-Edit---web-app/schema/antigravity_agent_schema.json) directly to OpenAI:

```python
from openai import OpenAI
import json
from schema.agent_tools import agent_sdk

client = OpenAI()

with open("schema/antigravity_agent_schema.json") as f:
    schema = json.load(f)

# Convert to OpenAI tool format
tools = [
    {
        "type": "function",
        "function": {
            "name": t["name"],
            "description": t["description"],
            "parameters": t["parameters"],
        }
    }
    for t in schema["tools"]
]

response = client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "Create a new TikTok project called 'Daily Vlog' and auto-edit it with energetic pacing."}],
    tools=tools,
)
```

---

### 3. LangChain / CrewAI Tool Integration

```python
from langchain.tools import tool
from schema.agent_tools import agent_sdk

@tool
def create_video_project(name: str, platform: str = "youtube") -> str:
    """Create a new video editing project in Antigravity."""
    res = agent_sdk.create_project(name=name, platform=platform)
    return f"Created project {res['project']['name']} with ID: {res['project']['id']}"

@tool
def auto_edit_video(project_id: str, platform: str = "youtube", style: str = "balanced") -> str:
    """Trigger autonomous video editing with silence removal and pacing."""
    res = agent_sdk.generate_auto_edit(project_id=project_id, platform=platform, style=style)
    return f"Auto-edit completed. Generated {len(res.get('edl', {}).get('actions', []))} actions."
```

---

### 4. Assigning Existing Model Paths on User Disk

If an AI agent discovers model files already downloaded on the host machine:

```python
agent_sdk.assign_model_path(
    model_id="yolov8n",
    file_path="C:/MyModels/yolov8n.pt"
)
```
