# 🚀 Antigravity — AI-Powered Autonomous Video Editor

<div align="center">

**"Edit Less, Create More"**

*Transform raw footage into publish-ready content with zero manual intervention. Built for low-end device compatibility while maintaining Hollywood studio quality.*

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB.svg?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18+-61DAFB.svg?logo=react&logoColor=black)](https://react.dev)
[![Vite](https://img.shields.io/badge/Vite-5.4-646CFF.svg?logo=vite&logoColor=white)](https://vitejs.dev)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-Enabled-007808.svg?logo=ffmpeg&logoColor=white)](https://ffmpeg.org)

</div>

---

## ✨ Overview

**Antigravity** is an autonomous AI video editing suite designed to handle **90% of editing decisions**, letting creators focus on the final 10%. It runs seamlessly on everyday hardware (4GB RAM, Intel i5, Integrated Graphics) through smart 480p proxy workflows, CPU-quantized inference, and dual-mode AI simulation.

```
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                        │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────────────────┐ │
│  │ 1-Click Auto│ │ Guided Mode │ │ Pro Timeline (Canvas)   │ │
│  │  (React)    │ │ (3 AI Edits)│ │ (Video/Audio/B-Roll)    │ │
│  └─────────────┘ └─────────────┘ └─────────────────────────┘ │
├─────────────────────────────────────────────────────────────┤
│                    ORCHESTRATION LAYER                       │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────────────────┐ │
│  │ FastAPI REST│ │ WebSockets  │ │ AI Agent SDK & Schemas  │ │
│  │ (Async API) │ │ (Progress)  │ │ (OpenAI / Claude / MCP) │ │
│  └─────────────┘ └─────────────┘ └─────────────────────────┘ │
├─────────────────────────────────────────────────────────────┤
│                    AI CORE LAYER                             │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────────────────┐ │
│  │ Scene AI    │ │ Whisper STT │ │ Edit Decision Engine    │ │
│  │ (TransNet)  │ │ (Timestamps)│ │ (Pacing & J/L-Cuts)     │ │
│  └─────────────┘ └─────────────┘ └─────────────────────────┘ │
├─────────────────────────────────────────────────────────────┤
│                    PROCESSING LAYER                          │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────────────────┐ │
│  │ Video Engine│ │ Audio Engine│ │ Render Engine           │ │
│  │ (FFmpeg/HW) │ │ (-14 LUFS)  │ │ (TikTok/YouTube Master) │ │
│  └─────────────┘ └─────────────┘ └─────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

---

## ⚡ Core Features

- 🎬 **Autonomous Scene Analysis**: Intelligent boundary cut detection, face tracking, aesthetic scoring, and motion intensity detection.
- 🗣️ **Speech Recognition & Transcription**: Whisper speech-to-text with word-level timestamps and SRT/VTT subtitle generation.
- ✂️ **Pacing Decision Engine**:
  $$\text{Cut Duration} = \text{Base Duration} \times \frac{1}{\text{Engagement Score}} \times \text{Platform Multiplier}$$
- 🎵 **Audio Intelligence**:
  - Auto-silence and dead air removal (> 0.4s).
  - Speech-ducking sidechain compression (ducks background music by -6dB during dialogue).
  - Voice-optimized EQ and broadcast -14 LUFS loudness normalization.
- 📱 **One-Click Platform Presets**:
  - **TikTok / Reels / Shorts**: 9:16 vertical, 60fps, high saturation, dynamic karaoke text.
  - **YouTube**: 16:9, balanced pacing, B-roll overlays, lower thirds.
  - **Documentary**: 16:9, 4K Master, 24fps cinematic, 35mm film grain.
- 🤖 **AI Agent & MCP Tooling**: Full OpenAI Function Calling schema, Anthropic tool definitions, and importable Python SDK.

---

## 🚀 Quick Start (Windows / Mac / Linux)

### 1. 1-Click Launch (Windows)

Simply double-click:
```cmd
run.bat
```
*Auto-activates virtual environments, checks dependencies and AI models, and launches both backend + web UI.*

For network/LAN hosting on `0.0.0.0`:
```cmd
online_run.bat
```

---

### 2. Manual CLI Setup

```bash
# Clone the repository
git clone https://github.com/ilavarasanAppu/Auto-Video-Edit---web-app.git
cd Auto-Video-Edit---web-app

# Install Python dependencies
pip install -r requirements.txt

# Run Universal Launcher
python run_app.py

# Or run online mode
python online_run.py
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

---

## 🎯 Three Editing Modes

| Mode | Workflow | Best For |
|---|---|---|
| **1-Click Auto** | Drop Folder → Select Platform → AI Process → Export | Quick content, TikToks, vlog drafts |
| **Guided Mode** | Content Type → Mood → Music → 3 AI Variations | Content creators exploring styles |
| **Pro Timeline** | Multi-track timeline, scrubber, effect bin, AI Director Chat | Full manual control & fine-tuning |

---

## 🔍 AI Model & Dependency Diagnostics

Antigravity includes a built-in diagnostic tool to inspect dependencies and local model weights:

```bash
# Check status of FFmpeg, Python libraries, and AI model weights
python download_models.py --check

# Download recommended models for your hardware profile
python download_models.py --download-all --profile low_end

# Assign an existing model weights file on your disk
python download_models.py --assign-path yolov8n C:/Weights/yolov8n.pt
```

> **Zero Mandatory Downloads**: If models are not downloaded, Antigravity uses high-fidelity neural mock heuristics, allowing instant local testing on low-end devices.

---

## 🤖 AI Agent & Automation Integration

Integrate Antigravity into **LangChain, CrewAI, AutoGen, OpenAI Assistants, or MCP**:

```python
from schema.agent_tools import AntigravityAgentSDK

sdk = AntigravityAgentSDK(base_url="http://localhost:8000/api/v1")

# 1. Create project
project = sdk.create_project(name="AI Showcase", platform="tiktok")
project_id = project["project"]["id"]

# 2. Ingest footage
sdk.ingest_video_file(project_id=project_id, file_path="C:/Footage/raw.mp4")

# 3. Trigger Autonomous Edit
edl = sdk.generate_auto_edit(project_id=project_id, platform="tiktok", style="energetic")

# 4. Export Video Master
job = sdk.export_video_master(project_id=project_id, platform="tiktok")
print(f"Export Job Started: {job['job_id']}")
```

See [schema/README.md](schema/README.md) and [schema/antigravity_agent_schema.json](schema/antigravity_agent_schema.json) for OpenAI Function calling JSON schemas.

---

## 🧪 Automated Testing

Run the test suite across all engines, scene analyzers, audio pipelines, and API endpoints:

```bash
python -m pytest
```

---

## 📂 Project Architecture

```
Auto-Video-Edit---web-app/
├── run.bat                     # Windows 1-Click launcher
├── online_run.bat              # Windows Online 0.0.0.0 launcher
├── run_app.py                  # Universal launcher with dependency prompts
├── online_run.py               # Online host runner
├── download_models.py          # AI model diagnostic & downloader tool
├── config.yaml                 # Master configuration file
├── requirements.txt            # Python dependencies
│
├── src/
│   ├── api/                    # FastAPI endpoints & WebSockets
│   │   ├── routes/             # Projects, Uploads, Analysis, Edits, Exports, System
│   │   ├── websockets/         # Real-time progress updates
│   │   └── main.py             # FastAPI entrypoint
│   ├── core/                   # Video, Audio, Scene Analyzer, EDL, Render engines
│   ├── ai_models/              # Whisper, YOLO, BLIP, Sentiment model wrappers
│   ├── plugins/                # After Effects, DaVinci Resolve, Blender bridges
│   └── utils/                  # System checker, File manager, Proxy generator, Logger
│
├── frontend/                   # React 18 + Vite Web Application
│   ├── src/
│   │   ├── components/         # Header, Modals, Timeline, Preview Player, AI Chat
│   │   ├── stores/             # Zustand application state
│   │   └── index.css           # Vanilla CSS Glassmorphism Design System
│   └── package.json
│
├── schema/                     # AI Agent schemas, OpenAPI YAML & Python SDK
├── templates/                  # Text animations, transitions, color grades presets
└── tests/                      # Automated unit tests
```

---

## 📄 License

Licensed under the Apache License 2.0. See [LICENSE](LICENSE) for details.

---

<div align="center">

**Built with ❤️ for content creators and AI autonomous workflows.**

</div>
