# Experiments

Format: hypothesis, change, result, decision. All runs are logged in `runs.jsonl`.

## E1: Gemini TTS for Amharic narration
- **Hypothesis:** Gemini TTS (free tier, advertised as supporting 130+ languages including Amharic) will give natural Amharic narration with a plain style instruction ("Say calmly, warmly and unhurriedly").
- **Change:** Generated all 10 Amharic shot lines with model `gemini-2.5-flash-preview-tts`, voice `Kore`, one WAV per shot. Nothing else varied.
- **Result:** Rejected. Listening to the output, the voice sounded robotic and several words were mispronounced. Per-call latency was about 2 s (smoke test: 2.1 s). Files kept in `outputs/narration/am_gemini/` as evidence. `[FILL: which words or shots were worst]`
- **Decision:** Stop tuning prompts on this model. Test dedicated alternatives (E2, E3).

## E2: Microsoft neural voice vs Gemini TTS for Amharic
- **Hypothesis:** A voice built specifically for Amharic (`am-ET-MekdesNeural` via the `edge-tts` package) will sound more natural and pronounce better than Gemini TTS, at zero cost.
- **Change:** Switched the Amharic `provider` in `storyboard.json` from `gemini` to `edge`, rate `-8%`. Same text, same shots.
- **Result:** `[FILL: naturalness and pronunciation vs E1, same shot compared side by side; latency from runs.jsonl; what the 3 listeners said]`
- **Decision:** `[FILL]`

## E3: Meta MMS-TTS for Afaan Oromo
- **Hypothesis:** MMS-TTS (`facebook/mms-tts-orm`), trained specifically on Oromo, will pronounce Oromo better than a general-purpose model like Gemini TTS, even if it sounds less polished.
- **Change:** Set the Oromo provider to `mms`. Earlier, 3 Oromo lines (s01-s03) had been generated with Gemini before the rate limit stopped the run (see F2).
- **Result:** `[FILL: compare Gemini Oromo s01-s03 with MMS for the same lines; pronunciation, understandability, CPU seconds per line from runs.jsonl; a native speaker's verdict]`
- **Decision:** `[FILL: full Oromo film, or Amharic film with Oromo documented as ceiling work]`

## E4: Per-shot caching regenerates only what changed
- **Hypothesis:** Hashing each stage's inputs means changing one shot regenerates only that shot.
- **Change:** In an offline test (synthetic placeholder images and narration, my build sandbox), I changed one shot's `motion` in `storyboard.json` and re-ran the shots stage.
- **Result:** Only shot s01 re-rendered in both aspect ratios; the other shots printed "cached, skipped". Caveat: this was with placeholder assets, not model outputs. `[FILL: repeat on your machine with real keyframes and note the runs.jsonl lines, including the changed-narration case]`
- **Decision:** Keep the design; use this as the live demo in the walkthrough video.

## E5: One shared timing for both languages
- **Hypothesis:** Setting each shot's length to the longest narration across languages lets one picture track serve both language versions, so only audio differs between films.
- **Change:** `shot_seconds()` takes the max narration length over all languages (+0.9 s padding).
- **Result:** Offline test produced identical 73.0 s runtimes for all four outputs (2 languages x 2 aspect ratios). `[FILL: real runtimes with real narration; note if Oromo is much longer than Amharic and leaves silent gaps]`
- **Decision:** `[FILL]`

## Still to run (add real entries; aim for about 10)
- E6: three ACE-Step score candidates, and why one was chosen
- E7: Ken Burns vs Wan 2.2 on one hero shot (latency and quality)
- E8: effect of the fixed style block on keyframe consistency (with vs without, same seed)
- E9: ducking parameters (threshold, ratio, release) and the by-ear result
- E10: first-test (radio cut) feedback and the storyboard change it caused