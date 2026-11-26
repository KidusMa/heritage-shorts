"""Stage: moving shots, per aspect ratio.
Priority: a Wan 2.2 clip rendered on Kaggle (outputs/wan/<id>.mp4) if present, else FFmpeg Ken Burns over the keyframe.
Cached by keyframe hash + motion + duration + size, so editing one shot regenerates only that shot."""
import subprocess, time
from pipeline.common import *


def ken_burns_filter(motion, frames, w, h):
    N = frames
    z, x, y = "1.0", "iw/2-iw/zoom/2", "ih/2-ih/zoom/2"
    if motion == "push_in":
        z = f"1+0.22*on/{N}"
    elif motion == "pull_out":
        z = f"1.22-0.22*on/{N}"
    elif motion == "pan_right":
        z, x = "1.2", f"(iw-iw/zoom)*on/{N}"
    elif motion == "pan_left":
        z, x = "1.2", f"(iw-iw/zoom)*(1-on/{N})"
    W, H = w * 3 // 2 // 2 * 2, h * 3 // 2 // 2 * 2  # oversample 1.5x to limit zoompan jitter
    return (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"zoompan=z='{z}':x='{x}':y='{y}':d={N}:s={w}x{h}:fps=24,format=yuv420p")


def ffmpeg(args):
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + args, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-500:])


def main():
    sb = load_storyboard()
    for aspect in ASPECTS:
        w, h = aspect_size(aspect)
        for s in sb["shots"]:
            dur = shot_seconds(sb, s)
            frames = int(dur * 24)
            wan = OUT / "wan" / f'{s["id"]}.mp4'
            kf = OUT / "keyframes" / f'{s["id"]}.jpg'
            src = wan if wan.exists() else kf
            out = OUT / "clips" / aspect / f'{s["id"]}.mp4'
            h_in = digest(file_digest(src), s["motion"], dur, w, h, "wan" if wan.exists() else "kb")

            def run():
                t0 = time.time()
                enc = ["-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-r", "24", "-an", str(out)]
                if wan.exists():
                    clip_len = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                                     str(wan)], capture_output=True, text=True).stdout.strip() or 2)
                    f = min(2.5, dur / clip_len)  # slow the short clip down (max 2.5x), hold the last frame for the rest
                    vf = (f"setpts={f:.3f}*PTS,fps=24,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
                          f"tpad=stop_mode=clone:stop_duration=30,format=yuv420p")
                    ffmpeg(["-i", str(wan), "-vf", vf, "-t", str(dur)] + enc)
                else:
                    if not kf.exists():
                        raise FileNotFoundError(f"missing keyframe {kf}; run `make keyframes`")
                    ffmpeg(["-i", str(kf), "-vf", ken_burns_filter(s["motion"], frames, w, h), "-frames:v", str(frames)] + enc)
                log_call("shots", "wan2.2-ti2v-5b(kaggle)" if wan.exists() else "ffmpeg-kenburns", shot=s["id"],
                         params={"aspect": aspect, "motion": s["motion"], "seconds": dur, "size": f"{w}x{h}"},
                         latency_s=time.time() - t0)
            cached(f"shots-{aspect}", s["id"], h_in, out, run)


if __name__ == "__main__":
    main()