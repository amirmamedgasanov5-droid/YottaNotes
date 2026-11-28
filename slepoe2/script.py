#!/usr/bin/env python3
"""'Слепое пятно' (5 min cut): clear rules, a plan, a sacrifice. Local Silero multi-voice. Usage: venv/bin/python script.py OUT_DIR"""
import json, os, sys, subprocess, numpy as np, soundfile as sf
from silero import silero_tts
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
V = {'A': ('aidar', 1.0), 'L': ('kseniya', 1.0), 'R': ('eugene', .98), 'K': ('aidar', .9)}
L = [  # key, who, text, pause after
 ('a1', 'R', 'Три дня. Три дня Кирилл не выходит на связь.', .6),
 ('a2', 'L', 'Он оставил голосовое. Последнее. Слушайте.', 1.2),
 ('k1', 'K', 'Если вы это слышите, значит, я не успел. В школе тринадцать живёт Наблюдатель.', .8),
 ('k2', 'K', 'Правило первое. Он двигается только тогда, когда на него никто не смотрит.', .8),
 ('k3', 'K', 'Пока смотришь на него, он стоит. Моргнул, отвернулся, погас свет, и он уже ближе.', .8),
 ('k4', 'K', 'Правило второе. Если он дойдёт до тебя, ты становишься фотографией на стене.', .8),
 ('k5', 'K', 'Выход один. Заманить его в музыкальный класс и запереть. Ключ лежит на пианино.', .8),
 ('k6', 'K', 'Но кто-то должен смотреть на него, пока другие поворачивают ключ. И не моргать.', 1.5),
 ('a2b', 'A', 'Это бред. Но я иду.', .8),
 ('r1', 'R', 'Ты серьёзно? Ладно. Один не пойдёшь.', 7.0),
 ('l1', 'L', 'Дверь открыта. Он был здесь недавно.', 1.0),
 ('a3', 'A', 'Музыкальный класс в конце. Идём вдоль стены.', 3.5),
 ('p1', 'L', 'Смотрите. На всех фотографиях у людей замазаны глаза.', .9),
 ('p2', 'R', 'Школа старая. Может, краска облезла.', .6),
 ('p3', 'A', 'Нет. Это квадраты. Как цензура.', 1.2),
 ('p4', 'L', 'Тут даты. Тысяча девятьсот восемьдесят седьмой. Девяносто четвёртый. Две тысячи девятый.', 1.6),
 ('p5', 'L', 'А это сегодняшнее число. Три человека стоят в этом коридоре.', 2.0),
 ('p6', 'R', 'Это мы.', 7.0),
 ('r2', 'R', 'Ключ. Вот он. Лежит на пианино.', 3.0),
 ('l2', 'L', 'Смотри, камера Кирилла. Она ещё записывает.', 3.0),
 ('l3', 'L', 'Артём. Посмотри в коридор.', 1.2),
 ('a4', 'A', 'Он стоит. Там, в конце. Не моргайте.', 3.0),
 ('r3', 'R', 'Я моргнул. Он ближе. Он правда ближе!', 2.0),
 ('l4', 'L', 'Теперь поняли? Не отводить взгляд!', 8.0),
 ('a5', 'A', 'Нужно заманить его в класс. Я смотрю, вы идёте назад.', 2.0),
 ('r4', 'R', 'Свет мигает! Только не теряйте его!', 11.0),
 ('l5', 'L', 'Бежим! Пока он стоит!', 12.0),
 ('a6', 'A', 'Он ближе! Смотрите на него!', 12.0),
 ('l6', 'L', 'Бежим! Ещё немного!', 12.0),
 ('r5', 'R', 'Он в классе! Закрывайте!', 1.4),
 ('a7', 'A', 'Рома, смотри на него. Мы повернём ключ.', 1.2),
 ('r6', 'R', 'Идите. Я не моргну. Обещаю.', 1.2),
 ('l7', 'L', 'Рома, нет!', 3.0),
 ('r7', 'R', 'Идите. Я смотрю.', 12.0),
 ('l8', 'L', 'Мы выбрались. А Рома?', 3.5),
 ('a8', 'A', 'Он держит его. Пока не моргнёт.', 8.0),
 ('l9', 'L', 'Он не моргает. Пока.', 30.0)]
SR = 48000; model, _ = silero_tts(language='ru', speaker='v4_ru'); rng = np.random.default_rng(5)
def run(a, af):
    tmp = os.path.join(OUT, 't.wav'); tmp2 = os.path.join(OUT, 't2.wav'); sf.write(tmp, a, SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', af, tmp2], check=True); x, _ = sf.read(tmp2); return x
def breath(d, amp, lo=250, hi=3500):
    n = int(SR * d); x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, n) * np.hanning(n) ** 1.6 * amp
out = []; clips = []; t = 13.0
for key, who, text, pause in L:
    sp, pitch = V[who]
    a = model.apply_tts(text=text, speaker=sp, sample_rate=SR, put_accent=True, put_yo=True).numpy()
    if who == 'K':   # a voice message: thin, noisy, tired
        a = run(a, f'rubberband=pitch={pitch}:formant=shifted,highpass=f=300,lowpass=f=3600,acrusher=bits=9:mix=.4,aresample={SR}'); a = a + rng.standard_normal(len(a)) * .01
    a = a / (np.abs(a).max() + 1e-9) * .85; d = len(a) / SR + .1
    out.append({'key': key, 'who': who, 't': round(t, 2), 'end': round(t + d, 2), 'ru': text, 'az': text, 'scene': 'x', 'id': len(out)}); clips.append((t, a, who))
    t += d + pause
total = t + 4; N = int(SR * total); track = np.zeros(N)
def reverb(x, d=.5, amp=.14):
    n = int(SR * d); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (SR * d / 4)); ir[0] = 0; m = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m); return np.concatenate([x, np.zeros(n)]) + y * amp
for (t0, a, who) in clips:
    b = reverb(a, .5 if who != 'K' else .12, .13 if who != 'K' else .04); s = int(t0 * SR); track[s:s + len(b)] += b[:N - s]
    if who != 'K': inh = breath(.3, .06); aa = max(0, s - int(.38 * SR)); track[aa:aa + len(inh)] += inh[:len(track) - aa]
sf.write(os.path.join(OUT, 'voice48.wav'), track / (np.abs(track).max() + 1e-9) * .9, SR)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(OUT, 'voice48.wav'), '-ar', '44100', '-ac', '1', os.path.join(OUT, 'voice.wav')], check=True)
json.dump(out, open(os.path.join(HERE, 'lines.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(os.path.join(HERE, 'lines.js'), 'w', encoding='utf-8').write('window.LINES = ' + json.dumps(out, ensure_ascii=False) + ';\n')
print('ends %.1f total %.1f' % (t, total)); print(' '.join(f"{l['key']}:{l['t']:.0f}-{l['end']:.0f}" for l in out))
