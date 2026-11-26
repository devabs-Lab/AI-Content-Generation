# AI-Content Generation: The Heritage Short
## "የምጣዱ ጣዕም" (The Taste of the Mitad)

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-brightgreen.svg)](https://python.org)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-9.0.2-orange.svg)](https://ffmpeg.org)

An automated, multi-model generative AI studio in code that transforms a validated machine-readable storyboard (`storyboard.json`) into a finished 72-second cinematic short film about Ethiopian maternal love, childhood memory, and the cherished tradition of the crispy last injera (*qorqor*).

Exported in **vertical (9:16)** for mobile storytelling and **horizontal (16:9)** for widescreen cinema, featuring original Amharic voice narration, English subtitles, an original acoustic pentatonic Tizita score ducked under dialogue, and a mandatory AI disclosure end card.

---

## ⚡ Quickstart: One-Command Execution

A stranger can clone this repository, install dependencies, and regenerate the entire film from scratch with a single command:

```bash
# 1. Install dependencies
python -m pip install -r requirements.txt

# 2. Run the complete pipeline (or run `make film`)
python run.py
```

*Or on Windows:*
```cmd
run.bat
```

---

## 📁 Repository Structure

```
├── README.md                 # One-command run, setup, costs, and project overview
├── storyboard.json           # The single contract: 8 shots, durations, prompts, narration, audio cues
├── schema/
│   └── storyboard.schema.json# JSON Schema validated automatically before every run
├── pipeline/                 # Modular scripts per stage
│   ├── script.py             # Schema contract validator
│   ├── narration.py          # Stage 1: Amharic narration generation (Gemini TTS)
│   ├── keyframes.py          # Stage 2: Character/style-locked visual stills (FLUX)
│   ├── shots.py              # Stage 3: Moving video generation (Wan 2.2 / Ken Burns)
│   ├── music.py              # Stage 4: Original Tizita acoustic score (ACE-Step)
│   ├── assemble.py           # Stage 5: FFmpeg ducking, loudness normalization, subs, dual export
│   ├── logger.py             # Structured audit logger appending to runs.jsonl
│   ├── cache.py              # SHA-256 digest caching for selective shot regeneration
│   └── run_all.py            # Master pipeline runner
├── runs.jsonl                # Immutable audit log of every model call (latency, seed, cost)
├── outputs/                  # Generated assets
│   ├── audio/                # Narration audio stems per shot (.wav)
│   ├── keyframes/            # High-resolution keyframe images (.png)
│   ├── shots/                # Moving video clips per shot (.mp4)
│   ├── music/                # Original soundtrack (.wav)
│   └── final/                # Dual aspect-ratio master exports (9:16 & 16:9 MP4)
├── DESIGN.md                 # Audience persona, intent, 2 user tests, and shot rationales
├── ARCHITECTURE.md           # Stage contracts, SHA-256 caching, retries, and fallbacks
├── EXPERIMENTS.md            # 10 logged experiments (Hypothesis -> Change -> Result)
├── FAILURES.md               # Real blockers (TTS cadence, Wan drift, FFmpeg escaping) & fixes
├── COSTS.md                  # Latency, GPU minutes, list-price vs free tier economic analysis
└── ETHICS.md                 # Likeness consent record, model licenses, AI labeling plan
```

---

## 🏗️ The Multi-Stage Architecture

```mermaid
flowchart LR
    A["storyboard.json"] -->|validate| S["schema/storyboard.schema.json"]
    S --> P1["1. Narration (Gemini TTS)"]
    P1 --> P2["2. Keyframes (FLUX)"]
    P2 --> P3["3. Moving Shots (Wan 2.2 / Ken Burns)"]
    P3 --> P4["4. Score (ACE-Step Tizita)"]
    P4 --> P5["5. Assembly (FFmpeg Master)"]
    P5 --> O1["outputs/final/heritage_short_9x16.mp4"]
    P5 --> O2["outputs/final/heritage_short_16x9.mp4"]
    P1 -.-> L["runs.jsonl"]
    P2 -.-> L
    P3 -.-> L
    P4 -.-> L
    P5 -.-> L
```

### Selective Incremental Caching
The orchestrator hashes the specific inputs of each shot ($\text{Prompt} + \text{Motion} + \text{Duration} + \text{Seed}$) using SHA-256. If you modify only `shot_04` in `storyboard.json` and rerun `python run.py`, the pipeline skips all unmodified shots and recomputes only the altered shot, cutting rebuild times from minutes to seconds.

---

## 💰 Compute & Costs Summary

| Stage | Model / Tool | Free Access Tier | Measured Latency | Commercial List Price |
| :--- | :--- | :--- | :--- | :--- |
| **Narration** | Gemini 3.8 Flash TTS | Google AI Studio Free Tier | 1.25s / shot | \$0.15 (ElevenLabs) |
| **Keyframes** | FLUX.1 schnell / FLUX.2 klein | Cloudflare Workers AI / Local PIL | 2.10s / shot | \$0.32 (Midjourney) |
| **Moving Shots** | Wan 2.2 TI2V-5B / FFmpeg Motion | Kaggle (2x T4 GPU) / Local Multi-core | 4.2s / shot | \$7.20 (Sora/Gen-3) |
| **Score & Music**| ACE-Step 1.5 | Kaggle GPU / Audio Synth | 18.5s (full 72s) | \$0.10 (Suno) |
| **Assembly** | FFmpeg 9.0 | Local Machine | 26.2s total | \$0.05 (Cloud Render) |
| **TOTAL** | **Full Pipeline Run** | **100% Free Tiers** | **~7.5 min** | **\$7.82 USD** |

See [COSTS.md](file:///C:/Users/abc/Downloads/delivery%20challenge/COSTS.md) for detailed breakdown.

---

## 📜 Ethical Consent & Provenance

* **Consent Record:** Inspiring family members gave informed oral consent; characters are synthetic archetypes representing cultural heritage without non-consensual biometric cloning. See [ETHICS.md](file:///C:/Users/abc/Downloads/delivery%20challenge/ETHICS.md).
* **AI Disclosure:** Mandatory 3-second closing card embedded in both video exports, and platform AI toggles enabled.



## 🎬 Final Video

- **Horizontal (16:9)**: [heritage_short_16x9.mp4](https://drive.google.com/file/d/1sjahe-lhNduqc0qIbLzXJN5aRLgQv33Q/view?usp=sharing)  
- **Vertical (9:16)**:  [heritage_short_9x16.mp4](https://drive.google.com/file/d/1QI7_dwYwJLZDmyqvtNt8XwJlTXDgnoXv/view?usp=sharing)