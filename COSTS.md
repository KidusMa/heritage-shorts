# Project Costs

## Summary

**Out-of-pocket spend reported by the project owner: $0 USD.**

All AI and media-generation work for this project was completed without
personally paying for an API call, subscription, GPU rental, or other
generation service. The project used no-cost access (such as free tiers and
Kaggle's available GPU sessions), public services, and locally run tools.
The run log also records `$0.00` for its `cost_usd` field on logged calls.

This is the project's reported cash spend, not a claim that the services have
no commercial value or will remain free. Provider account billing records were
not available to independently verify invoices, credits, quotas, or free-tier
eligibility. Electricity, internet access, hardware, and the creator's time are
not included in the $0 figure.

## Usage and cost breakdown

| Work | Tool / model used | Recorded project usage | How it was accessed | Out-of-pocket spend |
|---|---|---:|---|---:|
| Amharic narration in current outputs | Microsoft `am-ET-MekdesNeural` via `edge-tts` | 20 successful shot-audio generations | Public read-aloud service; no paid API usage reported | $0 |
| Afaan Oromo narration in current outputs | Meta `facebook/mms-tts-orm` | 20 successful shot-audio generations | Open model run locally; no paid compute reported | $0 |
| Amharic narration experiment | Gemini TTS | 14 successful logged calls; 13 rate-limited responses | Gemini free-tier access; no paid usage reported | $0 |
| Keyframe images | FLUX.1 schnell on Cloudflare Workers AI | 20 successful logged generations; 4 logged HTTP 400 responses; 80 cached skips | No-cost/free-tier access; no paid usage reported | $0 |
| Music exploration | ACE-Step 1.5 (`acestep-v15-turbo`) on Kaggle | 3 candidate generations in one GPU batch | Kaggle GPU session; no paid GPU rental reported | $0 |
| Music used for the current final renders | FFmpeg synthetic placeholder | Generated locally when the configured score file was unavailable | Local processing | $0 |
| Shot motion and video assembly | FFmpeg Ken Burns, encoding, subtitles, and audio mix | 60 shot clips rendered; 24 assembly runs recorded | Local processing; no Wan clips used in the current shot renders | $0 |

Counts are taken from the repository's `runs.jsonl` at report time. They include
experiments as well as work leading to the current outputs; they are not a
provider invoice or a count of billable units. Cached skips are not new
generations.

## Cost accounting notes

- The run log records a total of `$0.00` in its `cost_usd` fields. The log does
  not capture every provider's billing state, free credits, or account-level
  charges, so it is supporting project evidence rather than independent billing
  verification.
- No list-price equivalent is stated. The project did not record enough
  billable usage detail to calculate a reliable retail-price comparison, and
  zero cash spend is not the same as zero economic value.
- The current storyboard points to `outputs/music/score.wav`, but that selected
  file is absent. The final renders use the locally generated placeholder.
  ACE-Step candidates were generated, but the available records do not establish
  that any candidate was selected for the final films.
- Wan 2.2 was not used for the current shot renders. FFmpeg Ken Burns motion
  was used instead, avoiding a separate video-generation GPU workload.
- A future rerun may incur charges if a provider's free tier, quota, or access
  terms change. Check each provider's current terms and account usage before
  generating again.

## Reproducibility

Usage evidence is logged in [`runs.jsonl`](runs.jsonl). The current provider
choices and music path are in [`storyboard.json`](storyboard.json); pipeline
stages and fallbacks are described in [`ARCHITECTURE.md`](ARCHITECTURE.md).
