# Heritage Short: a storyboard-driven AI film pipeline

One file, `storyboard.json`, is the contract between all stages. Change one shot, re-run, and only that shot regenerates.

## Run it
```bash
pip install -r requirements.txt     # needs ffmpeg on PATH
cp .env.example .env                # add GEMINI_API_KEY, CF_ACCOUNT_ID, CF_API_TOKEN
make smoke                          # calls each provider once, logs latency
make film                           # validate -> narration -> keyframes -> shots -> music -> assemble
```
Outputs: `outputs/final/film_<aspect>_<lang>.mp4` (vertical 9:16 and horizontal 16:9, one per language: `am`, `om`).
Options: `DRAFT=1` renders at half resolution; `FORCE=1` ignores the cache.

## Stages
| Stage | Script | Model / tool | Cached by |
|---|---|---|---|
| validate | `pipeline/validate.py` | JSON Schema | n/a |
| narration | `narration.py` | Gemini TTS (free tier) | text + voice + style + model |
| keyframes | `keyframes.py` | FLUX on Cloudflare Workers AI | prompt + seed + steps + model |
| shots | `shots.py` | Wan 2.2 clip from Kaggle if `outputs/wan/<id>.mp4` exists, else FFmpeg Ken Burns | source hash + motion + duration |
| music | `music.py` | ACE-Step 1.5 on Kaggle (chosen file in `storyboard.music.file`); placeholder pad if missing | n/a |
| assemble | `assemble.py` | FFmpeg: subtitles, sidechain ducking, loudnorm -14 LUFS, AI end card | deterministic |

Every model call appends a line to `runs.jsonl` (model, params, seed, latency, cost).

## Cost
Reported out-of-pocket spend: 0 USD. See [COSTS.md](COSTS.md) for usage, access basis, and accounting notes.

## Heavy stages on Kaggle
Wan 2.2 and ACE-Step run in Kaggle notebooks (free GPU). Download results into `outputs/wan/<shot_id>.mp4` and `outputs/music/score.wav`, then re-run `make film`.
