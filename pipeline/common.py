"""Shared helpers: storyboard loading + validation, run logging, hash cache, retries."""
import functools, hashlib, json, os, pathlib, time, wave

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
RUNS = ROOT / "runs.jsonl"
MANIFEST = OUT / ".cache.json"
ASPECTS = {"vertical": (1080, 1920), "horizontal": (1920, 1080)}
DRAFT = os.environ.get("DRAFT") == "1"
FORCE = os.environ.get("FORCE") == "1"
END_CARD_S = 3.0
PAD_S = 0.6  # silence after narration inside a shot

try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass


def aspect_size(name):
    w, h = ASPECTS[name]
    return (w // 2, h // 2) if DRAFT else (w, h)


def load_storyboard(path=None):
    path = pathlib.Path(path or ROOT / "storyboard.json")
    sb = json.loads(path.read_text(encoding="utf-8"))
    schema = json.loads((ROOT / "schema" / "storyboard.schema.json").read_text())
    try:
        import jsonschema
        jsonschema.validate(sb, schema)
    except ImportError:
        print("WARNING: jsonschema not installed, only checking required keys")
        missing = [k for k in schema["required"] if k not in sb]
        assert not missing, f"missing keys: {missing}"
    ids = [s["id"] for s in sb["shots"]]
    assert len(ids) == len(set(ids)), "duplicate shot ids"
    return sb


def log_call(stage, model, shot=None, params=None, seed=None, latency_s=None,
             cost_usd=0.0, list_price_usd=None, status="ok", **extra):
    rec = dict(ts=time.strftime("%Y-%m-%dT%H:%M:%S%z"), stage=stage, model=model, shot=shot,
               params=params or {}, seed=seed, latency_s=round(latency_s, 3) if latency_s is not None else None,
               cost_usd=cost_usd, list_price_usd=list_price_usd, status=status, **extra)
    with open(RUNS, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def digest(*parts):
    blob = json.dumps(parts, sort_keys=True, ensure_ascii=False, default=str).encode()
    return hashlib.sha256(blob).hexdigest()[:16]


def file_digest(path):
    p = pathlib.Path(path)
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16] if p.exists() else "missing"


def _manifest():
    return json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}


def cached(stage, key, inputs_hash, outpath, fn):
    """Run fn() only if outpath is missing or its inputs changed. Returns True if it ran."""
    m = _manifest()
    k = f"{stage}:{key}"
    if not FORCE and pathlib.Path(outpath).exists() and m.get(k) == inputs_hash:
        print(f"[{stage}] {key}: cached, skipped")
        log_call(stage, "cache", shot=key, status="skipped_cached")
        return False
    print(f"[{stage}] {key}: generating")
    pathlib.Path(outpath).parent.mkdir(parents=True, exist_ok=True)
    fn()
    m = _manifest()
    m[k] = inputs_hash
    OUT.mkdir(exist_ok=True)
    MANIFEST.write_text(json.dumps(m, indent=1))
    return True


def retry(tries=4, base=3.0):
    def deco(f):
        @functools.wraps(f)
        def wrap(*a, **kw):
            for i in range(tries):
                try:
                    return f(*a, **kw)
                except Exception as e:  # noqa
                    wait = base * (2 ** i)
                    log_call("retry", f.__name__, status="error", error=str(e)[:300], attempt=i + 1)
                    if i == tries - 1:
                        raise
                    print(f"  retry {i+1}/{tries-1} in {wait}s: {str(e)[:120]}")
                    time.sleep(wait)
        return wrap
    return deco


def wav_seconds(path):
    p = pathlib.Path(path)
    if not p.exists():
        return 0.0
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def langs(sb):
    return list(sb["narration"].keys())


def narration_path(shot, lang):
    return OUT / "narration" / lang / f"{shot['id']}.wav"


def shot_seconds(sb, shot):
    """Shot length = max(planned duration, longest narration across languages + padding).
    One timing for all languages means the same picture track serves every language version."""
    longest = max(wav_seconds(narration_path(shot, l)) for l in langs(sb))
    return round(max(shot["duration"], longest + PAD_S + 0.3), 2)
