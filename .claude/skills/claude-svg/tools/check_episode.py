"""Delivery check: decode the episode's own <audio> with the browser decoder,
transcribe it with Whisper, and verify every scripted line is audible at its time.

    .venv/bin/python tools/check_episode.py episodes/ep02
"""
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from claudesvg import codeaudio  # noqa: E402
from claudesvg.compose import run_script  # noqa: E402
from claudesvg.tts import match_score, transcribe  # noqa: E402

ep = Path(sys.argv[1])
mod = __import__(f"episodes.{ep.name}.script", fromlist=["script"])
tl = run_script(mod.script, mod.VOICES, ep / ".tts")
raw = ep / "check.f32"
subprocess.run(["node", "tools/decode.js", str(ep / "episode.svg"), str(raw)], check=True)
pcm = np.fromfile(raw, dtype=np.float32)
clips = []
for i, ln in enumerate(tl.lines):
    a, b = int(ln.start * codeaudio.RATE), int((ln.end + 0.1) * codeaudio.RATE)
    p = ep / f".check_{i:02d}.wav"
    codeaudio.write_wav(p, pcm[a:b])
    clips.append(p)
heard = transcribe(clips)
bad = 0
for ln, p in zip(tl.lines, clips):
    s = match_score(ln.text, heard[str(p)])
    flag = "OK " if s >= 0.6 else "BAD"
    bad += s < 0.6
    print(f"{flag} {ln.start:6.1f}s {ln.who:8s} {s:.2f}  {ln.text[:50]!r} -> {heard[str(p)][:50]!r}")
    p.unlink()
raw.unlink()
print(f"{len(tl.lines) - bad}/{len(tl.lines)} lines intelligible in the encoded soundtrack")
sys.exit(1 if bad else 0)
