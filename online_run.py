"""
Online Run Launcher for Antigravity.
Binds to 0.0.0.0 for LAN/Cloud hosting with automatic dependency verification.
"""
import sys
from run_app import main

if __name__ == "__main__":
    sys.argv.append("--online")
    main()
