#!/usr/bin/env python3
"""Script: '20 акул в Каспийском море' (one commentator voice, Google TTS). Timings from real clip lengths.
Usage: python3 -I script.py CACHE_DIR"""
import json, os, sys, subprocess, hashlib, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = sys.argv[1]; os.makedirs(CACHE, exist_ok=True)
L = [
 ('x0', 'X', 'Мультик-фантазия. Всё вымышлено, но факты о Каспии настоящие.', 'Fantaziya cizgi filmi. Hər şey uydurmadır, amma Xəzər haqqında faktlar həqiqidir.', .1),
 ('n1', 'V', 'Что будет, если выпустить двадцать акул в Каспийское море? Не двадцать долларов. Двадцать акул.', 'Xəzər dənizinə iyirmi köpəkbalığı buraxsaq nə olar? İyirmi dollar yox. İyirmi köpəkbalığı.', .2),
 ('n2', 'V', 'Плюх! Двадцать акул в воде. Они в восторге: наконец-то море!', 'Plyux! İyirmi köpəkbalığı suda. Onlar şaddır: nəhayət dəniz!', .2),
 ('n3', 'V', 'Но Каспий — это не океан. Вода тут почти втрое менее солёная.', 'Amma Xəzər okean deyil. Burada suyun şorluğu təxminən üç dəfə azdır.', .2),
 ('n4', 'V', 'Акулы морщатся. Вкус не тот. Одна уже просится обратно.', 'Köpəkbalıqları üz turşudur. Dad o dad deyil. Biri artıq geri qayıtmaq istəyir.', .2),
 ('n5', 'V', 'На севере море мелкое, как лужа, а зимой замерзает. Акулы упираются носом в лёд и передумывают.', 'Şimalda dəniz gölməçə kimi dayazdır və qışda donur. Köpəkbalıqları burunlarını buza dirəyib fikirlərini dəyişirlər.', .2),
 ('n6', 'V', 'На юге глубже и теплее. Выжить проще, особенно бычьим акулам: они терпят даже пресную воду.', 'Cənubda daha dərin və istidir. Sağ qalmaq asandır, xüsusilə buğa köpəkbalıqları üçün: onlar şirin suya da dözürlər.', .2),
 ('n7', 'V', 'Из еды — килька. Мелкая рыбка. Акулы недовольны: это не стейк.', 'Yeməyə kilkə var. Xırda balıq. Köpəkbalıqları narazıdır: bu bifşteks deyil.', .2),
 ('n8', 'V', 'Осётры смотрят на гостей свысока. Они живут на Земле ещё со времён динозавров.', 'Nərələr qonaqlara yuxarıdan baxır. Onlar Yer üzündə hələ dinozavrlar dövründən yaşayırlar.', .2),
 ('n9', 'V', 'Каспийский тюлень делает вид, что никого не заметил.', 'Xəzər suiti heç kimi görmədiyini göstərir.', .2),
 ('n10', 'V', 'Рыбаки в шоке: «Мы просили осётра, а получили акулу!»', 'Balıqçılar şokdadır: «Biz nərə istədik, köpəkbalığı çıxdı!»', .2),
 ('n11', 'V', 'Итог: двадцать акул — слишком мало, чтобы создать новую популяцию. Скорее всего, они не приживутся.', 'Yekun: iyirmi köpəkbalığı yeni populyasiya yaratmaq üçün çox azdır. Çox güman ki, onlar uyğunlaşmayacaq.', .2),
 ('n12', 'V', 'Настоящие проблемы Каспия — не акулы, а загрязнение, браконьерство и падающий уровень воды.', 'Xəzərin əsl problemləri köpəkbalıqları deyil, çirklənmə, brakonyerlik və su səviyyəsinin enməsidir.', .3),
 ('n13', 'V', 'А акулы возвращаются в аквариум. Конец.', 'Köpəkbalıqları isə akvariuma qayıdır. Son.', .1)]
def dur(text):
    p = os.path.join(CACHE, hashlib.md5(('ru' + text).encode()).hexdigest() + '.mp3')
    if not os.path.exists(p):
        u = 'https://translate.google.com/translate_tts?' + urllib.parse.urlencode({'ie': 'UTF-8', 'q': text, 'tl': 'ru', 'client': 'tw-ob'})
        open(p, 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read())
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
out = []; t = 0.8
for key, who, ru, az, pause in L:
    d = 2.8 if who == 'X' else dur(ru) + .1
    out.append({'key': key, 'who': who, 't': round(t, 2), 'end': round(t + d, 2), 'ru': ru, 'az': az, 'scene': 'sea', 'id': len(out)})
    t += d + pause
print('lines', len(out), 'ends %.1f' % t)
json.dump(out, open(os.path.join(HERE, 'lines.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(os.path.join(HERE, 'lines.js'), 'w', encoding='utf-8').write('window.LINES = ' + json.dumps(out, ensure_ascii=False) + ';\n')
print(' '.join(f"{l['key']}:{l['t']:.0f}-{l['end']:.0f}" for l in out))
