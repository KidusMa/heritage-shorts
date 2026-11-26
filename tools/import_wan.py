"""Import Wan clips from Kaggle: copies *.mp4 into outputs/wan/ and logs each to runs.jsonl.
Usage: python tools/import_wan.py path/to/unzipped/wan"""
import json, pathlib, shutil, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pipeline.common import OUT, log_call
src = pathlib.Path(sys.argv[1]); log = json.loads((src / "wan_log.json").read_text())
dst = OUT / "wan"; dst.mkdir(parents=True, exist_ok=True)
for sid, r in log["shots"].items():
    shutil.copy(src / f"{sid}.mp4", dst / f"{sid}.mp4")
    log_call("shots", "wan2.2-ti2v-5b(kaggle)", shot=sid, params=log["params"], seed=r["seed"],
             latency_s=r["seconds"], gpu="kaggle", note="imported from Kaggle notebook")
print(f"imported {len(log['shots'])} clips into {dst}. Re-run: python run.py shots ; python run.py assemble")
