# Architecture

## Overview

Heritage Short is a local, storyboard-driven media-generation pipeline. It turns
one structured project file into narrated, subtitled films; it is not a web
service and has no database or application server. Python coordinates the stages,
external model providers generate selected assets, and FFmpeg processes and
assembles the media.

```text
storyboard.json
      |
      v
validate -> narration -> keyframes -> shots --+
                                               +-> assemble -> final films
external Wan clips ----------------------------+
storyboard music file or placeholder ----------+
```

The pipeline is run from the repository root with `python run.py film` (or
`make film` where Make is available). `run.py` invokes each stage as a separate
Python module in dependency order and stops if a stage fails. It also supports
individual stages, `smoke`, `--draft` and `--force`.

## Source of truth and contracts

- [`storyboard.json`](storyboard.json) is the creative and production source of
  truth: project metadata, language voices, music selection, and ordered shots.
- [`schema/storyboard.schema.json`](schema/storyboard.schema.json) defines the
  storyboard structure and shot constraints. `pipeline.common.load_storyboard`
  validates it whenever a stage loads the storyboard; it also rejects duplicate
  shot IDs. `pipeline.validate` checks that every shot has narration for each
  configured language.
- A shot's ID is its stable key across narration WAVs, keyframes, optional Wan
  clips, generated video clips, and run-log entries.
- `storyboard.music.file`, when set, is a path relative to the repository root.
  The selected file is used if it exists; otherwise the music stage generates a
  clearly identified synthetic placeholder.

## Pipeline stages

| Stage | Module | Reads | Writes / behavior |
|---|---|---|---|
| Validate | `pipeline.validate` | Storyboard and schema | Checks schema, unique IDs, and narration coverage; reports planned runtime. |
| Narration | `pipeline.narration` | Per-language voice/provider settings and shot text | Produces one WAV per shot and language in `outputs/narration/<lang>/`. Supports Gemini, Edge TTS, and Meta MMS-TTS. |
| Keyframes | `pipeline.keyframes` | Shot image prompt, shared character/style blocks, seed and model settings | Requests one image per shot and writes `outputs/keyframes/<shot_id>.jpg`. |
| Shots | `pipeline.shots` | Keyframe or imported Wan clip, motion, timing and aspect settings | Writes a 24-fps clip per shot in `outputs/clips/<aspect>/`. Uses Wan when an imported clip exists; otherwise creates a Ken Burns move with FFmpeg. |
| Music | `pipeline.music` | `storyboard.music.file` | Uses the selected score if present; otherwise writes a temporary synthetic pad at `outputs/music/placeholder.wav`. |
| Assemble | `pipeline.assemble` | Shot clips, narration, score, subtitle text and output settings | Builds shared visuals and language-specific audio, burns English subtitles, mixes audio, and writes final MP4s to `outputs/final/`. |

The default render sizes are 1080x1920 (vertical) and 1920x1080 (horizontal).
Each configured narration language is rendered in both aspects. Shot duration is
the greater of its planned duration and the longest language narration plus
padding. That shared timing allows all languages to use the same picture track.
Assembly creates an English subtitle track from each shot's `subtitle_en` and
mixes narration with the score using FFmpeg filters.

## External generation boundary

The pipeline can call Gemini TTS when configured and uses Cloudflare Workers AI
for FLUX keyframes by default. The current storyboard selects Edge TTS for
Amharic and MMS for Afaan Oromo; those narration providers require optional
Python packages / model downloads.

Wan 2.2 video generation and ACE-Step music generation are heavyweight GPU
workflows performed outside the local pipeline (documented as Kaggle workflows).
Their results are brought back as files:

- Wan clips: `outputs/wan/<shot_id>.mp4`; `tools/import_wan.py` imports a batch
  and records its generation metadata.
- Music candidates: `tools/import_candidates.py` imports candidate audio under
  `outputs/music/candidates/`. After listening and documenting the choice, copy
  the selected file to the path configured in `storyboard.music.file`.

The local pipeline consumes those files; it does not launch Kaggle jobs. If a
Wan clip is missing for a shot, the shot stage falls back to the keyframe. If a
chosen music file is missing, it falls back to a synthetic placeholder.

## Caching, observability and failures

`pipeline.common` provides shared storyboard loading, hashing, retry, logging,
timing and cache helpers.

- `outputs/.cache.json` stores an input hash for cached narration, keyframe and
  shot outputs. Each stage hashes the inputs relevant to its output, so unchanged
  assets can be reused. `--force` / `FORCE=1` bypasses these cache checks.
- Provider calls and stage runs append JSON Lines records to `runs.jsonl`,
  including stage/model, parameters, latency, status and available cost or
  generation metadata. Retry attempts are logged separately.
- Network-backed generation calls use bounded retries with exponential backoff;
  persistent errors are raised and stop the runner rather than producing a
  success-shaped result.
- FFmpeg is an external runtime dependency. A failed FFmpeg command raises an
  error with diagnostic output, causing that stage and the runner to fail.

## Configuration and generated files

API credentials are loaded from `.env` by `python-dotenv`; keep that file local
and never commit secrets. Provider/model and render options are read from
environment variables where supported. The required provider variables and
setup commands are listed in `README.md`.

Generated media, work files, and cache data live under `outputs/`, which is
git-ignored. `runs.jsonl` is the run history. The `assets/` directory can hold
source assets such as a selected score. The source modules are under `pipeline/`,
with import utilities under `tools/`.
