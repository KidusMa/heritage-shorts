"""Import ACE-Step candidates downloaded from Kaggle: copy audio into outputs/music/candidates/ and
append a runs.jsonl line per candidate (model, params, seed, GPU time).
Usage: python tools/import_candidates.py path/to/candidates_folder_or_unzipped
Then pick one and copy it to the path in storyboard.json -> music.file (e.g. outputs/music/score.wav)."""
import json, pathlib, shutil, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pipeline.common import OUT, log_call

src = pathlib.Path(sys.argv[1])
log = json.loads((src / "log.json").read_text())
dst = OUT / "music" / "candidates"; dst.mkdir(parents=True, exist_ok=True)
n = len(log["candidates"])
for c in log["candidates"]:
    shutil.copy(src / c["path"], dst / c["path"])
    log_call("music", log["model"], shot=None, params=log["params"], seed=c["seed"],
             latency_s=log["generate_s"] / n, gpu="kaggle", file=c["path"],
             note=f"batch of {n}; init {log['init_s']:.0f}s, batch generate {log['generate_s']:.0f}s")
print(f"imported {n} candidates to {dst}. Listen, choose one, record why in EXPERIMENTS.md, copy it to storyboard music.file")
