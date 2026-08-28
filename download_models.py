"""
Antigravity Model Downloader & Setup Script.

Standalone command-line tool and Python module to download required AI models
or verify system dependencies for the Antigravity video editor.
"""

import os
import sys
import argparse
import urllib.request
from pathlib import Path
from typing import Optional, Callable

from src.utils.logger import setup_logger
from src.utils.system_checker import SystemChecker, MODEL_SPECS

logger = setup_logger("antigravity.downloader")


class DownloadProgressBar:
    def __init__(self, filename: str):
        self.filename = filename
        self.last_percent = -1

    def __call__(self, block_num: int, block_size: int, total_size: int):
        downloaded = block_num * block_size
        if total_size > 0:
            percent = min(100, int(downloaded * 100 / total_size))
            if percent != self.last_percent and percent % 5 == 0:
                self.last_percent = percent
                downloaded_mb = downloaded / (1024 * 1024)
                total_mb = total_size / (1024 * 1024)
                sys.stdout.write(f"\r📥 Downloading {self.filename}: {percent}% ({downloaded_mb:.1f}/{total_mb:.1f} MB)")
                sys.stdout.flush()
                if percent == 100:
                    sys.stdout.write("\n")


def download_model(
    model_id: str,
    output_dir: str = "./models",
    progress_callback: Optional[Callable] = None,
) -> bool:
    """Download a single model weight file."""
    spec = next((m for m in MODEL_SPECS if m["id"] == model_id), None)
    if not spec:
        logger.error(f"✗ Unknown model ID: {model_id}")
        return False

    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    target_file = out_path / spec["file_name"]

    if target_file.exists():
        logger.info(f"✓ Model {spec['name']} already exists at {target_file}")
        return True

    url = spec["url"]
    logger.info(f"⏳ Downloading {spec['name']} ({spec['size_mb']} MB) from {url}...")

    try:
        if url.startswith("https://huggingface.co"):
            logger.info(f"ℹ Hugging Face model. Run: {spec['download_command']}")
            # For Hugging Face models, we invoke transformers or instruct user
            import subprocess
            res = subprocess.run(spec["download_command"], shell=True, capture_output=True, text=True)
            if res.returncode == 0:
                logger.info(f"✓ Hugging Face model cached successfully!")
                return True
            else:
                logger.warning(f"⚠ Transformers command returned: {res.stderr[:200]}")
                return False
        else:
            bar = DownloadProgressBar(spec["file_name"])
            urllib.request.urlretrieve(url, str(target_file), reporthook=bar)
            logger.info(f"✓ Downloaded {spec['name']} to {target_file}")
            return True
    except Exception as e:
        logger.error(f"✗ Failed to download {spec['name']}: {e}")
        if target_file.exists():
            target_file.unlink()
        return False


def download_all(profile: str = "low_end", output_dir: str = "./models"):
    """Download recommended models for a specific profile."""
    targets = {
        "low_end": ["whisper_tiny", "yolov8n"],
        "mid": ["whisper_base", "yolov8n", "distilbert_sentiment"],
        "high": ["whisper_base", "yolov8n", "blip_caption", "distilbert_sentiment"],
    }.get(profile, ["whisper_tiny", "yolov8n"])

    logger.info(f"🚀 Downloading models for profile: {profile} ({len(targets)} models)")
    for mid in targets:
        download_model(mid, output_dir)


def main():
    parser = argparse.ArgumentParser(description="Antigravity AI Model & Dependency Manager")
    parser.add_argument("--check", action="store_true", help="Check installed dependencies and model status")
    parser.add_argument("--download-all", action="store_true", help="Download all models for current profile")
    parser.add_argument("--model", type=str, help="Download specific model ID (e.g. whisper_tiny, yolov8n)")
    parser.add_argument("--profile", type=str, default="low_end", choices=["low_end", "mid", "high"], help="Performance profile")
    parser.add_argument("--assign-path", nargs=2, metavar=("MODEL_ID", "PATH"), help="Assign custom file path for model")

    args = parser.parse_args()
    checker = SystemChecker()

    if args.assign_path:
        mid, path = args.assign_path
        res = checker.assign_model_path(mid, path)
        print(res)
        return

    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stderr.reconfigure(encoding="utf-8")
        except (AttributeError, Exception):
            pass

    if args.check or (not args.download_all and not args.model):
        info = checker.check_all()
        print("\n=======================================================")
        print("  ANTIGRAVITY SYSTEM & AI MODEL DIAGNOSTICS")
        print("=======================================================")
        print(f"Overall Status: {info['status'].upper()}")
        print(f"FFmpeg Available: {info['ffmpeg']['available']} ({info['ffmpeg']['ffmpeg_path']})")
        print(f"Hardware: {info['hardware']['device_name']} | RAM: {info['hardware']['ram_total_gb']} GB")
        print("\n--- Python Libraries ---")
        for lib in info["libraries"]:
            mark = "[OK]" if lib["installed"] else ("[REQUIRED MISSING]" if lib["required"] else "[OPTIONAL AI MISSING]")
            print(f"  {mark} {lib['name']} (v{lib['version'] if lib['installed'] else 'not installed'}) - {lib['purpose']}")

        print("\n--- AI Models ---")
        for m in info["models"]:
            mark = "[READY]" if m["status"] == "ready" else "[MISSING / MOCK ACTIVE]"
            print(f"  {mark} {m['name']} ({m['size_mb']}MB) -> Path: {m['current_path']}")
            if m["status"] == "missing":
                print(f"       Download: {m['download_command']}")
        print("=======================================================\n")
        return

    if args.model:
        download_model(args.model)
    elif args.download_all:
        download_all(args.profile)


if __name__ == "__main__":
    main()
