"""
Antigravity Universal Application Launcher.

Checks all required models, libraries, and FFmpeg status before launching.
Prompts the user to assign model paths or run download scripts if missing.
Launches both Backend (FastAPI) and Web UI with live browser startup.
"""

import os
import sys
import time
import shutil
import argparse
import subprocess
import threading
import webbrowser
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).parent.resolve()))

from src.utils.logger import setup_logger
from src.utils.system_checker import SystemChecker
from src.utils.config_manager import get_config

logger = setup_logger("antigravity.launcher")


if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, Exception):
        pass

def prompt_missing_dependencies(checker: SystemChecker) -> bool:
    """Check libraries and models and interact with user if anything is missing."""
    info = checker.check_all()
    print("\n" + "=" * 60)
    print("  ANTIGRAVITY ENVIRONMENT & AI MODEL CHECK")
    print("=" * 60)

    # 1. FFmpeg
    if info["ffmpeg"]["available"]:
        print(f"  [OK] FFmpeg: Found ({info['ffmpeg']['ffmpeg_path']})")
    else:
        print("  [MISSING] FFmpeg: NOT FOUND in system PATH.")
        print(f"      {info['ffmpeg']['instructions']}")

    # 2. Required Libraries
    missing_req_libs = [l for l in info["libraries"] if l["required"] and not l["installed"]]
    missing_ai_libs = [l for l in info["libraries"] if not l["required"] and not l["installed"]]

    if missing_req_libs:
        print("\n  [MISSING] Required Python Libraries:")
        for l in missing_req_libs:
            print(f"      - {l['name']} ({l['purpose']}) -> {l['install_command']}")
        print("\n  Auto-install required libraries? (y/n): ", end="")
        try:
            ans = input().strip().lower()
            if ans == "y":
                print("  Installing core requirements...")
                subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        except Exception:
            pass

    # 3. AI Models
    missing_models = [m for m in info["models"] if m["status"] == "missing"]
    ready_models = [m for m in info["models"] if m["status"] == "ready"]

    print(f"\n  AI Models Status: {len(ready_models)}/{len(info['models'])} ready")
    for m in info["models"]:
        mark = "[READY]" if m["status"] == "ready" else "[MISSING / MOCK FALLBACK]"
        print(f"    - {m['name']} ({m['size_mb']}MB): {mark}")

    if missing_models:
        print("\n" + "-" * 60)
        print("  💡 Options for AI Models:")
        print("    [1] Continue with Instant Mock / Simulation Mode (Recommended for quick start)")
        print("    [2] Download models now (Whisper, YOLOv8)")
        print("    [3] Assign existing local model file path")
        print("-" * 60)
        print("  Select option [1/2/3] (default 1): ", end="")
        try:
            choice = input().strip()
            if choice == "2":
                from download_models import download_all
                download_all("low_end")
            elif choice == "3":
                for mm in missing_models:
                    print(f"  Enter file path for {mm['name']} (or press Enter to skip): ", end="")
                    p = input().strip()
                    if p and Path(p).exists():
                        checker.assign_model_path(mm["id"], p)
                        print(f"  ✓ Assigned {mm['name']} -> {p}")
            else:
                config = get_config()
                config.set("system.mock_mode", True)
                config.save()
                print("  ✓ Mock Simulation mode enabled. Zero heavy downloads required!")
        except (EOFError, KeyboardInterrupt):
            pass

    print("=" * 60 + "\n")
    return True


def run_backend(host: str = "127.0.0.1", port: int = 8000):
    """Start the FastAPI backend server."""
    try:
        import uvicorn
        uvicorn.run("src.api.main:app", host=host, port=port, log_level="info")
    except Exception as e:
        logger.error(f"✗ Backend server crashed: {e}")


def run_frontend(port: int = 5173):
    """Start Vite frontend if node_modules exists, else notify."""
    frontend_dir = Path("./frontend")
    if not frontend_dir.exists():
        return

    npm_bin = shutil.which("npm.cmd") or shutil.which("npm")
    if not npm_bin:
        logger.warning("⚠ Node.js/npm not found in PATH. Make sure frontend is accessible.")
        return

    if not (frontend_dir / "node_modules").exists():
        logger.info("📦 Installing frontend npm dependencies...")
        subprocess.run([npm_bin, "install"], cwd=str(frontend_dir), shell=True)

    logger.info("🚀 Starting React + Vite development server...")
    subprocess.run([npm_bin, "run", "dev", "--", "--port", str(port)], cwd=str(frontend_dir), shell=True)


def main():
    parser = argparse.ArgumentParser(description="Antigravity Web App Launcher")
    parser.add_argument("--online", action="store_true", help="Bind to 0.0.0.0 for network / online access")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Backend host")
    parser.add_argument("--backend-port", type=int, default=8000, help="Backend port")
    parser.add_argument("--frontend-port", type=int, default=5173, help="Frontend port")
    parser.add_argument("--skip-checks", action="store_true", help="Skip dependency checks")
    parser.add_argument("--no-browser", action="store_true", help="Do not open browser automatically")

    args = parser.parse_args()

    host = "0.0.0.0" if args.online else args.host

    checker = SystemChecker()
    if not args.skip_checks:
        prompt_missing_dependencies(checker)

    # Launch backend in a separate thread
    backend_thread = threading.Thread(
        target=run_backend,
        kwargs={"host": host, "port": args.backend_port},
        daemon=True,
    )
    backend_thread.start()

    time.sleep(1.5)

    # Open browser
    if not args.no_browser:
        app_url = f"http://localhost:{args.frontend_port}"
        logger.info(f"🌐 Opening web application at {app_url}...")
        webbrowser.open(app_url)

    # Run frontend in main thread
    run_frontend(args.frontend_port)


if __name__ == "__main__":
    main()
