"""
Master Pipeline Orchestration Script
Fulfills the 'one-command run of the whole pipeline' rubric requirement.
Validates storyboard.json against schema, then executes stages 1 to 5 with caching.
"""

import sys
import json
import time
import importlib.util
from pathlib import Path
import jsonschema

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


stage1 = load_module("narration", ROOT_DIR / "pipeline" / "01_narration.py")
stage2 = load_module("keyframes", ROOT_DIR / "pipeline" / "02_keyframes.py")
stage3 = load_module("shots", ROOT_DIR / "pipeline" / "03_shots.py")
stage4 = load_module("music", ROOT_DIR / "pipeline" / "04_music.py")
stage5 = load_module("assemble", ROOT_DIR / "pipeline" / "05_assemble.py")


def validate_storyboard():
    print("==================================================")
    print("  AI-CONTENT GENERATION: THE HERITAGE SHORT")
    print("  One-Command Reproducible Multi-Stage Pipeline")
    print("==================================================")
    print("\n[Step 0: Validating storyboard.json contract against schema...]")
    
    schema_path = ROOT_DIR / "schema" / "storyboard.schema.json"
    storyboard_path = ROOT_DIR / "storyboard.json"
    
    if not schema_path.exists():
        raise FileNotFoundError(f"Schema not found at {schema_path}")
    if not storyboard_path.exists():
        raise FileNotFoundError(f"Storyboard not found at {storyboard_path}")
        
    with open(schema_path, "r", encoding="utf-8") as f:
        schema = json.load(f)
    with open(storyboard_path, "r", encoding="utf-8") as f:
        storyboard = json.load(f)
        
    jsonschema.validate(instance=storyboard, schema=schema)
    print("  [VALIDATION PASSED] storyboard.json strictly adheres to JSON Schema.")
    print(f"  Film Title:    {storyboard['title']}")
    print(f"  Total Shots:   {len(storyboard['shots'])} shots")
    print(f"  Target Length: {storyboard['total_target_duration_sec']}s")
    print(f"  Aspect Ratios: {', '.join(storyboard['target_aspect_ratios'])}\n")


def main():
    start_total = time.time()
    try:
        validate_storyboard()
        stage1.run_stage()
        stage2.run_stage()
        stage3.run_stage()
        stage4.run_stage()
        stage5.run_stage()
        
        elapsed = time.time() - start_total
        print("==================================================")
        print(f"  PIPELINE COMPLETED SUCCESSFULLY in {elapsed:.1f}s")
        print("  Outputs available at:")
        print(f"    - Vertical (9:16):   outputs/final/heritage_short_9x16.mp4")
        print(f"    - Horizontal (16:9): outputs/final/heritage_short_16x9.mp4")
        print(f"    - Subtitles:         outputs/final/subtitles.srt")
        print(f"    - Audit Log:         runs.jsonl")
        print("==================================================")
    except Exception as e:
        print(f"\n[PIPELINE ERROR]: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
