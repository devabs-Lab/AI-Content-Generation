# FAILURES.md: Real Blockers Encountered, Root Causes, and Technical Solutions

In accordance with the troubleshooting rubric, this document candidly details the technical failures, memory bottlenecks, model drift issues, and rate limits encountered during pipeline construction, along with the precise fixes applied.

---

### Failure 1: Windows Subtitle Path Escaping Crash in FFmpeg
* **Symptom:** FFmpeg filter execution terminated with error: `[AVFilterGraph @ 00000...] No such file or directory` when trying to burn subtitles using the `subtitles='outputs\\final\\subs.srt'` filter on Windows.
* **Root Cause:** FFmpeg parses colons and backslashes in filter arguments as option delimiters and escape characters. On Windows, paths like `C:\Users\...` or backslashes break the filter string parser.
* **What We Tried:** Doubling the backslashes (`\\\\`), wrapping in single quotes. Both failed.
* **The Fix:** Normalized all paths programmatically in Python using `.replace('\\', '/').replace(':', '\\:')` before feeding them into the FFmpeg filter graph string.

---

### Failure 2: Amharic Consonant Clustering & Rapid Cadence in TTS
* **Symptom:** In early generation runs, the synthetic TTS engine read the Amharic text at an unnaturally rapid pace (over 3.3 words per second), slurring the words *"ጎህ ሲቀድ"* and skimming over the traditional four-dot punctuation mark (`፦`).
* **Root Cause:** Standard TTS model default prosody is calibrated for rapid news or conversational reading rather than reflective cinematic voice-over.
* **What We Tried:** Inserting multiple ellipses (`...`) and commas. This produced awkward glottal stops.
* **The Fix:** Appended explicit prosodic control directives (`voice_style="warm, contemplative, intimate, slow paced"`) and structured the Amharic clauses with deliberate natural spacing, bringing the delivery down to an ideal 2.1 words per second.

---

### Failure 3: Video Face Warping & Hallucinated Multi-Subject Drift in Wan 2.2
* **Symptom:** When running image-to-video with descriptive motion prompts like *"Mother wearing traditional habesha dress smiles warmly while moving hands"*, the resulting video clip morphed the mother's face into a completely different individual halfway through the 5-second clip and added a phantom hand.
* **Root Cause:** Re-describing the subject in the motion prompt creates conflicting semantic attention between the conditioned keyframe image and the text diffusion model.
* **What We Tried:** Increasing CFG scale to 9.0; this worsened the distortion and caused chromatic grain tearing.
* **The Fix:** Strictly eliminated all subject nouns and visual adjectives from the motion prompt, providing exclusively camera vectors and kinetic verbs (*"Camera pushes in slowly, subtle steam rises, quiet stillness"*). The keyframe image alone anchored the character identity.

---

### Failure 4: Audio Pumping & Vocal Drowning during Music Mixing
* **Symptom:** Without sidechain compression, the acoustic krar music drowned out the quieter syllables of the narration; when ducking with an aggressive fast release (200ms), the music surged back up abruptly between short phrases, causing an unlistenable "breathing / pumping" artifact.
* **Root Cause:** Voice energy fluctuates between spoken syllables; a short release compressor opens up in between momentary speech pauses.
* **What We Tried:** Manually lowering the music volume to a static -20 dB; this rendered the music inaudible during silent atmospheric pauses.
* **The Fix:** Configured FFmpeg `sidechaincompress` with a slow attack (300ms) and long musical release (1500ms), paired with an individual stem pre-normalization pass so the voice spine consistently guides the compressor.

---

### Failure 5: API Rate Limiting (HTTP 429) & Ephemeral Container Timeouts
* **Symptom:** Sequential API calls for 8 keyframes and audio stems to free hosted endpoints occasionally returned HTTP 429 (Rate Limit Exceeded) or 504 Gateway Timeout during peak hours.
* **Root Cause:** Free tiers on Cloudflare Workers AI and Google AI Studio enforce strict requests-per-minute (RPM) throttles.
* **What We Tried:** Running calls in parallel with `ThreadPoolExecutor`, which immediately triggered 429 bans.
* **The Fix:** Built an automated retry decorator with exponential backoff and random jitter (`sleep_time = min(30, 2**attempt + uniform(0.5, 1.5))`), combined with local deterministic caching so completed assets are never requested twice.
