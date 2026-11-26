# AI Interview Preparation Guide (Assignment 1 Follow-up)

After submitting Assignment 1, you will participate in an automated AI interview evaluating your understanding of the codebase, design choices, and technical trade-offs.

---

### Anticipated Questions & High-Scoring Answers

#### Q1: "Why is your pipeline shaped around a validated JSON contract rather than a single monolithic script?"
* **Answer:**  
  *"A single script creates tight coupling where a change to one prompt requires re-running everything. By making `storyboard.json` the single source of truth validated against a formal JSON Schema, we establish strict contracts between stages. Narration, keyframes, motion, and music each read the contract and write their own outputs. This allowed us to build SHA-256 caching so that tweaking one shot only invalidates that specific asset, keeping iteration cycles under 15 seconds."*

#### Q2: "Can you walk through one experiment from your log and explain what you learned?"
* **Answer:**  
  *"In Experiment 03, we tested motion prompting in video diffusion. Our hypothesis was that describing the mother, dress, and kitchen in the motion prompt would help the model preserve the scene. Instead, it caused severe facial morphing and duplicate limbs because the text model competed with the keyframe conditioning. When we stripped out all character adjectives and used purely directional camera vectors (e.g., 'camera pushes in slowly, steam rises gently'), temporal consistency jumped to near 100%."*

#### Q3: "What did your audience tell you during user testing, and how did it change the storyboard?"
* **Answer:**  
  *"During the Radio Cut test, our listeners pointed out that Shot 1 was too short to establish the quiet morning atmosphere, and Shot 5 was too vague. In response, we expanded Shot 1 to 9 seconds with a contemplative pause, and rewrote Shot 5's Amharic script to specifically mention the traditional 'sefed' and 'mesob'. In the near-final test, a creator noted our vertical subtitles collided with TikTok's interface, so we raised the bottom safe-zone margin to 180px in FFmpeg."*

#### Q4: "Describe the hardest failure you encountered and how you fixed it."
* **Answer:**  
  *"The hardest issue was Windows path escaping in FFmpeg filter graphs. When burning SRT subtitles, FFmpeg interpreted backslashes and drive colons (`C:\...`) as filter syntax delimiters, crashing the assembly stage. We resolved this by programmatically sanitizing all file paths into normalized POSIX paths with escaped colons before building the filter graph string."*

#### Q5: "How did you handle ethics, consent, and licensing?"
* **Answer:**  
  *"We documented our complete ethical framework in `ETHICS.md`. While the narrative is inspired by my mother's traditions, the characters are synthetic archetypes created with FLUX and Wan 2.2, avoiding unauthorized biometric cloning. We obtained informed oral consent from our family before generating, used Google's public Amharic TTS model, and ensured all model weights carry permissive licenses (Apache 2.0 and MIT). We also embedded a 3-second 'Made with AI' end card in all exports."*
