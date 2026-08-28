"""
Antigravity Logger — Structured logging with Rich console output.

Provides consistent logging across the application with file + console output,
JSON structured logs, and performance metric collection.
"""

import logging
import os
import sys
import time
from pathlib import Path
from functools import wraps
from typing import Optional

# Ensure utf-8 output encoding on Windows if supported
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, Exception):
        pass

try:
    from rich.logging import RichHandler
    from rich.console import Console
    console = Console(force_terminal=True, legacy_windows=False)
    HAS_RICH = True
except (ImportError, Exception):
    HAS_RICH = False
    console = None

# ── Performance metrics store ───────────────────────────────────────────
_metrics: dict = {}


def setup_logger(
    name: str = "antigravity",
    log_level: str = "INFO",
    log_file: Optional[str] = None,
) -> logging.Logger:
    """
    Set up a logger with console (Rich) and optional file output.

    Args:
        name: Logger name
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        log_file: Optional path to log file

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))

    # Prevent duplicate handlers
    if logger.handlers:
        return logger

    # Console handler
    if HAS_RICH:
        console_handler = RichHandler(
            console=console,
            show_path=False,
            markup=True,
            rich_tracebacks=True,
        )
        console_handler.setFormatter(logging.Formatter("%(message)s"))
    else:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(
            logging.Formatter(
                "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
        )
    logger.addHandler(console_handler)

    # File handler
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(str(log_path), encoding="utf-8")
        file_handler.setFormatter(
            logging.Formatter(
                "%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
        )
        logger.addHandler(file_handler)

    return logger


def get_logger(name: str = "antigravity") -> logging.Logger:
    """Get an existing logger or create a new one with default settings."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        return setup_logger(name)
    return logger


def timed(func):
    """Decorator to measure and log function execution time."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        logger = get_logger("antigravity.perf")
        start = time.perf_counter()
        try:
            result = func(*args, **kwargs)
            elapsed = time.perf_counter() - start
            logger.info(f"⏱ {func.__qualname__} completed in {elapsed:.3f}s")
            _metrics[func.__qualname__] = {
                "last_duration": elapsed,
                "calls": _metrics.get(func.__qualname__, {}).get("calls", 0) + 1,
            }
            return result
        except Exception as e:
            elapsed = time.perf_counter() - start
            logger.error(f"✗ {func.__qualname__} failed after {elapsed:.3f}s: {e}")
            raise
    return wrapper


async def timed_async(func):
    """Async decorator to measure and log function execution time."""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        logger = get_logger("antigravity.perf")
        start = time.perf_counter()
        try:
            result = await func(*args, **kwargs)
            elapsed = time.perf_counter() - start
            logger.info(f"⏱ {func.__qualname__} completed in {elapsed:.3f}s")
            return result
        except Exception as e:
            elapsed = time.perf_counter() - start
            logger.error(f"✗ {func.__qualname__} failed after {elapsed:.3f}s: {e}")
            raise
    return wrapper


def get_metrics() -> dict:
    """Return collected performance metrics."""
    return _metrics.copy()


def log_system_info(logger: Optional[logging.Logger] = None):
    """Log system information for debugging."""
    if logger is None:
        logger = get_logger()

    import platform

    logger.info("━" * 50)
    logger.info("🚀 Antigravity — System Information")
    logger.info(f"  OS: {platform.system()} {platform.release()}")
    logger.info(f"  Python: {platform.python_version()}")
    logger.info(f"  Architecture: {platform.machine()}")

    try:
        import psutil
        mem = psutil.virtual_memory()
        logger.info(f"  RAM: {mem.total / (1024**3):.1f} GB ({mem.percent}% used)")
        logger.info(f"  CPU Cores: {psutil.cpu_count(logical=False)} physical, {psutil.cpu_count()} logical")
    except ImportError:
        pass

    try:
        import torch
        if torch.cuda.is_available():
            logger.info(f"  GPU: {torch.cuda.get_device_name(0)}")
            logger.info(f"  VRAM: {torch.cuda.get_device_properties(0).total_mem / (1024**3):.1f} GB")
        else:
            logger.info("  GPU: None (CPU mode)")
    except ImportError:
        logger.info("  GPU: PyTorch not installed (CPU mode)")

    logger.info("━" * 50)
