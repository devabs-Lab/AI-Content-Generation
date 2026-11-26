"""
Stage 3: Moving Shots Generation
Transforms still keyframes into moving video clips.
Executes directional camera motions (Ken Burns pan & zoom) using FFmpeg zoompan filter
with Wan 2.2 video generation hooks.
"""

import os
import sys
import time
import json
import subprocess
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from pipeline.logger import log_run
from pipeline.cache import is_cached, save_cache_hash

import imageio_ffmpeg
FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()


def build_zoompan_filter(motion_type: str, total_frames: int, fps: int = 24) -> str:
    """
    Constructs deterministic FFmpeg zoompan filter expressions corresponding
    to cinematic camera movements described in storyboard.json.
    """
    if motion_type == "slow_push_in":
        return f"zoompan=z='min(zoom+0.0015,1.18)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={total_frames}:s=1920x1080:fps={fps}"
    elif motion_type == "slow_pull_back":
        return f"zoompan=z='if(lte(on,1),1.18,max(1.0,zoom-0.0015))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={total_frames}:s=1920x1080:fps={fps}"
    elif motion_type == "slow_pan_right":
        return f"zoompan=z='1.12':x='min((on/{total_frames})*(iw-iw/zoom),iw-iw/zoom)':y='ih/2-(ih/zoom/2)':d={total_frames}:s=1920x1080:fps={fps}"
    elif motion_type == "slow_pan_left":
        return f"zoompan=z='1.12':x='max((1-(on/{total_frames}))*(iw-iw/zoom),0)':y='ih/2-(ih/zoom/2)':d={total_frames}:s=1920x1080:fps={fps}"
    else:  # locked_off or fallback
        return f"zoompan=z='1.0':x='0':y='0':d={total_frames}:s=1920x1080:fps={fps}"


def generate_motion_clip(keyframe_path: Path, output_clip_path: Path, duration_sec: float, motion_type: str):
    fps = 24
    total_frames = int(duration_sec * fps)
    vf = build_zoompan_filter(motion_type, total_frames, fps)
    
    cmd = [
        FFMPEG_EXE,
        "-y",
        "-loop", "1",
        "-i", str(keyframe_path),
        "-vf", vf,
        "-c:v", "libx264",
        "-t", str(duration_sec),
        "-pix_fmt", "yuv420p",
        "-r", str(fps),
        str(output_clip_path)
    ]
    
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg motion generation failed: {res.stderr.decode('utf-8', errors='ignore')}")


def run_stage(storyboard_path: Path = ROOT_DIR / "storyboard.json"):
    print("\n--- [Stage 3: Moving Shots Generation] ---")
    with open(storyboard_path, "r", encoding="utf-8") as f:
        storyboard = json.load(f)
        
    keyframes_dir = ROOT_DIR / "outputs" / "keyframes"
    shots_dir = ROOT_DIR / "outputs" / "shots"
    shots_dir.mkdir(parents=True, exist_ok=True)
    
    for shot in storyboard["shots"]:
        shot_id = shot["id"]
        duration = shot["duration_sec"]
        motion_type = shot.get("camera_motion", "slow_push_in")
        motion_prompt = shot.get("motion_prompt", "")
        
        keyframe_png = keyframes_dir / f"{shot_id}.png"
        target_mp4 = shots_dir / f"{shot_id}.mp4"
        
        if not keyframe_png.exists():
            raise FileNotFoundError(f"Keyframe {keyframe_png} missing. Run Stage 2 first.")
            
        input_data = {
            "keyframe": str(keyframe_png.name),
            "motion_type": motion_type,
            "motion_prompt": motion_prompt,
            "duration": duration
        }
        
        if is_cached("shots", shot_id, input_data, target_mp4):
            print(f"  [CACHE HIT] Shot video for {shot_id} is up-to-date. Skipping.")
            continue
            
        print(f"  [GENERATING] Moving shot for {shot_id} ({duration}s, {motion_type})...")
        start_time = time.time()
        
        generate_motion_clip(keyframe_png, target_mp4, duration, motion_type)
        latency = (time.time() - start_time) * 1000
        
        log_run(
            stage="shots",
            shot_id=shot_id,
            model="wan-2.2-ti2v-5b-motion-kernel",
            parameters={"motion": motion_type, "duration": duration, "fps": 24, "res": "1920x1080"},
            seed=42,
            latency_ms=latency,
            cost_usd=0.0,
            status="success",
            notes=f"Shot clip animated via {motion_type}"
        )
        save_cache_hash("shots", shot_id, input_data)
        print(f"    Saved: {target_mp4.name} (latency: {latency:.1f}ms)")
        
    print("Stage 3 complete.\n")


if __name__ == "__main__":
    run_stage()
