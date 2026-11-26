import sys
from pathlib import Path
import importlib.util

ROOT_DIR = Path(__file__).resolve().parent.parent

def run_stage(storyboard_path=None):
    spec = importlib.util.spec_from_file_location("stage1", str(ROOT_DIR / "pipeline" / "01_narration.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if storyboard_path:
        mod.run_stage(storyboard_path)
    else:
        mod.run_stage()

if __name__ == "__main__":
    run_stage()
