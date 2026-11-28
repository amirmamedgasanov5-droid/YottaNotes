#!/usr/bin/env python3
"""Script: '200 акул в Каспийском море'. One commentator, local Silero TTS (no text leaves the machine).
Usage: venv/bin/python script.py OUT_DIR   -> lines.json/lines.js + voice wav (with soft breaths)"""
import json, os, sys, numpy as np, soundfile as sf, torch
from silero import silero_tts
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
L = [
 ('x0', 'X', 'Мультик-фантазия. Всё вымышлено, но факты о Каспии настоящие.', 'Fantaziya cizgi filmi. Hər şey uydurmadır, amma Xəzər haqqında faktlar həqiqidir.'),
 ('n1', 'V', 'Что будет, если выпустить двести акул в Каспийское море? Не двести долларов. Двести акул.', 'Xəzər dənizinə iki yüz köpəkbalığı buraxsaq nə olar? İki yüz dollar yox. İki yüz köpəkbalığı.'),
 ('n2', 'V', 'Бульк! Двести акул в воде. Это целая армия, и она в восторге: наконец-то море!', 'Bulk! İki yüz köpəkbalığı suda. Bu bütöv ordudur və o şaddır: nəhayət dəniz!'),
 ('n3', 'V', 'Но Каспий — не океан. Вода тут почти втрое менее солёная.', 'Amma Xəzər okean deyil. Burada suyun şorluğu təxminən üç dəfə azdır.'),
 ('n4', 'V', 'Акулы морщатся. Вкус не тот. Половина армии уже просится обратно.', 'Köpəkbalıqları üz turşudur. Dad o dad deyil. Ordunun yarısı artıq geri qayıtmaq istəyir.'),
 ('n5', 'V', 'На севере море мелкое, как лужа, а зимой замерзает. Акулы упираются носом в лёд и передумывают.', 'Şimalda dəniz gölməçə kimi dayazdır və qışda donur. Köpəkbalıqları burunlarını buza dirəyib fikirlərini dəyişirlər.'),
 ('n6', 'V', 'На юге глубже и теплее. Выжить проще, особенно бычьим акулам: они терпят даже пресную воду.', 'Cənubda daha dərin və istidir. Sağ qalmaq asandır, xüsusilə buğa köpəkbalıqları üçün: onlar şirin suya da dözürlər.'),
 ('n7', 'V', 'Из еды — килька. Мелкая рыбка. Акулы недовольны: это не стейк.', 'Yeməyə kilkə var. Xırda balıq. Köpəkbalıqları narazıdır: bu bifşteks deyil.'),
 ('n8', 'V', 'Осётры смотрят на гостей свысока. Они живут на Земле ещё со времён динозавров.', 'Nərələr qonaqlara yuxarıdan baxır. Onlar Yer üzündə hələ dinozavrlar dövründən yaşayırlar.'),
 ('n9', 'V', 'Каспийский тюлень делает вид, что никого не заметил.', 'Xəzər suiti heç kimi görmədiyini göstərir.'),
 ('n10', 'V', 'Рыбаки в шоке: «Мы просили осётра, а получили акулу!»', 'Balıqçılar şokdadır: «Biz nərə istədik, köpəkbalığı çıxdı!»'),
 ('n11', 'V', 'Итог: двести акул — больше, чем двадцать, но всё равно мало, чтобы надёжно создать новую популяцию. Скорее всего, они не приживутся.', 'Yekun: iki yüz köpəkbalığı iyirmidən çoxdur, amma yeni populyasiya yaratmaq üçün yenə də azdır. Çox güman ki, onlar uyğunlaşmayacaq.'),
 ('n12', 'V', 'Настоящие проблемы Каспия — не акулы, а загрязнение, браконьерство и падающий уровень воды.', 'Xəzərin əsl problemləri köpəkbalıqları deyil, çirklənmə, brakonyerlik və su səviyyəsinin enməsidir.'),
 ('n13', 'V', 'А акулы возвращаются в аквариум. Все двести. Конец.', 'Köpəkbalıqları isə akvariuma qayıdır. Hamısı iki yüz. Son.')]
SR = 48000; model, _ = silero_tts(language='ru', speaker='v4_ru'); rng = np.random.default_rng(3)
def breath(d, amp, lo=250, hi=3500):
    n = int(SR * d); x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, n) * np.hanning(n) ** 1.6 * amp
out = []; chunks = []; t = 0.8
for key, who, ru, az in L:
    if who == 'X': d = 2.8; wav = None
    else:
        wav = model.apply_tts(text=ru, speaker='aidar', sample_rate=SR, put_accent=True, put_yo=True).numpy(); d = len(wav) / SR + .1
    out.append({'key': key, 'who': who, 't': round(t, 2), 'end': round(t + d, 2), 'ru': ru, 'az': az, 'scene': 'sea', 'id': len(out)})
    if wav is not None: chunks.append((t, wav))
    t += d + .45
total = t + 1
track = np.zeros(int(SR * total))
for (t0, w) in chunks:
    s = int(t0 * SR); w = w / (np.abs(w).max() + 1e-9) * .85; track[s:s + len(w)] += w
    inh = breath(.34, .07); a = s - int(.42 * SR); a = max(0, a); track[a:a + len(inh)] += inh[:len(track) - a]          # inhale before the line
    exh = breath(.5, .045, 150, 1800); e = s + len(w) + int(.04 * SR); track[e:e + len(exh)] += exh[:max(0, len(track) - e)]   # soft exhale after it
sf.write(os.path.join(OUT, 'voice.wav'), track / (np.abs(track).max() + 1e-9) * .9, SR)
json.dump(out, open(os.path.join(HERE, 'lines.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(os.path.join(HERE, 'lines.js'), 'w', encoding='utf-8').write('window.LINES = ' + json.dumps(out, ensure_ascii=False) + ';\n')
print('lines', len(out), 'ends %.1f' % t, ' '.join(f"{l['key']}:{l['t']:.0f}-{l['end']:.0f}" for l in out))
