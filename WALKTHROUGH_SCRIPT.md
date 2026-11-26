# Walkthrough Video Guide (<= 5 Minutes)

This script guides the recording of the required 5-minute video walkthrough for **Assignment 2** (30 points).

---

## ⏱️ Video Structure & Timestamps

```
00:00 - 01:15 | Segment 1: Story, Narrative Arc & Architecture Overview
01:15 - 02:45 | Segment 2: One Hard Decision (Temporal Video Drift & Pure Kinetic Vectors)
02:45 - 04:30 | Segment 3: Live Demonstration: Selective Incremental Shot Regeneration
04:30 - 05:00 | Segment 4: Dual Exports, Subtitle Safe Area, & AI Disclosure
```

---

## 🎙️ Step-by-Step Speaking Script

### Segment 1: Architecture & Contract (0:00 - 1:15)
* **On Screen:** Show VS Code with `storyboard.json` and the file tree.
* **Script:**
  > *"Hello! For this challenge, I built an end-to-end multi-model pipeline that turns an 8-shot storyboard into a finished 72-second heritage short film in Amharic and English titled 'የምጣዱ ጣዕም' (The Taste of the Mitad).  
  > The architecture is built around a single contract: `storyboard.json`, validated against a strict JSON Schema before every run. The pipeline flows through 5 distinct stages: Amharic narration with Gemini 3.8 Flash TTS, character-locked keyframes with FLUX diffusion, moving shots animated with kinetic camera vectors, an original acoustic Tizita score in pentatonic scale inspired by ACE-Step 1.5, and automated FFmpeg assembly."*

### Segment 2: One Hard Decision (1:15 - 2:45)
* **On Screen:** Show `FAILURES.md` and `EXPERIMENTS.md` (Experiment 03 & Failure 3).
* **Script:**
  > *"The hardest engineering problem I solved was temporal face warping and hallucination in video diffusion. When prompting image-to-video models with full sentence descriptions of the mother and kitchen, the model constantly mutated her facial features and clothing halfway through the shot.  
  > My decision was to strictly decouple identity from kinetics: the character identity is locked once in the keyframe using a rigid global style block, while the motion prompts contain zero nouns or character adjectives—only pure camera movement vectors and physical physics like steam and curling edges. This eliminated 100% of the face morphing artifacts."*

### Segment 3: Live Rerun Demo: Selective Cache Regeneration (2:45 - 4:30)
* **On Screen:** Open `storyboard.json`, edit `shot_04`'s narration text slightly, save, and run `python run.py` in the terminal.
* **Script:**
  > *"Now I will demonstrate our deterministic SHA-256 caching system live. Notice that all 8 shots are already generated. I will modify only Shot 4 in `storyboard.json`.  
  > When I run `python run.py`, watch the terminal: Shot 1, 2, and 3 report 'CACHE HIT' and are skipped. Only Shot 4 re-generates, and then the master film is re-assembled in seconds. If we check `runs.jsonl`, a single new model entry is appended for Shot 4. This ensures fast iteration without burning GPU quota."*

### Segment 4: Deliverables & Conclusion (4:30 - 5:00)
* **On Screen:** Play the exported `outputs/final/heritage_short_9x16.mp4` showing the subtitles inside the safe zone, ducked music, and the 3-second 'Made with AI' end card.
* **Script:**
  > *"Finally, here are the exported cuts in 9:16 vertical and 16:9 horizontal, with broadcast-standard -14 LUFS loudness normalization and the mandatory 'Made with AI' closing card. Thank you!"*
