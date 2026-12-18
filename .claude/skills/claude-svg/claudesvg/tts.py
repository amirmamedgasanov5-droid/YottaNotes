"""VoiceStudio TTS with verification.

Every line is synthesized through VoiceStudio's OpenAI-compatible endpoint,
then checked with local Whisper (tools/stt.py). OmniVoice sometimes returns a
mumble or noise for a given seed; such takes are rejected and re-generated
with the next seed. Good takes are cached on disk keyed by (text, voice, seed).
"""
from __future__ import annotations

import difflib
import glob
import hashlib
import json
import os
import re
import subprocess
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from . import codeaudio

BASE_URL = os.environ.get("VOICESTUDIO_URL", "http://127.0.0.1:3900")
TIMEOUT_S = 600
MAX_TAKES = 14
MIN_MATCH = 0.7
TARGET_RMS_DB = -19.0
ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Voice:
    """OmniVoice design tags: gender, age, pitch, accent."""
    instruct: str
    seed: int = 7
    speed: float = 1.0


def estimate_seconds(text: str) -> float:
    return 0.6 + 0.068 * len(text) / max(0.5, 1.0)


def _request(text: str, voice: Voice, seed: int, take: int = 0) -> bytes:
    """take 0 lets the model pick the length; later takes also vary an explicit
    duration hint, which avoids OmniVoice's silent-output failure mode."""
    payload = {"model": "omnivoice", "input": text, "instruct": voice.instruct, "seed": seed,
               "speed": voice.speed, "response_format": "wav"}
    if take:
        payload["duration"] = round(estimate_seconds(text) / voice.speed * (1.05, 1.2, 1.35)[take % 3], 2)
    req = urllib.request.Request(f"{BASE_URL}/v1/audio/speech", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as resp:
            audio = resp.read()
    except urllib.error.URLError as exc:
        raise RuntimeError(f"VoiceStudio not reachable at {BASE_URL} - open the app first ({exc})") from exc
    if audio[:4] != b"RIFF":
        raise RuntimeError(f"VoiceStudio returned non-wav for {text!r}: {audio[:200]!r}")
    return audio


def _key(text: str, voice: Voice, seed: int, take: int = 0) -> str:
    raw = json.dumps([text, voice.instruct, voice.speed, seed] + ([take % 3] if take else []))
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


# ---------------------------------------------------------------- checks
_NUM = re.compile(r"\d")


def _words(s: str) -> list[str]:
    return re.findall(r"[a-z']+", s.lower().replace("-", " "))


def match_score(expected: str, heard: str) -> float:
    """Share of expected words (ignoring number words) that Whisper heard."""
    numbers = {"zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
               "eleven", "twelve", "twenty", "thirty", "forty", "fifty", "hundred", "first", "second"}
    want = [w for w in _words(expected) if w not in numbers]
    got = set(_words(heard))
    if not want:
        return 1.0 if heard.strip() else 0.0
    # names get spelled differently (Hana -> Hannah), so near-spellings count
    close = lambda w: w in got or bool(difflib.get_close_matches(w, got, n=1, cutoff=0.7))
    return sum(close(w) for w in want) / len(want)


def transcribe(paths: list[Path]) -> dict[str, str]:
    py = sorted(glob.glob("/opt/homebrew/Cellar/openai-whisper/*/libexec/bin/python"))
    if not py:
        raise RuntimeError("openai-whisper not found (brew install openai-whisper)")
    res = subprocess.run([py[-1], str(ROOT / "tools/stt.py"), *map(str, paths)],
                         capture_output=True, text=True, check=True)
    return json.loads(res.stdout.strip().splitlines()[-1])


# ---------------------------------------------------------------- clean-up
def tidy(path: Path) -> np.ndarray:
    """Trim silence, fade edges, normalise loudness. Returns signal at codeaudio.RATE."""
    x = codeaudio.read_wav(path)
    hop = codeaudio.RATE // 100
    env = np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, mode="same"))
    loud = np.nonzero(env > 0.01)[0]
    if len(loud):
        pad = int(0.06 * codeaudio.RATE)
        x = x[max(0, loud[0] - pad): loud[-1] + pad]
    fade = min(len(x) // 2, int(0.01 * codeaudio.RATE))
    ramp = np.linspace(0, 1, fade)
    x[:fade] *= ramp
    x[len(x) - fade:] *= ramp[::-1]
    rms = np.sqrt(np.mean(x ** 2)) + 1e-9
    x = x * (10 ** (TARGET_RMS_DB / 20) / rms)
    peak = np.max(np.abs(x))
    return x * (0.95 / peak) if peak > 0.95 else x


# ---------------------------------------------------------------- main entry
class VoiceBank:
    """Synthesize + verify a whole script. Call render(lines) -> {index: Path}."""

    def __init__(self, cache: Path):
        self.cache = Path(cache)
        self.cache.mkdir(parents=True, exist_ok=True)
        self.ok_file = self.cache / "verified.json"
        self.ok = json.loads(self.ok_file.read_text()) if self.ok_file.exists() else {}

    def _save(self) -> None:
        self.ok_file.write_text(json.dumps(self.ok, indent=1))

    def render(self, lines: list[tuple[str, Voice]]) -> list[Path]:
        """lines: [(text, voice)]. Returns one verified wav per line."""
        result: list[Path | None] = [None] * len(lines)
        tries = [0] * len(lines)
        for i, (text, voice) in enumerate(lines):
            k = self.ok.get(f"{text}|{voice.instruct}|{voice.speed}")
            if k and (self.cache / f"{k}.wav").exists():
                result[i] = self.cache / f"{k}.wav"
        while any(r is None for r in result):
            todo = [i for i, r in enumerate(result) if r is None]
            batch = {}
            for i in todo:
                text, voice = lines[i]
                if tries[i] >= MAX_TAKES:
                    raise RuntimeError(f"no clean take after {MAX_TAKES} seeds: {voice.instruct!r} {text!r}")
                take = tries[i]
                seed = voice.seed + 101 * take
                tries[i] += 1
                p = self.cache / f"{_key(text, voice, seed, take)}.wav"
                if not p.exists():
                    p.write_bytes(_request(text, voice, seed, take))
                batch[i] = p
            heard = transcribe(list(batch.values()))
            for i, p in batch.items():
                text, voice = lines[i]
                score = match_score(text, heard.get(str(p), ""))
                if score >= MIN_MATCH:
                    result[i] = p
                    self.ok[f"{text}|{voice.instruct}|{voice.speed}"] = p.stem
                else:
                    print(f"  reject take {tries[i]} ({score:.2f}) {text[:40]!r} heard {heard.get(str(p), '')[:40]!r}")
            self._save()
        return result  # type: ignore[return-value]
