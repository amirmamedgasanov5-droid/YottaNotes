#!/usr/bin/env python3
"""'Четвёртый': three friends, four breaths. Silero multi-voice dub -> lines.json/lines.js + voice.wav. Usage: venv/bin/python script.py OUT_DIR"""
import json, os, sys, subprocess, numpy as np, soundfile as sf
from silero import silero_tts
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
V = {'A': 'aidar', 'L': 'kseniya', 'R': 'eugene'}
L = [  # key, who, text, pause, whisper
 ('r1', 'R', 'Свет вырубили. Артём, свечи принёс?', .5, 0),
 ('a1', 'A', 'Принёс. Лена, зажигалка у тебя.', 1.0, 0),
 ('l1', 'L', 'Подождите. Нас сколько?', .7, 0),
 ('r2', 'R', 'Трое. Ты чего?', 1.4, 0),
 ('l2', 'L', 'Я слышу четыре дыхания.', 2.2, 0),
 ('a2', 'A', 'Хватит. Это не смешно.', 1.0, 0),
 ('l3', 'L', 'Смотрите. Селфи с вечера. Нас на нём четверо.', 1.6, 0),
 ('a3', 'A', 'Я никого не звал.', .5, 0),
 ('r3', 'R', 'Я тоже.', .5, 0),
 ('l4', 'L', 'Я тоже.', 4.5, 0),
 ('l5', 'L', 'Он ближе, чем был.', 1.0, 1),
 ('r4', 'R', 'Где? Я не вижу!', .8, 0),
 ('a4', 'A', 'Рома, сядь рядом со мной. Сейчас же.', 1.4, 0),
 ('r5', 'R', 'Меня кто-то держит за плечо.', 5.5, 0),
 ('a5', 'A', 'Лена. Нас сколько?', 1.8, 0),
 ('l6', 'L', 'Трое. Так должно быть.', 5.0, 1)]
SR = 48000; model, _ = silero_tts(language='ru', speaker='v4_ru'); rng = np.random.default_rng(9)
def run(a, af):
    tmp = os.path.join(OUT, 't.wav'); tmp2 = os.path.join(OUT, 't2.wav'); sf.write(tmp, a, SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', af, tmp2], check=True); x, _ = sf.read(tmp2); return x
def breath(d, amp, lo=250, hi=3500):
    n = int(SR * d); x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, n) * np.hanning(n) ** 1.6 * amp
out = []; clips = []; t = 4.0
for key, who, text, pause, wh in L:
    a = model.apply_tts(text=text, speaker=V[who], sample_rate=SR, put_accent=True, put_yo=True).numpy()
    if wh: a = run(a, f'rubberband=pitch=.97:formant=preserved,lowpass=f=2600,aresample={SR}') * .6 + breath(len(a) / SR, .05) [:len(a)] if False else run(a, f'lowpass=f=2600,aresample={SR}') * .6
    a = a / (np.abs(a).max() + 1e-9) * (.85 if not wh else .5); d = len(a) / SR + .1
    out.append({'key': key, 'who': who, 't': round(t, 2), 'end': round(t + d, 2), 'ru': text, 'az': text, 'scene': 'x', 'id': len(out)}); clips.append((t, a, wh))
    t += d + pause
total = t + 2; N = int(SR * total); track = np.zeros(N)
def reverb(x, d=.4, amp=.12):
    n = int(SR * d); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (SR * d / 4)); ir[0] = 0; m = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m); return np.concatenate([x, np.zeros(n)]) + y * amp
for (t0, a, wh) in clips:
    b = reverb(a); s = int(t0 * SR); track[s:s + len(b)] += b[:N - s]
    inh = breath(.28, .05); aa = max(0, s - int(.35 * SR)); track[aa:aa + len(inh)] += inh[:len(track) - aa]
sf.write(os.path.join(OUT, 'voice48.wav'), track / (np.abs(track).max() + 1e-9) * .9, SR)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(OUT, 'voice48.wav'), '-ar', '44100', '-ac', '1', os.path.join(OUT, 'voice.wav')], check=True)
json.dump(out, open(os.path.join(HERE, 'lines.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(os.path.join(HERE, 'lines.js'), 'w', encoding='utf-8').write('window.LINES = ' + json.dumps(out, ensure_ascii=False) + ';\n')
print('ends %.1f total %.1f' % (t, total), ' '.join(f"{l['key']}:{l['t']:.0f}" for l in out))
