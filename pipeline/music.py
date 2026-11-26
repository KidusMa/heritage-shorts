"""Stage: music. The chosen ACE-Step track lives at storyboard.music.file (generated on Kaggle, see notebooks/).
If absent, a quiet synthetic pad is made so the pipeline still runs end to end (clearly logged as a placeholder)."""
import subprocess, time
from pipeline.common import *


def main():
    sb = load_storyboard()
    f = sb["music"].get("file")
    if f and (ROOT / f).exists():
        print(f"[music] using chosen score {f}")
        return
    out = OUT / "music" / "placeholder.wav"
    if out.exists() and not FORCE:
        print("[music] placeholder exists; NOTE: no ACE-Step score chosen yet")
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    expr = "0.25*sin(2*PI*146.83*t)+0.2*sin(2*PI*220*t)+0.15*sin(2*PI*174.61*t)"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"aevalsrc={expr}:d=60:s=48000",
                    "-af", "tremolo=f=0.15:d=0.4", str(out)], check=True)
    log_call("music", "placeholder-synth", params={"note": "temp track, replace with ACE-Step"}, latency_s=time.time() - t0)


if __name__ == "__main__":
    main()
