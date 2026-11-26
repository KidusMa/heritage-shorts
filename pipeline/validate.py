from pipeline.common import load_storyboard, langs
sb = load_storyboard()
for l in langs(sb):
    missing = [s["id"] for s in sb["shots"] if l not in s["narration"]]
    assert not missing, f"shots missing '{l}' narration: {missing}"
    words = sum(len(s["narration"][l].split()) for s in sb["shots"])
    print(f"[{l}] {words} narration words")
print(f"storyboard OK: {len(sb['shots'])} shots, planned {sum(s['duration'] for s in sb['shots']):.0f}s + 3s end card")
