"""Calls each provider once and logs latency to runs.jsonl."""
import os, subprocess, time
import requests
from pipeline.common import *


def check(name, fn):
    t0 = time.time()
    try:
        fn()
        log_call("smoke", name, latency_s=time.time() - t0)
        print(f"OK   {name} {time.time()-t0:.1f}s")
    except Exception as e:  # noqa
        log_call("smoke", name, latency_s=time.time() - t0, status="error", error=str(e)[:200])
        print(f"FAIL {name}: {str(e)[:200]}")


def gemini_text():
    r = requests.post("https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent",
                      headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
                      json={"contents": [{"parts": [{"text": "Say ok"}]}]}, timeout=60)
    r.raise_for_status()


def cloudflare():
    r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{os.environ['CF_ACCOUNT_ID']}/ai/run/"
                      f"{os.environ.get('CF_IMAGE_MODEL', '@cf/black-forest-labs/flux-1-schnell')}",
                      headers={"Authorization": f"Bearer {os.environ['CF_API_TOKEN']}"},
                      json={"prompt": "a clay cup on a table", "steps": 4}, timeout=60)
    r.raise_for_status()


def tts():
    from pipeline.narration import tts as t
    OUT.mkdir(exist_ok=True)
    t("Hello.", "Kore", "Say warmly", os.environ.get("GEMINI_TTS_MODEL", "gemini-2.5-flash-preview-tts"), OUT / "smoke.wav")


def ffmpeg():
    subprocess.run(["ffmpeg", "-version"], check=True, capture_output=True)


if __name__ == "__main__":
    for n, f in [("ffmpeg", ffmpeg), ("gemini-text", gemini_text), ("gemini-tts", tts), ("cloudflare-flux", cloudflare)]:
        check(n, f)
