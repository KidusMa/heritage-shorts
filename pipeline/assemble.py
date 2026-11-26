"""Stage: assembly (FFmpeg only, deterministic). Per aspect ratio: concat clips, burn English subtitles,
build narration track, duck score under voice (sidechain), loudnorm to -14 LUFS, add AI end card."""
import subprocess, textwrap, time
from pipeline.common import *

WORK = OUT / ".work"
import sys
if sys.platform.startswith("win"):  # Windows FFmpeg builds often lack fontconfig: point at a real font file
    FF = "fontfile='C\\:/Windows/Fonts/arial.ttf':"
    SUBFONT = "Arial"
else:
    FF, SUBFONT = "", "DejaVu Sans"


def ff(args):
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + [str(a) for a in args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-800:])


def ts(t):
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")


def build_srt(sb, width_chars):
    t, lines = 0.0, []
    for i, s in enumerate(sb["shots"], 1):
        d = shot_seconds(sb, s)
        text = "\n".join(textwrap.wrap(s["subtitle_en"], width_chars)[:2])
        lines.append(f"{i}\n{ts(t + 0.3)} --> {ts(t + d - 0.2)}\n{text}\n")
        t += d
    (WORK / "subs.srt").write_text("\n".join(lines), encoding="utf-8")
    return t


def narration_track(sb, lang):
    parts = []
    for s in sb["shots"]:
        d = shot_seconds(sb, s)
        out = WORK / f'nar_{lang}_{s["id"]}.wav'
        src = narration_path(s, lang)
        if src.exists():
            ff(["-i", src, "-af", f"aresample=48000,adelay=300:all=1,apad=whole_dur={d}", "-ac", "2", "-t", d, out])
        else:
            ff(["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", d, out])
        parts.append(out)
    (WORK / f"nar_{lang}.txt").write_text("".join(f"file '{p.name}'\n" for p in parts))
    ff(["-f", "concat", "-safe", "0", "-i", WORK / f"nar_{lang}.txt", "-c", "copy", WORK / f"nar_all_{lang}.wav"])


def render(sb, aspect, lang):
    w, h = aspect_size(aspect)
    vertical = h > w
    shots = sb["shots"]
    t0 = time.time()
    total_main = build_srt(sb, 30 if vertical else 48)
    total = total_main + END_CARD_S

    # video: concat clips + end card
    clips = [OUT / "clips" / aspect / f'{s["id"]}.mp4' for s in shots]
    (WORK / "v.txt").write_text("".join(f"file '{c.as_posix()}'\n" for c in clips))
    ff(["-f", "concat", "-safe", "0", "-i", WORK / "v.txt", "-c", "copy", WORK / f"main_{aspect}.mp4"])
    fs = h // 14
    ff(["-f", "lavfi", "-i", f"color=c=black:s={w}x{h}:d={END_CARD_S}:r=24",
        "-vf", (f"drawtext={FF}text='Made with AI':fontcolor=white:fontsize={fs}:x=(w-text_w)/2:y=(h-text_h)/2-{fs//2},"
                f"drawtext={FF}text='Story, images, voice and music generated with AI':fontcolor=0xBBBBBB:fontsize={fs//3}:"
                f"x=(w-text_w)/2:y=(h/2)+{fs//2},format=yuv420p"),
        "-c:v", "libx264", "-crf", "18", "-r", "24", WORK / f"end_{aspect}.mp4"])
    (WORK / "v2.txt").write_text(f"file 'main_{aspect}.mp4'\nfile 'end_{aspect}.mp4'\n")
    ff(["-f", "concat", "-safe", "0", "-i", WORK / "v2.txt", "-c", "copy", WORK / f"video_{aspect}.mp4"])

    # audio: voice (-16 LUFS) , score (looped, quiet), sidechain duck, final loudnorm
    narration_track(sb, lang)
    f = sb["music"].get("file")
    music = ROOT / f if f and (ROOT / f).exists() else OUT / "music" / "placeholder.wav"
    fade_out_at = max(total - 3.0, 0)
    fc = (f"[0:a]aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=11,apad=whole_dur={total},asplit=2[v1][v2];"
          f"[1:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-26:TP=-3:LRA=7,"
          f"afade=t=in:d=2,afade=t=out:st={fade_out_at}:d=3[m];"
          f"[m][v2]sidechaincompress=threshold=0.02:ratio=6:attack=300:release=1500[duck];"
          f"[v1][duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1:LRA=11[a]")
    ff(["-i", WORK / f"nar_all_{lang}.wav", "-stream_loop", "-1", "-i", music, "-filter_complex", fc,
        "-map", "[a]", "-t", total, "-ar", "48000", WORK / f"mix_{aspect}_{lang}.wav"])

    return total, time.time() - t0


def mux(aspect, lang, total, vertical):
    margin = 60 if vertical else 18
    style = f"FontName={SUBFONT},FontSize={14 if vertical else 16},Outline=2,Shadow=0,MarginV={margin},Alignment=2"
    out = OUT / "final" / f"film_{aspect}_{lang}.mp4"
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"video_{aspect}.mp4", "-i", f"mix_{aspect}_{lang}.wav",
                        "-vf", f"subtitles=subs.srt:force_style='{style}'", "-map", "0:v", "-map", "1:a",
                        "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "24",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(total), str(out)],
                       cwd=WORK, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-800:])
    return out


def main():
    sb = load_storyboard()
    WORK.mkdir(parents=True, exist_ok=True)
    (OUT / "final").mkdir(parents=True, exist_ok=True)
    for lang in langs(sb):
        for aspect in ASPECTS:
            w, h = aspect_size(aspect)
            t0 = time.time()
            total, _ = render(sb, aspect, lang)
            out = mux(aspect, lang, total, h > w)
            log_call("assemble", "ffmpeg", params={"aspect": aspect, "lang": lang, "seconds": round(total, 1),
                     "size": f"{w}x{h}"}, latency_s=time.time() - t0)
            print(f"[assemble] {out} ({total:.1f}s)")
            if not 60 <= total <= 90:
                print(f"  WARNING: runtime {total:.1f}s is outside the 60-90s requirement")


if __name__ == "__main__":
    main()