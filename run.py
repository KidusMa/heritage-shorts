"""Cross-platform runner (works on Windows, macOS, Linux; no `make` needed).
  python run.py film            # whole pipeline
  python run.py smoke           # provider smoke test
  python run.py narration       # a single stage (validate|narration|keyframes|shots|music|assemble)
  python run.py film --draft    # half-resolution render
  python run.py film --force    # ignore the cache
"""
import os, subprocess, sys

STAGES = ["validate", "narration", "keyframes", "shots", "music", "assemble"]
args = [a for a in sys.argv[1:] if not a.startswith("--")]
if "--draft" in sys.argv: os.environ["DRAFT"] = "1"
if "--force" in sys.argv: os.environ["FORCE"] = "1"
target = args[0] if args else "film"
if target == "film":
    todo = STAGES
elif target == "smoke":
    todo = ["smoke_test"]
elif target in STAGES:
    todo = [target]
else:
    sys.exit(__doc__)
for st in todo:
    print(f"\n=== {st} ===")
    if subprocess.run([sys.executable, "-m", f"pipeline.{st}"]).returncode:
        sys.exit(f"stage '{st}' failed")
print("\nDone. Films are in outputs/final/")