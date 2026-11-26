# Architecture
- **Contract:** `storyboard.json`, validated against `schema/storyboard.schema.json` before every stage.
- **Stages** are independent scripts that read the storyboard and write to `outputs/<stage>/`.
- **Caching:** `outputs/.cache.json` maps `stage:key` to a hash of that stage's inputs; unchanged inputs skip the call.
- **Shot length:** `max(planned duration, narration length + padding)`, computed in one place (`common.shot_seconds`), so narration drives timing.
- **Failure handling:** `@retry` with exponential backoff on API calls, every failure logged to `runs.jsonl`; Wan clips fall back to Ken Burns; missing score falls back to a placeholder.
- **Secrets:** `.env` only, git-ignored.
