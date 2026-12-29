"""kokoro-say: local neural TTS (Kokoro v1.0). Nothing leaves the machine.

Single line:  kokoro-say -o out.wav [-v af_heart] [-s 1.0] "Text to speak."
Script:       kokoro-say -o out.wav --script script.json
  script.json = [{"text": "...", "pause": 0.4, "speed": 1.0}, ...]  (pause/speed optional)
  Also writes out.timings.json: [{"start": s, "end": s, "text": ...}] for syncing visuals.
"""

import argparse
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

HOME = Path(__file__).parent
SR = 24000


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("text", nargs="?")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("-v", "--voice", default="af_heart")
    ap.add_argument("-s", "--speed", type=float, default=1.0)
    ap.add_argument("-l", "--lang", default="en-us")
    ap.add_argument("--script")
    ap.add_argument("--lead", type=float, default=0.0, help="leading silence seconds")
    a = ap.parse_args()
    if bool(a.text) == bool(a.script):
        ap.error("give either TEXT or --script")
    segs = json.loads(Path(a.script).read_text()) if a.script else [{"text": a.text, "pause": 0}]
    k = Kokoro(str(HOME / "kokoro-v1.0.onnx"), str(HOME / "voices-v1.0.bin"))
    parts, timings, t = [np.zeros(int(a.lead * SR), np.float32)], [], a.lead
    for s in segs:
        audio, sr = k.create(s["text"], voice=s.get("voice", a.voice), speed=s.get("speed", a.speed), lang=a.lang)
        parts.append(audio.astype(np.float32))
        timings.append({"start": round(t, 3), "end": round(t + len(audio) / sr, 3), "text": s["text"]})
        t += len(audio) / sr
        pause = s.get("pause", 0)
        parts.append(np.zeros(int(pause * SR), np.float32))
        t += pause
    sf.write(a.out, np.concatenate(parts), SR)
    if a.script:
        Path(a.out).with_suffix(".timings.json").write_text(json.dumps(timings, indent=1))
    print(f"wrote {a.out} ({t:.1f}s)")


if __name__ == "__main__":
    main()
