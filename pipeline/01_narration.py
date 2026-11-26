"""
Stage 1: Narration Generation
Generates audio narration stems for each shot in Amharic with voice style steering.
Directly calls Addis Assistant Voice API (voice: am-sara 'Motherly warm inspiring delivery')
and decodes high-fidelity 48kHz audio.
"""

import os
import sys
import time
import json
import uuid
import base64
import requests
import subprocess
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from pipeline.logger import log_run
from pipeline.cache import is_cached, save_cache_hash

import imageio_ffmpeg
FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()

load_dotenv()
ADDIS_API_KEY = os.getenv("ADDIS-AI_API_KEY") or os.getenv("ADDIS_AI_API_KEY")


def generate_addis_assistant(text: str, output_wav: Path, voice_id: str = "am-sara") -> bool:
    if not ADDIS_API_KEY:
        return False
        
    url = "https://api.addisassistant.com/api/v1/voice/generations"
    headers = {
        "x-api-key": ADDIS_API_KEY,
        "Content-Type": "application/json"
    }
    payload = {
        "client_request_id": str(uuid.uuid4()),
        "voice_id": voice_id,
        "language": "am",
        "text": text,
        "output_format": "mp3_44100"
    }
    for attempt in range(3):
        try:
            res = requests.post(url, headers=headers, json=payload, timeout=40)
            if res.status_code in (200, 201):
                data = res.json().get("data", {})
                audio_field = data.get("audio", "")
                if "," in audio_field:
                    b64_str = audio_field.split(",", 1)[1]
                else:
                    b64_str = audio_field
                    
                audio_bytes = base64.b64decode(b64_str)
                temp_mp3 = output_wav.with_suffix(".addis.mp3")
                with open(temp_mp3, "wb") as f_out:
                    f_out.write(audio_bytes)
                    
                cmd = [
                    FFMPEG_EXE, "-y",
                    "-i", str(temp_mp3),
                    "-ar", "48000",
                    "-ac", "1",
                    "-c:a", "pcm_s16le",
                    str(output_wav)
                ]
                subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
                if temp_mp3.exists():
                    temp_mp3.unlink()
                return True
            else:
                print(f"    Addis API status {res.status_code}: {res.text[:150]}")
                time.sleep(2)
        except Exception as e:
            print(f"    Addis Assistant attempt {attempt+1} error: {e}")
            time.sleep(3)
    return False


def run_stage(storyboard_path: Path = ROOT_DIR / "storyboard.json", force: bool = False):
    print("\n--- [Stage 1: Narration Generation (Addis Assistant Voice)] ---")
    with open(storyboard_path, "r", encoding="utf-8") as f:
        storyboard = json.load(f)
        
    audio_dir = ROOT_DIR / "outputs" / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    
    for shot in storyboard["shots"]:
        shot_id = shot["id"]
        narration = shot["narration"]
        text_amharic = narration["text_amharic"]
        target_wav = audio_dir / f"{shot_id}.wav"
        
        # If target file exists and not empty, and not force, skip
        if not force and target_wav.exists() and target_wav.stat().st_size > 1000:
            print(f"  [EXISTS] Audio for {shot_id} already exists. Skipping.")
            continue
            
        print(f"  [GENERATING ADDIS AI VOICE] {shot_id}: '{text_amharic}'")
        start_time = time.time()
        
        success = generate_addis_assistant(text_amharic, target_wav, voice_id="am-sara")
        if not success:
            raise RuntimeError(f"Failed to generate voice for {shot_id} from Addis Assistant")
            
        latency = (time.time() - start_time) * 1000
        log_run(
            stage="narration",
            shot_id=shot_id,
            model="addis-assistant-am-sara",
            parameters={"voice_id": "am-sara", "text_len": len(text_amharic), "language": "Amharic"},
            seed=42,
            latency_ms=latency,
            cost_usd=0.002,
            status="success",
            notes=f"Generated via Addis Assistant am-sara for {shot_id}"
        )
        print(f"    Saved: {target_wav.name} (latency: {latency:.1f}ms)")
        
    print("Stage 1 complete.\n")


if __name__ == "__main__":
    run_stage()
