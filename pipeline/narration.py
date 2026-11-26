"""Stage: narration. One WAV per shot via Gemini TTS (free tier). Cached by text+voice+style+model."""
import base64, os, pathlib, time, wave
import requests
from pipeline.common import *


@retry(tries=6, base=10)
def tts(text, voice, style, model, out):
    key = os.environ["GEMINI_API_KEY"]
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = {"contents": [{"parts": [{"text": f"{style}: {text}"}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    t0 = time.time()
    r = requests.post(url, headers={"x-goog-api-key": key}, json=body, timeout=120)
    lat = time.time() - t0
    if r.status_code != 200:
        log_call("narration", model, status=f"http_{r.status_code}", latency_s=lat, error=r.text[:200])
        if r.status_code == 429:  # free-tier rate limit: honour Retry-After, else wait a minute
            wait = int(r.headers.get("Retry-After", 60))
            print(f"  rate limited (429); waiting {wait}s")
            time.sleep(wait)
        r.raise_for_status()
    pcm = base64.b64decode(r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
    with wave.open(str(out), "wb") as w:  # Gemini returns 24 kHz mono s16le PCM
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
    return lat, len(text)


GAP = float(os.environ.get("TTS_GAP_S", "25"))


@retry(tries=4, base=5)
def tts_edge(text, voice, rate, out):
    """Microsoft neural voices via the edge-tts package (no key). Output mp3 -> 24 kHz mono wav."""
    import asyncio, subprocess, edge_tts
    mp3 = pathlib.Path(str(out) + ".mp3")
    t0 = time.time()
    asyncio.run(edge_tts.Communicate(text, voice, rate=rate or "+0%").save(str(mp3)))
    lat = time.time() - t0
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-ar", "24000", "-ac", "1", str(out)], check=True)
    mp3.unlink()
    return lat, len(text)


_mms = {}


def tts_mms(text, model_id, out):
    """Meta MMS-TTS (open weights, CC-BY-NC 4.0) on CPU. e.g. facebook/mms-tts-orm for Afaan Oromo."""
    import numpy as np, torch
    from transformers import VitsModel, AutoTokenizer
    if model_id not in _mms:
        _mms[model_id] = (VitsModel.from_pretrained(model_id), AutoTokenizer.from_pretrained(model_id))
    model, tok = _mms[model_id]
    t0 = time.time()
    with torch.no_grad():
        wav = model(**tok(text, return_tensors="pt")).waveform[0].numpy()
    lat = time.time() - t0
    pcm = (np.clip(wav, -1, 1) * 32767).astype("<i2")
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(model.config.sampling_rate); w.writeframes(pcm.tobytes())
    return lat, len(text)


def main():
    sb = load_storyboard()
    gem_model = os.environ.get("GEMINI_TTS_MODEL", "gemini-2.5-flash-preview-tts")
    for lang, nar in sb["narration"].items():
        provider = nar.get("provider", "gemini")
        for s in sb["shots"]:
            text = s["narration"][lang]
            out = narration_path(s, lang)
            model_name = {"gemini": gem_model, "edge": "edge-tts", "mms": nar.get("voice")}[provider]
            h = digest(text, provider, nar["voice"], nar.get("style"), nar.get("rate"), model_name)

            def run():
                if provider == "edge":
                    lat, n = tts_edge(text, nar["voice"], nar.get("rate"), out)
                elif provider == "mms":
                    lat, n = tts_mms(text, nar["voice"], out)
                else:
                    lat, n = tts(text, nar["voice"], nar["style"], gem_model, out)
                log_call("narration", model_name, shot=s["id"], params={"lang": lang, "provider": provider,
                         "voice": nar["voice"], "style": nar.get("style"), "chars": n},
                         latency_s=lat, audio_s=round(wav_seconds(out), 2))
            if cached(f"narration-{lang}", s["id"], h, out, run) and provider == "gemini":
                time.sleep(GAP)  # pace Gemini calls under the free-tier requests-per-minute limit


if __name__ == "__main__":
    main()