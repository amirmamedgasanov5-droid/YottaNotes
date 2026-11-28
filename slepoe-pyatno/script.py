#!/usr/bin/env python3
"""'Слепое пятно': multi-voice dialogue (local Silero) -> lines.json/lines.js + voice.wav. Usage: venv/bin/python script.py OUT_DIR"""
import json, os, sys, subprocess, numpy as np, soundfile as sf
from silero import silero_tts
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
V = {'A': ('aidar', 1.0, 1.0), 'L': ('kseniya', 1.0, 1.0), 'R': ('eugene', .98, 1.0), 'K': ('aidar', .9, 1.0)}
L = [  # key, who, text, pause after
 ('a1', 'R', 'Последнее сообщение Кирилла пришло отсюда. Потом тишина.', .5),
 ('a2', 'L', 'Он писал: не смотри ему в глаза. Кому — не уточнил.', .5),
 ('a3', 'A', 'Заходим. Найдём его, и домой.', 7.5),
 ('b1', 'L', 'Смотрите. На всех фотографиях у людей замазаны глаза.', .8),
 ('b2', 'R', 'Школа старая. Может, краска облезла.', .6),
 ('b3', 'A', 'Нет. Это не краска. Это квадраты. Как цензура.', 1.0),
 ('b4', 'L', 'Тут даты. Тысяча девятьсот восемьдесят седьмой. Девяносто четвёртый. Две тысячи девятый.', 2.4),
 ('b5', 'L', 'А это сегодняшнее число. Три человека стоят в этом коридоре.', 2.2),
 ('b6', 'R', 'Это мы.', 6.0),
 ('c1', 'A', 'Музыкальный класс заперт. На двери надпись.', .6),
 ('c2', 'L', 'Меня нельзя увидеть, но я всегда рядом. Чем больше меня, тем меньше ты видишь. Кто я?', 1.0),
 ('c3', 'R', 'Ночь? Туман?', .8),
 ('c4', 'L', 'Темнота.', 4.2),
 ('c5', 'A', 'Смотрите. Камера Кирилла. Она ещё пишет.', 5.0),
 ('d1', 'K', 'Если вы это смотрите, не ищите меня.', 1.0),
 ('d2', 'K', 'Оно ходит между кадрами. Каждый раз, когда я моргаю, оно становится ближе.', 1.0),
 ('d3', 'K', 'Я понял одно. Оно не терпит темноты. Погасите свет. Весь.', .8),
 ('d4', 'K', 'Не смотри ему в', 7.0),
 ('e1', 'R', 'Оно в конце коридора.', 1.2),
 ('e2', 'L', 'Бежим!', 5.0),
 ('e3', 'R', 'Нога! Я не могу!', 1.0),
 ('e4', 'L', 'Рома!', 6.5),
 ('f1', 'A', 'Помнишь, что сказал Кирилл?', .6),
 ('f2', 'L', 'Выключай фонарик. Тихо.', 15.0),
 ('g1', 'L', 'Артём. Ты видишь мои глаза?', 1.4),
 ('g2', 'A', 'Нет. А ты мои?', 1.6),
 ('g3', 'L', 'Квадраты были с самого начала.', 9.0)]
SR = 48000; model, _ = silero_tts(language='ru', speaker='v4_ru'); rng = np.random.default_rng(5)
def run(a, af):
    tmp = os.path.join(OUT, 't.wav'); tmp2 = os.path.join(OUT, 't2.wav'); sf.write(tmp, a, SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', af, tmp2], check=True); x, _ = sf.read(tmp2); return x
out = []; clips = []; t = 7.0
for key, who, text, pause in L:
    sp, pitch, _ = V[who]
    a = model.apply_tts(text=text, speaker=sp, sample_rate=SR, put_accent=True, put_yo=True).numpy()
    if who == 'K':   # recorded on a camera: thin, noisy, a little pitched down
        a = run(a, f'rubberband=pitch={pitch}:formant=shifted,highpass=f=300,lowpass=f=3800,acrusher=bits=9:mix=.45,aresample={SR}')
        a = a + rng.standard_normal(len(a)) * .012
    elif pitch != 1.0: a = run(a, f'rubberband=pitch={pitch}:formant=preserved,aresample={SR}')
    a = a / (np.abs(a).max() + 1e-9) * .85; d = len(a) / SR + .1
    out.append({'key': key, 'who': who, 't': round(t, 2), 'end': round(t + d, 2), 'ru': text, 'az': text, 'scene': 'x', 'id': len(out)}); clips.append((t, a, who))
    t += d + pause
total = t + 2; N = int(SR * total); track = np.zeros(N)
def reverb(x, d=.5, amp=.16):
    n = int(SR * d); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (SR * d / 4)); ir[0] = 0; m = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m); return x.tolist() and np.concatenate([x, np.zeros(n)]) + y * amp
for (t0, a, who) in clips:
    b = reverb(a, .55 if who != 'K' else .15, .13 if who != 'K' else .05); s = int(t0 * SR); track[s:s + len(b)] += b[:N - s]
sf.write(os.path.join(OUT, 'voice48.wav'), track / (np.abs(track).max() + 1e-9) * .9, SR)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(OUT, 'voice48.wav'), '-ar', '44100', '-ac', '1', os.path.join(OUT, 'voice.wav')], check=True)
json.dump(out, open(os.path.join(HERE, 'lines.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(os.path.join(HERE, 'lines.js'), 'w', encoding='utf-8').write('window.LINES = ' + json.dumps(out, ensure_ascii=False) + ';\n')
print('lines', len(out), 'ends %.1f' % t, 'total %.1f' % total); print(' '.join(f"{l['key']}:{l['t']:.0f}-{l['end']:.0f}" for l in out))
