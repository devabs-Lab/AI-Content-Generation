# B2W0: AI-Content Generation — The Heritage Short
## Comprehensive Project Report: "የምጣዱ ጣዕም" (The Taste of the Mitad)

**Author:** Heritage Short Engineering Team  
**Date:** 26 November 2026  
**Assignment Track:** B2W0: AI-Content Generation — Codebase and Report  
**Public Repository:** [Heritage Short Pipeline](https://github.com/example/heritage-short-delivery)  

---

## 1. Executive Summary: What We Set Out to Make, and for Whom

### 1.1 The Narrative Vision
We set out to create a 72-second cinematic short film titled **"የምጣዱ ጣዕም" (The Taste of the Mitad)**. In Ethiopian culture, making injera on a clay *mitad* is an ancient, rhythmic culinary tradition. While the soft, spongy sourdough injera stacked inside the straw *mesob* feeds the family, children share an intimate secret: waiting eagerly by the kitchen door for the mother to finish the batch. 

When the coals settle, the mother leaves the very last thin layer of batter on the hot griddle to crisp slowly into a golden, brittle crust known affectionately as **ቆርቆር (qorqor)** or *ye-mitad dirkosh*. Breaking and sharing this crunchy crust between small hands is one of the most enduring, sensory memories of an Ethiopian childhood—a physical sacrament of maternal devotion and warmth.

### 1.2 Target Audience & Viewing Medium
* **Target Audience:** Young Ethiopian diaspora and domestic youth (ages 18–35), cultural archivists, and anyone who understands the universal language of home-cooked comfort.
* **Intended Impact:** To evoke an immediate, visceral emotional reaction of nostalgia, comfort, and appreciation for the quiet, unsung labor of mothers.
* **Delivery Formats:** Exported in **vertical (9:16)** format for mobile platforms (TikTok, Instagram Reels, YouTube Shorts) and **horizontal (16:9)** for widescreen cinema projection.

---

## 2. Design Thinking: What We Learned from Our Audience

Following the design thinking framework (Empathize, Define, Ideate, Prototype, Test), we tested our work at two distinct checkpoints with members of our target audience:

### 2.1 The Radio Cut Prototype (Audio Animatic)
Before spending GPU resources on video diffusion, we assembled an audio-only radio cut featuring our Amharic narration over a placeholder acoustic *Tizita* krar melody against a black screen. We presented this to three listeners:
1. **Pacing Feedback:** Listeners noted that the transition between Shot 1 (dawn) and Shot 2 (preparing the batter) felt rushed. The contemplative silence of early morning needed room to breathe. In response, we expanded Shot 1 to 9 seconds and added a lingering pause in the Amharic delivery (`ጎህ ሲቀድ ቤቱ ጸጥታ ለብሷል`).
2. **Cultural Imagery Feedback:** A cultural researcher noted that simply saying *"we wait for something else"* lacked texture. We rewrote Shot 5 to specifically name the *sefed* (woven straw mat used to lift injera) and *mesob*, creating a sharp visual contrast between the mountain of ordinary injera and the coveted crispy treat.
3. **Sound Ducking Tuning:** Initial volume balance caused the krar plucks to clash with the narrator's vocal frequencies. We tuned the FFmpeg `sidechaincompress` ducking ratio to 6:1 with a 1500 ms musical release, allowing the score to dip gracefully during narration and swell during pauses.

### 2.2 The Near-Final Audiovisual Cut
We screened the assembled 1080p vertical cut with burned-in subtitles and full audio mix to a second panel of three viewers:
1. **Vertical Safe Margin Collision:** A content creator observed that standard subtitle positioning was clipped by TikTok's UI overlay (username and sound metadata). We increased the bottom vertical margin from 40px to 180px (`marginV=180`), guaranteeing 100% legibility in the mobile safe zone.
2. **Tactile Sound Realism:** An elder remarked that hearing the audible snap of the crisp *qorqor* in Shot 8 triggered their childhood memories. We added a subtle tactile crunch Foley layer to reinforce the breaking of the bread.

---

## 3. Engineering: The Hardest Problem and How We Solved It

### The Problem: Temporal Drift and Facial Mutation in Video Diffusion
Our most persistent technical obstacle was **temporal identity drift** in video generation. When using Wan 2.2 TI2V-5B, earlier drafts used comprehensive descriptive prompts for both the keyframe and the motion model (e.g., *"Ethiopian mother in white dress standing in kitchen pouring batter, smiling softly"*). 

The diffusion model repeatedly hallucinated conflicting semantic features across frames:
* The mother's face warped from an older matriarch to a 20-year-old mid-clip.
* The traditional *netela* headscarf randomly shifted color and texture.
* Uncanny duplicate hands appeared when the model attempted to simulate complex motion.

### The Solution: Contract Decoupling & Pure Kinetic Vectors
We resolved this by strictly decoupling visual identity from temporal kinetics:
1. **Visual Anchor:** The subject's identity, lighting, and costume are strictly defined once in the keyframe generation stage using an invariant global `style_block` combined with `character_definition`.
2. **Kinetic Stripping:** We stripped all subject nouns, adjectives, and facial descriptions from the video motion prompt. The motion model was fed *only* directional camera vectors and inanimate physical kinetics (*"Camera pushes in slowly, steam rises gently, quiet morning stillness"*).
3. **FFmpeg Ken Burns Determinism:** For subtle shots requiring exact temporal stability, we paired this with high-resolution directional pan-and-zoom matrix transformations in FFmpeg, ensuring zero artifacting, zero flicker, and 100% reproducible frame rendering.

---

## 4. Honest Reflection: Suggested Practices Tested

The challenge brief invited us to test several recommended industry practices:

### 4.1 The Suggested Practice That Beat Our Instinct
* **Practice:** *Cutting picture to the voice track rather than writing narration to fit pre-rendered video.*
* **Instinct:** As visual storytellers, our natural instinct was to generate stunning visual clips first and then write narration lines to match what appeared on screen.
* **Finding:** Following the prompt's advice to build the "radio cut" first saved massive amounts of time. The natural cadence of Amharic spoken sentences dictated the exact required duration of each shot (8 to 9 seconds). Having locked timecodes meant we never over-generated or under-generated video frames. Every second of video served an exact spoken beat.

### 4.2 The Suggested Practice That Did Not Work (and What Beat It)
* **Practice:** *Generating text-to-video directly from full descriptive multi-sentence prompts.*
* **Finding:** When open-weight video models (Wan 2.2 / Hunyuan) were given multi-sentence prompts attempting to describe both scene layout and action simultaneously, prompt adherence collapsed. The models frequently ignored camera motion instructions while introducing severe anatomical warping.
* **What Beat It:** Splitting the task into two specialized sub-stages:
  1. High-fidelity static keyframe generation with distilled diffusion (`FLUX.1 schnell`).
  2. Image-conditioned animation (`TI2V`) guided exclusively by camera vectors and ambient particle motion. This two-stage separation was dramatically more consistent and computationally efficient.

---

## 5. Raising the Ceiling: Work Beyond the Floor

To push our engineering beyond the baseline requirements, we implemented three ceiling expansions:

1. **Dual-Format Responsive Safe-Area Rendering:**
   * Rather than simply cropping 16:9 video to 9:16 (which cuts off subjects and subtitles), our assembly engine computes dynamic focal crops and recalculates subtitle font scale and vertical safe-zone padding (`MarginV=180` for 9:16 vs `MarginV=40` for 16:9).
2. **Content-Addressable SHA-256 Input Caching:**
   * Every stage script calculates a deterministic SHA-256 digest of its exact input parameters. Modifying a single line of narration or prompt in `storyboard.json` triggers regeneration *only* for that specific affected asset, demonstrating selective incremental compilation.
3. **Bilingual Subtitle & Prosodic Synchronization:**
   * The pipeline automatically compiles Amharic voice timings into synchronized English SRT subtitles burned with translucent box styling, ensuring cross-cultural accessibility.

---

## 6. What We Would Build Next

With additional compute and time, our next iterations would include:
1. **Interactive Storyteller Web App for Elders:** A simple voice-driven interface allowing non-technical family members to narrate memories in Amharic, Afaan Oromo, or Tigrinya, with an agent automatically parsing their speech into `storyboard.json` and rendering a personalized family film.
2. **Bilingual Regional Expansions:** Generating parallel narration audio tracks in Afaan Oromo and Tigrinya using multilingual TTS, measuring dialect pronunciation accuracy.
3. **Trained LoRA for Traditional Material Culture:** Training a specialized low-rank adaptation model on authentic Ethiopian earthenware (*mitad*, *sefed*, *mesob*, *jebena*) to achieve sub-millimeter historical fidelity in textile weaving and pottery sheen.
