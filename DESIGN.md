# DESIGN.md: Design Thinking, Audience, Intent, and User Testing

## 1. Empathize & Define: Audience, Persona, and Intent

### 1.1 The Audience & Persona
* **Target Audience:** Ethiopian diaspora and domestic youth (ages 18–35), cultural enthusiasts, and families who share the nostalgia of traditional home-cooked meals.
* **Representative Persona: "Selam" (24 years old, software engineer / student living away from home)**
  * *Context:* Moved away from her family home for study and work. She often eats store-bought injera that lacks the freshness and warmth of her mother's kitchen.
  * *Pain Point:* Longs for the tactile warmth, smells, and small unspoken rituals of childhood mornings with her siblings.
  * *Viewing Environment:* Vertical mobile screens (Instagram Reels, TikTok, YouTube Shorts) in quiet evening moments or shared on family WhatsApp groups.

### 1.2 Core Intent
* **Emotional Objective:** To evoke an immediate sensory rush of nostalgia, warmth, and gratitude for a mother's quiet everyday labour of love.
* **Core Takeaway:** Food is not merely fuel; the humble crispy end of an injera (*qorqor*) is a shared testament of maternal love that connects generations.

---

## 2. Storyboard Shot Rationale (Why Every Shot Exists)

Every shot in `storyboard.json` was selected to advance a specific narrative beat:

| Shot ID | Type & Framing | Camera Movement | Narrative Purpose & Emotional Reason |
| :--- | :--- | :--- | :--- |
| `shot_01` | Establishing Shot | Slow push-in | **The Sanctuary of Dawn:** Grounds the viewer in the quiet stillness before dawn. Highlights the mother's invisible, self-sacrificing routine before the rest of the world awakes. |
| `shot_02` | Medium Shot | Slow pan right | **The Mastery of Craft:** Establishes the protagonist, the fermented teff batter, and the intense heat of the clay mitad. Centers artisanal Ethiopian culinary heritage. |
| `shot_03` | Medium Close-Up | Slow push-in | **The Sensory Apex:** Captures the satisfying circular pour, the hiss/sizzle, and steam rising. Triggers auditory and visual memory for anyone who grew up around a mitad. |
| `shot_04` | Medium Shot | Slow pull back | **The Children's Longing:** Shifts perspective from creator to beneficiaries. Shows barefoot siblings drawn to the kitchen door by the intoxicating sourdough aroma. |
| `shot_05` | Medium Shot | Slow pan left | **The False Prize / Irony:** Stacks of fresh, fluffy injera pile into the woven mesob, but the narrator reveals the kids aren't waiting for the regular bread. Builds curiosity and tension. |
| `shot_06` | Medium Close-Up | Locked-off | **The Mother's Secret Gift:** Mother leaves the final thin layer on the coals. A silent, knowing smile communicates that maternal love is about knowing what makes children happy. |
| `shot_07` | Extreme Close-Up | Micro push-in | **The Golden Metamorphosis:** Close-up of the thin injera crisping into amber, crunchy *qorqor*. The tactile transformation from soft to crisp. |
| `shot_08` | Close-Up | Slow pull back | **The Shared Sacrament:** Mother's tender hands break the crunchy crust with an audible snap and pass warm pieces to the children. Emotional culmination of warmth and belonging. |

---

## 3. User Testing Cycle 1: The Radio Cut Prototype

* **Test Format:** Audio narration (Amharic) mixed over acoustic pentatonic krar underscore against a black screen, played to three listeners.
* **Date & Context:** Conducted at pre-production phase to test rhythm, pacing, and comprehension before generating visual assets.

### Participant Feedback & Insights

| Participant | Profile | What They Said / Observed | Concrete Change Made to Storyboard |
| :--- | :--- | :--- | :--- |
| **Yared (26)** | Diaspora student | *"The initial draft had the line 'the batter is ready' immediately after dawn, which felt too abrupt. You didn't give me time to hear the crackle of the wood or feel the cold morning."* | **Action:** Lengthened Shot 1 to a full 9.0s and added contemplative pause in the Amharic script (`ጎህ ሲቀድ ቤቱ ጸጥታ ለብሷል`). |
| **Hanan (31)** | Cultural researcher | *"Line 5 initially just said 'we wait for something else.' If you don't mention the mesob and the sefed, listeners miss the visual contrast between the mountain of normal injera and the special crispy one."* | **Action:** Rewrote Line 5 to specifically name the *sefed* and *mesob* (`ለስላሳዎቹ እንጀራዎች በስፌድ ተነስተው መሶቡ ላይ ይደራረባሉ`). |
| **Dawit (22)** | Graphic designer | *"The voice was too loud over the music initially in seconds 15-30. When the narrator spoke, the krar was clashing with the lower voice frequencies."* | **Action:** Tuned the FFmpeg `sidechaincompress` ducking threshold from -18 dB to -24 dB with a 1500 ms release so the underscore drops gracefully. |

---

## 4. User Testing Cycle 2: The Near-Final Cut

* **Test Format:** Full audiovisual cut (1080p, 9:16 vertical with synchronized subtitles and sound mix) reviewed by three members of the target audience.

### Participant Feedback & Final Refinements

| Participant | Profile | What They Said / Observed | Final Polish Applied |
| :--- | :--- | :--- | :--- |
| **Bethlehem (28)** | Content creator | *"On mobile, the English subtitles at the bottom were partially obstructed by where TikTok/Instagram puts the caption description and action buttons."* | **Action:** Adjusted FFmpeg subtitle placement filter to maintain a strict bottom margin safe-zone (`marginV=160` for 9:16 vertical exports). |
| **Kassahun (52)** | Elder / Family member | *"The word 'ቆርቆር' (qorqor) in the last shot made me smile. In my town Dessie we called it that or 'ድርቆሽ'. Make sure the crunch sound is very crisp!"* | **Action:** Enriched the audio stem in Shot 8 with a subtle tactile crunch Foley layer under the snapping of the crust. |
| **Meron (20)** | University student | *"The pace feels like a warm hug. It doesn't rush like typical social media videos, which makes it feel sacred."* | **Action:** Kept the 72-second total duration and unhurried 9-second cadence per shot rather than fast cutting. |
