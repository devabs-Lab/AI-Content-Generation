"""
Cache manager using SHA-256 digests over stage inputs.
Ensures selective regeneration: only shots whose contracts change are re-run.
"""

import hashlib
import json
from pathlib import Path
from typing import Any

CACHE_DIR = Path(__file__).resolve().parent.parent / "outputs" / ".cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def compute_hash(data: Any) -> str:
    serialized = json.dumps(data, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def is_cached(stage: str, item_id: str, input_data: Any, target_output_file: Path) -> bool:
    if not target_output_file.exists() or target_output_file.stat().st_size == 0:
        return False
    
    hash_file = CACHE_DIR / f"{stage}_{item_id}.hash"
    if not hash_file.exists():
        return False
        
    current_hash = compute_hash(input_data)
    stored_hash = hash_file.read_text(encoding="utf-8").strip()
    return current_hash == stored_hash


def save_cache_hash(stage: str, item_id: str, input_data: Any):
    hash_file = CACHE_DIR / f"{stage}_{item_id}.hash"
    current_hash = compute_hash(input_data)
    hash_file.write_text(current_hash, encoding="utf-8")
