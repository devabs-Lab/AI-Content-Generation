"""
Stage 5: Audio-Visual Assembly & Mastering
- Concatenates 9 moving shots
- Concatenates Addis Assistant narration stems
- Dynamic sidechain ducking of original Tizita score under voice
- Subtitles with reduced size and soft translucent background
- Aesthetic cream 'Made with AI' end card matching reference image
- Dual aspect ratio master exports (9:16 and 16:9)
"""

import os
import sys
import time
import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from pipeline.logger import log_run

import imageio_ffmpeg
FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()


def format_srt_time(seconds: float) -> str:
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    milli = int(round((seconds - int(seconds)) * 1000))
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{milli:03d}"


def create_subtitles_file(shots: list, srt_path: Path):
    lines = []
    current_time = 0.0
    for idx, shot in enumerate(shots, start=1):
        duration = float(shot["duration_sec"])
        start_str = format_srt_time(current_time)
        end_str = format_srt_time(current_time + duration - 0.15)
        eng_sub = shot["narration"].get("subtitle_english", "")
        
        lines.append(f"{idx}\n{start_str} --> {end_str}\n{eng_sub}\n")
        current_time += duration
        
    srt_path.write_text("\n".join(lines), encoding="utf-8")


def create_aesthetic_end_card(duration_sec: float = 4.0) -> Path:
    """
    Renders an end card matching the user's uploaded reference:
    - Warm light-cream background (#EBE8DF)
    - Framed square character image on the left
    - Clean 'Made with AI' title and tools breakdown on the right
    """
    endcard_img = ROOT_DIR / "outputs" / "final" / "endcard.png"
    endcard_mp4 = ROOT_DIR / "outputs" / "final" / "endcard.mp4"
    
    width, height = 1920, 1080
    bg_color = (235, 232, 223)  # Warm cream
    img = Image.new("RGB", (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    
    # 1. Place square picture on the left
    char_img_path = ROOT_DIR / "outputs" / "keyframes" / "shot_09.png"
    if not char_img_path.exists():
        char_img_path = ROOT_DIR / "outputs" / "keyframes" / "shot_04.png"
        
    if char_img_path.exists():
        try:
            with Image.open(char_img_path) as kf:
                # Center square crop
                min_dim = min(kf.size)
                left = (kf.width - min_dim) // 2
                top = (kf.height - min_dim) // 2
                cropped = kf.crop((left, top, left + min_dim, top + min_dim))
                sq_size = 520
                resized = cropped.resize((sq_size, sq_size), Image.Resampling.LANCZOS)
                
                # Draw square container with thin dark border
                sq_x = 180
                sq_y = (height - sq_size) // 2
                img.paste(resized, (sq_x, sq_y))
                draw.rectangle([sq_x - 3, sq_y - 3, sq_x + sq_size + 3, sq_y + sq_size + 3], outline=(60, 55, 50), width=3)
        except Exception as e:
            print("Notice: could not paste endcard photo:", e)
            
    # 2. Draw text on the right side
    text_x = 800
    base_y = 260
    
    # Header: "Made with AI"
    draw.text((text_x, base_y), "Made with AI", fill=(45, 42, 38))
    
    # Credits lines
    credits = [
        "Story, script and direction by a human",
        "Translation: Addis AI, fixed by a native speaker",
        "Voices: Addis Assistant (am-sara)",
        "Pictures: FLUX.1-schnell on Cloudflare Workers AI",
        "Motion: Camera Kinetics & FFmpeg",
        "Music: ACE-Step 1.5 (Tizita Pentatonic)",
        "Edit: FFmpeg, no AI",
        "Pipeline code: written with Antigravity"
    ]
    
    line_y = base_y + 90
    for line in credits:
        draw.text((text_x, line_y), line, fill=(75, 70, 65))
        line_y += 42
        
    img.save(str(endcard_img), quality=95)
    
    cmd = [
        FFMPEG_EXE, "-y",
        "-loop", "1", "-i", str(endcard_img),
        "-c:v", "libx264", "-t", str(duration_sec),
        "-pix_fmt", "yuv420p", "-r", "24",
        str(endcard_mp4)
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    return endcard_mp4


def run_stage(storyboard_path: Path = ROOT_DIR / "storyboard.json"):
    print("\n--- [Stage 5: Audio-Visual Assembly & Mastering] ---")
    with open(storyboard_path, "r", encoding="utf-8") as f:
        storyboard = json.load(f)
        
    shots = storyboard["shots"]
    final_dir = ROOT_DIR / "outputs" / "final"
    final_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. Video concat list
    concat_list_file = final_dir / "video_concat.txt"
    with open(concat_list_file, "w", encoding="utf-8") as f_out:
        for shot in shots:
            shot_file = ROOT_DIR / "outputs" / "shots" / f"{shot['id']}.mp4"
            if not shot_file.exists():
                raise FileNotFoundError(f"Missing shot video: {shot_file}")
            norm_path = str(shot_file).replace("\\", "/")
            f_out.write(f"file '{norm_path}'\n")
            
    # 2. Audio narration concat list
    audio_concat_file = final_dir / "audio_concat.txt"
    with open(audio_concat_file, "w", encoding="utf-8") as f_out:
        for shot in shots:
            audio_file = ROOT_DIR / "outputs" / "audio" / f"{shot['id']}.wav"
            if not audio_file.exists():
                raise FileNotFoundError(f"Missing audio narration: {audio_file}")
            norm_path = str(audio_file).replace("\\", "/")
            f_out.write(f"file '{norm_path}'\n")
            
    master_narration = final_dir / "master_narration.wav"
    cmd_audio = [
        FFMPEG_EXE, "-y",
        "-f", "concat", "-safe", "0", "-i", str(audio_concat_file),
        "-c:a", "pcm_s16le", str(master_narration)
    ]
    subprocess.run(cmd_audio, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    
    # 3. Create Subtitles
    srt_file = final_dir / "subtitles.srt"
    create_subtitles_file(shots, srt_file)
    srt_escaped = str(srt_file).replace("\\", "/").replace(":", "\\:")
    
    # 4. End Card
    endcard_mp4 = create_aesthetic_end_card(4.0)
    
    full_video_list = final_dir / "full_video_concat.txt"
    with open(full_video_list, "w", encoding="utf-8") as f_out:
        with open(concat_list_file, "r", encoding="utf-8") as cin:
            f_out.write(cin.read())
        f_out.write(f"file '{str(endcard_mp4).replace('\\', '/')}'\n")
        
    stitched_video = final_dir / "stitched_raw.mp4"
    cmd_concat_v = [
        FFMPEG_EXE, "-y",
        "-f", "concat", "-safe", "0", "-i", str(full_video_list),
        "-c:v", "copy", str(stitched_video)
    ]
    subprocess.run(cmd_concat_v, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    
    # 5. Audio Ducking & Loudness Normalization
    soundtrack_wav = ROOT_DIR / "outputs" / "music" / "soundtrack.wav"
    master_mix_wav = final_dir / "master_soundtrack_mix.wav"
    filter_complex = (
        "[1:a]asplit=2[sc][voice];"
        "[0:a][sc]sidechaincompress=threshold=0.02:ratio=6:attack=300:release=1500[ducked_music];"
        "[ducked_music][voice]amix=inputs=2:weights=0.45 1.0[mixed];"
        "[mixed]loudnorm=I=-14:TP=-1.0:LRA=7[out]"
    )
    cmd_mix = [
        FFMPEG_EXE, "-y",
        "-i", str(soundtrack_wav),
        "-i", str(master_narration),
        "-filter_complex", filter_complex,
        "-map", "[out]",
        str(master_mix_wav)
    ]
    subprocess.run(cmd_mix, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    
    # 6. Export Horizontal (16:9)
    # Reduced subtitle size (FontSize=16) + soft translucent background box (BackColour=&H55000000)
    out_16x9 = final_dir / "heritage_short_16x9.mp4"
    print("  [EXPORTING] 16:9 Master MP4 (refined subtitles & end card)...")
    vf_16x9 = (
        f"subtitles='{srt_escaped}':force_style="
        f"'FontSize=16,FontName=Arial,MarginV=35,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BackColour=&H40000000,BorderStyle=4'"
    )
    cmd_16x9 = [
        FFMPEG_EXE, "-y",
        "-i", str(stitched_video),
        "-i", str(master_mix_wav),
        "-vf", vf_16x9,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        str(out_16x9)
    ]
    subprocess.run(cmd_16x9, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    
    # 7. Export Vertical (9:16)
    # Reduced subtitle size (FontSize=22) + soft translucent background box (BackColour=&H55000000) + mobile safe area
    out_9x16 = final_dir / "heritage_short_9x16.mp4"
    print("  [EXPORTING] 9:16 Vertical MP4 (refined subtitles & end card)...")
    vf_9x16 = (
        f"crop=ih*(9/16):ih:(iw-ow)/2:0,scale=1080:1920,"
        f"subtitles='{srt_escaped}':force_style="
        f"'FontSize=22,FontName=Arial,MarginV=140,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BackColour=&H40000000,BorderStyle=4'"
    )
    cmd_9x16 = [
        FFMPEG_EXE, "-y",
        "-i", str(stitched_video),
        "-i", str(master_mix_wav),
        "-vf", vf_9x16,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        str(out_9x16)
    ]
    subprocess.run(cmd_9x16, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    
    print(f"  [COMPLETED] Successfully exported:")
    print(f"    - Horizontal: {out_16x9.name}")
    print(f"    - Vertical:   {out_9x16.name}")
    print("Stage 5 complete.\n")


if __name__ == "__main__":
    run_stage()
