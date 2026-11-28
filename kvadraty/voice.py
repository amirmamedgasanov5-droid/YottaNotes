#!/usr/bin/env python3
"""Counting voice (local Silero 'baya', pitched up, flat). Writes voice.wav (44.1k mono) + lines.json for subtitles.
Usage: venv/bin/python voice.py OUT_DIR"""
import json, os, sys, subprocess, numpy as np, soundfile as sf
from silero import silero_tts
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W = {90: 'девяносто', 91: 'девяносто один', 92: 'девяносто два', 93: 'девяносто три', 94: 'девяносто четыре', 95: 'девяносто пять', 96: 'девяносто шесть', 97: 'девяносто семь', 98: 'девяносто восемь', 99: 'девяносто девять', 100: 'сто', 101: 'сто один'}
EV = [(44 + 9 * k, 90 + k) for k in range(11)] + [(156.2, 101)]
SR = 48000; model, _ = silero_tts(language='ru', speaker='v4_ru'); N = int(SR * 162); track = np.zeros(N); lines = []
for t, n in EV:
    a = model.apply_tts(text=W[n] + '.', speaker='baya', sample_rate=SR, put_accent=True, put_yo=True).numpy()
    tmp = os.path.join(OUT, 'n.wav'); sf.write(tmp, a, SR); tmp2 = os.path.join(OUT, 'n2.wav')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', 'rubberband=pitch=1.28:formant=shifted,lowpass=f=5200,aresample=48000', tmp2], check=True)
    a, _ = sf.read(tmp2); a = a / (np.abs(a).max() + 1e-9) * (.5 if n < 101 else .45)
    d = int(.11 * SR); echo = np.concatenate([np.zeros(d), a]) * .38; b = np.concatenate([a, np.zeros(d)]) + echo
    s = int(t * SR); track[s:s + len(b)] += b[:N - s]
    lines.append({'key': 'n%d' % n, 'who': 'X', 't': t, 'end': round(t + len(a) / SR + .2, 2), 'ru': W[n], 'az': W[n], 'scene': 'x'})
sf.write(os.path.join(OUT, 'voice48.wav'), track / (np.abs(track).max() + 1e-9) * .9, SR)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(OUT, 'voice48.wav'), '-ar', '44100', '-ac', '1', os.path.join(OUT, 'voice.wav')], check=True)
json.dump(lines, open(os.path.join(HERE, 'lines.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(lines))
