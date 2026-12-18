# Provisional diecast-video-prompter prep

**TikTok link:** https://vt.tiktok.com/ZS9af8MDCxUSc-ApTEf/

**Status:** Draft only. Existing candidate images show a cream Shelby Cobra-style roadster, but the source `mota.txt` points to a different short link. Confirm the match before treating these shots as product-specific.

## Skill format
- Vertical 9:16, four 15-second steps (60 seconds total).
- Playful, conversational Vietnamese voiceover with tactile ASMR foley only; no background music.
- Clean footage: no text, subtitles, watermark, captions, or UI.
- Each clip uses one simple hand action. Keep the model static/manual; don't add lights, electronic sounds, pull-back motion, or other unverified features.
- Actual dimensions are required for the Step 04 voiceover and post caption. Awaiting length × width × height in cm.

## Candidate four-step outline (only if the link matches the existing Shelby Cobra assets)

### 01 · 00:00–00:15 — playful tactile hook
Show the whole cream-colored roadster in clean macro POV. A hand picks it up and makes one gentle tilt; finish with a light fingertip tap on the body. Voiceover direction: playful reveal and collector excitement, without claims about weight/material until verified.

### 02 · 00:15–00:30 — one mechanical reveal
If the listing confirms the hood opens and the reference image supports it, show one careful hood-opening action and a brief look at the visible detail. Otherwise replace with a close-up inspection of the front and windshield; do not simulate an opening feature.

### 03 · 00:30–00:45 — visual details
Slow macro pass across the visible side number/lettering, side exhaust, wheel, roll bar, and cockpit. Keep the car shape, markings, paint, and proportions faithful to the source image.

### 04 · 00:45–01:00 — manual glide, size, CTA
Set the model on a tabletop and give it one gentle manual push only if the wheels visibly roll. Frame it beside a hand for scale without implying exact measurements. Hold the spoken dimension and TikTok Shop caption until the real D × R × C cm values are supplied.

## Draft generation guardrails

**Positive prompt base (adapt per shot after product match):**
```text
Vertical 9:16 aspect ratio, lively close-up first-person POV, clean stylish tabletop, soft studio lighting, natural human hands performing one simple deliberate action, preserve the reference model's exact body shape, cream/off-white finish, visible markings and proportions, photorealistic product showcase, tactile ASMR foley only, no background music, no BGM, static collectible model with headlights off and taillights off, no electronic lights, no toy sounds, clean footage without text or subtitles, no on-screen text, no words, no watermark.
```

**Negative prompt base:**
```text
text, words, subtitles, watermark, typography, letters, signage, captions, logo, signature, title, credits, labels, interface, UI, headlights on, glowing lights, flashing lights, working lights, electronic toy sounds, toy speaker audio, horn sound, engine rev sound, pullback motor, self-moving, battery powered, background music, BGM, music, songs, blurry hands, mutated fingers, extra fingers, distorted car body, jitter.
```

## Blockers for publish-ready `index.html` and assets
1. Confirm whether this short link is the same Shelby Cobra shown in `imports/google-drive/DO_CHOI_XIN/1/` (the existing source link is different).
2. Provide the actual dimensions: length × width × height in cm.
3. Confirm scale and listing-verified materials/features, especially whether the hood opens and whether pull-back is advertised.

The product folder now has the skill's expected root-level inputs (`mota.txt`, `1.png`–`4.png`, `index.html`) and a `videos/` output directory. `index.html` is an interactive draft, not the finished plan. After confirmation, complete the four ~50–60-word voiceover segments, put the exact dimensions in the Step 04 voiceover and TikTok caption block, and finalize the page. No video-generation API was called for this provisional draft.
