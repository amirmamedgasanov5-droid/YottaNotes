#!/usr/bin/env python3
"""Single commentator voice (Google TTS, Russian). Usage: python3 -I voice.py lines.json out.wav DURATION CACHE_DIR"""
import sys, json, os, subprocess, wave, hashlib, numpy as np
SR = 44100
lines = json.load(open(sys.argv[1], encoding='utf-8')); out = sys.argv[2]; DUR = float(sys.argv[3]); CACHE = sys.argv[4]
N = int(SR * DUR); track = np.zeros(N); tmp = os.path.join(CACHE, 'tmp.wav')
for l in lines:
    if l['who'] == 'X': continue
    mp3 = os.path.join(CACHE, hashlib.md5(('ru' + l['ru']).encode()).hexdigest() + '.mp3')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', mp3, '-af', 'rubberband=pitch=.93:formant=preserved,aresample=44100', '-ac', '1', tmp], check=True)
    with wave.open(tmp) as w: x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float) / 32768
    x *= .85 / (np.abs(x).max() + 1e-9); s = int(l['t'] * SR); seg = x[:N - s]; track[s:s + len(seg)] += seg
    print(f"{l['t']:.1f} {len(x)/SR:.1f}/{l['end']-l['t']:.1f}")
track *= .9 / (np.abs(track).max() + 1e-9)
with wave.open(out, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((track * 32767).astype('<i2').tobytes())
