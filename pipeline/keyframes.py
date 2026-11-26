"""Stage: keyframes. FLUX on Cloudflare Workers AI. Prompt = shot + character + style (fixed blocks fight drift)."""
import base64, os, time
import requests
from pipeline.common import *


def full_prompt(sb, s):
    return f'{s["image_prompt"]}. {sb["character_block"]}. {sb["style_block"]}. Subject centred in frame.'


@retry(tries=4, base=5)
def gen(prompt, seed, steps, model, out):
    acct, tok = os.environ["CF_ACCOUNT_ID"], os.environ["CF_API_TOKEN"]
    url = f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/{model}"
    hdr = {"Authorization": f"Bearer {tok}"}
    body = {"prompt": prompt, "steps": steps, "seed": seed}
    seed_used = True
    t0 = time.time()
    r = requests.post(url, headers=hdr, json=body, timeout=120)
    if r.status_code == 400 and "seed" in r.text.lower():
        # Some Workers AI models do not accept a seed: retry without it and record that the seed was not honoured.
        body.pop("seed")
        seed_used = False
        r = requests.post(url, headers=hdr, json=body, timeout=120)
    lat = time.time() - t0
    if r.status_code != 200:
        log_call("keyframes", model, status=f"http_{r.status_code}", latency_s=lat, error=r.text[:300])
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
    out.write_bytes(base64.b64decode(r.json()["result"]["image"]))
    return lat, seed_used


def main():
    sb = load_storyboard()
    model = os.environ.get("CF_IMAGE_MODEL", "@cf/black-forest-labs/flux-1-schnell")
    steps = int(os.environ.get("CF_STEPS", "6"))
    for s in sb["shots"]:
        out = OUT / "keyframes" / f'{s["id"]}.jpg'
        p = full_prompt(sb, s)
        h = digest(p, s["seed"], steps, model)

        def run():
            lat, seed_used = gen(p, s["seed"], steps, model, out)
            log_call("keyframes", model, shot=s["id"], params={"prompt": p, "steps": steps, "seed_honoured": seed_used},
                     seed=s["seed"], latency_s=lat)
        cached("keyframes", s["id"], h, out, run)


if __name__ == "__main__":
    main()