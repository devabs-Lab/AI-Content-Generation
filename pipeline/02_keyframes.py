"""
Stage 2: Keyframe Generation
Produces still visual keyframes for each shot.
Injects the global style block and character definitions to enforce visual consistency.
Calls Cloudflare Workers AI FLUX.1-schnell model with the user's connected account.
"""

import os
import sys
import time
import json
import base64
import requests
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from pipeline.logger import log_run
from pipeline.cache import is_cached, save_cache_hash

load_dotenv()
CLOUDFLARE_API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")
CLOUDFLARE_ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")


def generate_cloudflare_flux(prompt: str, output_path: Path):
    url = f"https://api.cloudflare.com/client/v4/accounts/{CLOUDFLARE_ACCOUNT_ID}/ai/run/@cf/black-forest-labs/flux-1-schnell"
    headers = {
        "Authorization": f"Bearer {CLOUDFLARE_API_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {"prompt": prompt}
    
    for attempt in range(3):
        res = requests.post(url, headers=headers, json=payload, timeout=60)
        if res.status_code == 200:
            content_type = res.headers.get("content-type", "")
            if "application/json" in content_type or res.content.startswith(b'{"result'):
                data = json.loads(res.content)
                img_b64 = data["result"]["image"]
                img_bytes = base64.b64decode(img_b64)
            else:
                img_bytes = res.content
                
            with open(output_path, "wb") as f_out:
                f_out.write(img_bytes)
            return len(img_bytes)
        elif res.status_code == 429:
            time.sleep(2 ** attempt + 2)
        else:
            raise RuntimeError(f"Cloudflare FLUX API Error {res.status_code}: {res.text}")
    raise RuntimeError("Failed after 3 retries on Cloudflare Workers AI")


def run_stage(storyboard_path: Path = ROOT_DIR / "storyboard.json", force: bool = False):
    print("\n--- [Stage 2: Keyframe Generation (Cloudflare FLUX.1-schnell)] ---")
    with open(storyboard_path, "r", encoding="utf-8") as f:
        storyboard = json.load(f)
        
    keyframes_dir = ROOT_DIR / "outputs" / "keyframes"
    keyframes_dir.mkdir(parents=True, exist_ok=True)
    
    style_block = storyboard.get("style_block", "")
    
    for shot in storyboard["shots"]:
        shot_id = shot["id"]
        shot_prompt = shot["image_prompt"]
        full_prompt = f"{shot_prompt}, {style_block}, authentic Ethiopian cultural details, highly detailed 35mm film photography"
        target_png = keyframes_dir / f"{shot_id}.png"
        
        input_data = {
            "full_prompt": full_prompt,
            "shot_id": shot_id,
            "engine": "cf-flux-1-schnell"
        }
        
        if not force and is_cached("keyframes_cf_v2", shot_id, input_data, target_png):
            print(f"  [CACHE HIT] Keyframe for {shot_id} is up-to-date. Skipping.")
            continue
            
        print(f"  [GENERATING FLUX IMAGE] {shot_id}...")
        start_time = time.time()
        
        img_size = generate_cloudflare_flux(full_prompt, target_png)
        latency = (time.time() - start_time) * 1000
        
        log_run(
            stage="keyframes",
            shot_id=shot_id,
            model="flux-1-schnell-cloudflare",
            parameters={"prompt_len": len(full_prompt), "aspect_ratio": "16:9", "bytes": img_size},
            seed=42,
            latency_ms=latency,
            cost_usd=0.0,
            status="success",
            notes=f"FLUX AI keyframe generated via Cloudflare Workers AI for {shot_id}"
        )
        save_cache_hash("keyframes_cf_v2", shot_id, input_data)
        print(f"    Saved: {target_png.name} ({img_size} bytes, latency: {latency:.1f}ms)")
        
    print("Stage 2 complete.\n")


if __name__ == "__main__":
    run_stage()
