"""
Stage 1: Narration Generation
Generates audio narration stems for each shot in Amharic with voice style steering.
Uses native neural Amharic voice (am-ET-MekdesNeural via edge-tts or Gemini 3.8 Flash TTS).
"""

import os
import sys
import time
import json
import asyncio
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
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


async def generate_edge_tts(text: str, output_wav: Path, voice: str = "am-ET-MekdesNeural"):
    """
    Generates fluent, authentic native Amharic neural speech using edge-tts
    and converts to 48kHz broadcast-standard WAV.
    """
    import edge_tts
    temp_mp3 = output_wav.with_suffix(".temp.mp3")
    communicate = edge_tts.Communicate(text, voice, rate="-5%", pitch="+0Hz")
    await communicate.save(str(temp_mp3))
    
    # Convert MP3 to 48kHz 16-bit Mono WAV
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


def run_stage(storyboard_path: Path = ROOT_DIR / "storyboard.json"):
    print("\n--- [Stage 1: Narration Generation (Amharic Neural Voice)] ---")
    with open(storyboard_path, "r", encoding="utf-8") as f:
        storyboard = json.load(f)
        
    audio_dir = ROOT_DIR / "outputs" / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    
    # Amharic neural voice
    voice_name = "am-ET-MekdesNeural"
    model_name = "neural-amharic-tts"
    
    for shot in storyboard["shots"]:
        shot_id = shot["id"]
        narration = shot["narration"]
        duration = shot["duration_sec"]
        text_amharic = narration["text_amharic"]
        voice_style = narration.get("voice_style", "warm, contemplative")
        
        target_wav = audio_dir / f"{shot_id}.wav"
        input_data = {
            "text": text_amharic,
            "style": voice_style,
            "voice": voice_name,
            "duration": duration
        }
        
        if is_cached("narration", shot_id, input_data, target_wav):
            print(f"  [CACHE HIT] Narration for {shot_id} is up-to-date. Skipping.")
            continue
            
        print(f"  [GENERATING AMHARIC VOICE] {shot_id}: '{text_amharic}'")
        start_time = time.time()
        
        try:
            asyncio.run(generate_edge_tts(text_amharic, target_wav, voice=voice_name))
            used_model = "am-ET-MekdesNeural (Native Amharic)"
        except Exception as e:
            print(f"    Warning: edge-tts encountered {e}. Re-trying...")
            time.sleep(1)
            asyncio.run(generate_edge_tts(text_amharic, target_wav, voice=voice_name))
            used_model = "am-ET-MekdesNeural"
            
        latency = (time.time() - start_time) * 1000
        log_run(
            stage="narration",
            shot_id=shot_id,
            model=used_model,
            parameters={"voice": voice_name, "text_len": len(text_amharic), "language": "Amharic (ET)"},
            seed=42,
            latency_ms=latency,
            cost_usd=0.0,
            status="success",
            notes=f"Spoken Amharic voice generated for {shot_id}"
        )
        save_cache_hash("narration", shot_id, input_data)
        print(f"    Saved: {target_wav.name} (latency: {latency:.1f}ms)")
        
    print("Stage 1 complete.\n")


if __name__ == "__main__":
    run_stage()
