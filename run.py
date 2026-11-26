"""
One-command entry point to run the entire Heritage Short AI pipeline.
Usage:
    python run.py
"""
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
sys.path.append(str(ROOT_DIR))

from pipeline.run_all import main

if __name__ == "__main__":
    main()
