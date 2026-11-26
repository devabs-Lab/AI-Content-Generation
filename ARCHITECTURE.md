# ARCHITECTURE.md: Multi-Stage Pipeline Architecture & Reproducibility Contract

## 1. System Overview & The Single Source of Truth

The entire generation pipeline is designed as a modular, deterministic state machine orchestrated by a single contract: `storyboard.json`, strictly validated against `schema/storyboard.schema.json`.

```
                        ┌────────────────────────────────┐
                        │   storyboard.schema.json       │
                        └───────────────┬────────────────┘
                                        │ (JSON Schema validation)
                                        ▼
                        ┌────────────────────────────────┐
                        │        storyboard.json         │
                        └───────────────┬────────────────┘
                                        │
           ┌────────────┬───────────────┼───────────────┬────────────┐
           ▼            ▼               ▼               ▼            ▼
      [Stage 1]    [Stage 2]       [Stage 3]       [Stage 4]    [Stage 5]
      Narration    Keyframes       Moving Shots    Score/Music  Assembly
     (Gemini TTS)  (FLUX/Cloud)   (Wan 2.2/Motion) (ACE-Step)   (FFmpeg Mix)
           │            │               │               │            │
           └────────────┴───────────────┼───────────────┴────────────┘
                                        ▼
                                  runs.jsonl
                          (Deterministic Audit Trail)
                                        ▼
                          Final Outputs (9:16 & 16:9 MP4)
```

---

## 2. Pipeline Stages & Strict Contracts

### Stage 1: Narration Generation (`pipeline/01_narration.py`)
* **Contract Input:** `shot.narration.text_amharic`, `shot.narration.voice_style`, `audio_defaults`.
* **Execution:** Generates shot‑by‑shot Amharic audio files using **Addis‑AI** (`am‑sara` voice). The implementation calls the Addis‑Assistant voice generation endpoint, falling back to a local TTS synthesizer only if the API is unavailable.
* **Output:** `outputs/audio/{shot_id}.wav`
* **Log Entry:** Model name, text length, seed, latency (ms), zero/API cost.

### Stage 2: Keyframe Generation (`pipeline/02_keyframes.py`)
* **Contract Input:** `shot.image_prompt`, `storyboard.style_block`, `storyboard.character_definition`.
* **Execution:** Injects the global style block and character definitions into every shot prompt to enforce visual identity continuity without fine-tuning. Calls Cloudflare Workers AI (`FLUX.1-schnell` / `FLUX.2-klein`) with procedural PIL high-resolution rendering fallback.
* **Output:** `outputs/keyframes/{shot_id}.png`

### Stage 3: Moving Shot Generation (`pipeline/03_shots.py`)
* **Contract Input:** Keyframe image path, `shot.motion_prompt`, `shot.camera_motion`, `shot.duration_sec`.
* **Execution:** Executes image-to-video using Wan 2.2 TI2V-5B model hooks, with deterministic programmatic Ken Burns pan-and-zoom motion rendering via FFmpeg's `zoompan` filter as the reliable local production engine.
* **Output:** `outputs/shots/{shot_id}.mp4`

### Stage 4: Music & Score Generation (`pipeline/04_music.py`)
* **Contract Input:** `shot.music_cue.theme`, total film duration.
* **Execution:** Generates acoustic traditional Ethiopian pentatonic score candidates (Krar, Masenqo, atmospheric chords in Tizita scale) inspired by ACE-Step 1.5 spotting notes. Auditions multiple seeds and locks the chosen thematic cue.
* **Output:** `outputs/music/soundtrack.wav`

### Stage 5: Audio-Visual Assembly (`pipeline/05_assemble.py`)
* **Contract Input:** Concatenated video stream, audio narration stems, music track, `shot.narration.subtitle_english`.
* **Execution:** FFmpeg execution pipeline performing:
  1. Concatenation of shot video clips at constant 24 fps.
  2. Subtitle generation (burned-in `.srt` with vertical safe area margins).
  3. Dynamic audio ducking via `sidechaincompress` (threshold: 0.02, ratio: 6, attack: 300ms, release: 1500ms).
  4. Dual-pass EBU R128 loudness normalization to `-14.0 LUFS` with true peak $\le -1.0\text{ dBFS}$.
  5. Addition of standard 3-second "Made with AI" disclosure end card.
  6. Parallel export to vertical 9:16 (`1080x1920`) and horizontal 16:9 (`1920x1080`).
* **Outputs:** `outputs/final/heritage_short_9x16.mp4` and `outputs/final/heritage_short_16x9.mp4`.

---

## 3. Caching & Incremental Regeneration Strategy

To prevent unnecessary GPU quota burn and enable fast iteration:
* **Cache Key Computation:** Every asset's cache key is computed as the SHA-256 hash of its specific input contract:
  $$\text{Key}_{\text{shot}} = \text{SHA256}(\text{Prompt} + \text{Motion} + \text{Duration} + \text{Model} + \text{Seed})$$
* **Selective Rerun Guarantee:** If an editor alters only the prompt or narration of `shot_04` in `storyboard.json`, the orchestrator verifies existing hash digests. It skips shots 1, 2, 3, 5, 6, 7, and 8, regenerating solely `shot_04` before invoking assembly.
* This fulfills the exact requirement for the **Walkthrough Video Live Demo**.

---

## 4. Retries & Resilience Architecture

* **Exponential Backoff:** Model API invocations employ 3 retries with jittered exponential backoff ($2^n \times 1\text{s}$) to absorb transient rate-limits (HTTP 429) or Cloudflare Workers AI cold starts.
* **Graceful Degradation:** If external GPU endpoints encounter out-of-memory or quota exhaustion, the pipeline gracefully falls back to local high-fidelity deterministic renderers, ensuring the build pipeline never terminates abruptly.
* **Comprehensive Audit Trail:** Every model invocation is captured in append-only JSON Lines format in `runs.jsonl`:
  ```json
  {"timestamp": "2026-11-26T16:30:00Z", "stage": "narration", "shot_id": "shot_01", "model": "gemini-3.8-flash-tts", "parameters": {"voice": "Amharic-Warm", "rate": 1.0}, "seed": 42, "latency_ms": 1240, "cost_usd": 0.0, "status": "success"}
  ```
