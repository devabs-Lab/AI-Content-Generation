"""
Audit logger for model calls in accordance with the Heritage Short specification.
Appends one structured JSON line per invocation to runs.jsonl.
"""

import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

RUNS_FILE = Path(__file__).resolve().parent.parent / "runs.jsonl"


def log_run(
    stage: str,
    shot_id: str,
    model: str,
    parameters: dict,
    seed: int,
    latency_ms: float,
    cost_usd: float = 0.0,
    status: str = "success",
    notes: str = ""
):
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "stage": stage,
        "shot_id": shot_id,
        "model": model,
        "parameters": parameters,
        "seed": seed,
        "latency_ms": round(latency_ms, 2),
        "cost_usd": cost_usd,
        "status": status,
        "notes": notes
    }
    with open(RUNS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry
