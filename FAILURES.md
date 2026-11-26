# Failures

## F1: Retired Gemini text model (HTTP 404)
- **Date:** 26 Nov 2026
- **Symptom:** `make smoke` / `python run.py smoke`: `gemini-text` check failed with `404 Not Found` for `models/gemini-2.5-flash:generateContent`. TTS, Cloudflare FLUX and FFmpeg checks passed.
- **Cause:** The model id hard-coded in my smoke test had been retired. The brief itself warned that tools change.
- **What I tried / fixed:** Listed the models my key can use through the API's models endpoint and made the id configurable via an environment variable. `[FILL: the model id you chose]`
- **Impact:** None on the film, because the pipeline does not call a Gemini text model; the storyboard is already written. The failure was logged in `runs.jsonl`.

## F2: Gemini TTS rate limit (HTTP 429)
- **Date:** 26 Nov 2026
- **Symptom:** After 10 Amharic and 3 Oromo lines generated, `narration` hit `429 Too Many Requests`, retried at 3, 6 and 12 s, and crashed after the 4th attempt.
- **Cause:** Free-tier requests-per-minute limit on the TTS model; my first version fired calls back-to-back with a short backoff.
- **Fix:** Added a 25 s gap between Gemini calls, honouring the `Retry-After` header (or 60 s), and up to 6 retries with longer backoff. The cache meant the 13 finished lines were not regenerated. `[FILL: whether it succeeded afterwards, or whether it was the daily quota and when it reset]`
- **Lesson:** Retries and caching belong in the first version. Pacing must be designed from the provider's stated limit, not discovered at run time.

## F3: Amharic narration robotic and mispronounced (language support)
- **Date:** 26 Nov 2026
- **Symptom:** The Amharic audio from Gemini TTS sounded robotic and the pronunciation was wrong. This is the "language" blocker the brief asks about.
- **What I tried:** Moved from prompt tuning to testing dedicated alternatives: `am-ET-MekdesNeural` through `edge-tts` for Amharic, and Meta MMS-TTS for Oromo, with the provider selectable per language in `storyboard.json`. The Gemini files were kept for comparison (see E1, E2).
- **Resolution:** `[FILL: what worked, and what a native speaker said]`
- **Residual risk:** `[FILL: remaining mispronounced words, and any workaround such as respelling]`

## F4: `make` not available on Windows
- **Date:** 26 Nov 2026
- **Symptom:** `make smoke` failed in PowerShell: "The term 'make' is not recognized".
- **Fix:** Added `run.py`, a cross-platform runner (`python run.py film`), and made it the documented one-command entry point. Also pointed FFmpeg's text rendering at a Windows font file and used forward-slash paths in concat lists, since Windows FFmpeg builds often lack fontconfig. These two Windows fixes were made proactively and `[FILL: confirm they worked when you ran assemble, or record the error if not]`.

