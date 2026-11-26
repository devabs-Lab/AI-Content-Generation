"""
Stage 0: Script & Storyboard Validation
Validates storyboard.json against schema/storyboard.schema.json
"""
import sys
import json
from pathlib import Path
import jsonschema

ROOT_DIR = Path(__file__).resolve().parent.parent

def validate():
    schema_path = ROOT_DIR / "schema" / "storyboard.schema.json"
    storyboard_path = ROOT_DIR / "storyboard.json"
    
    with open(schema_path, "r", encoding="utf-8") as f:
        schema = json.load(f)
    with open(storyboard_path, "r", encoding="utf-8") as f:
        storyboard = json.load(f)
        
    jsonschema.validate(instance=storyboard, schema=schema)
    print("Schema validation successful: storyboard.json is valid.")

if __name__ == "__main__":
    validate()
