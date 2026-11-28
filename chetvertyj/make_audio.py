#!/usr/bin/env python3
"""Sound for 'Четвёртый': candle room tone, four breaths (the fourth is not one of ours), blackouts. Usage: python3 -I make_audio.py out.wav"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'shared'))
import numpy as np
from sfx import Mix, SR
LN = {l['key']: l for l in json.load(open(os.path.join(HERE, 'lines.json'), encoding='utf-8'))}
T0 = lambda k: LN[k]['t']; T1 = lambda k: LN[k]['end']; END = 68.0
m = Mix(END, seed=31); rng = m.rng
BO = [(T1('l2') + .55, T1('l2') + .95), (T1('l3') + .45, T1('l3') + .95), (T1('l4') + .3, T0('l5') - .25), (T1('r5') + .4, T1('r5') + 3.4)]
m.drone([(0, 0), (3, .05), (T0('l2'), .1), (T0('l4'), .18), (BO[3][0], .3), (BO[3][1], .05), (T1('l6') + 1.4, .0), (END, 0)], 38, 41.2)
m.room([(0, 0), (3.4, 0), (3.8, .22), (END - 6, .22), (END - 5, 0), (END, 0)], hum=50)
for t in np.arange(4, END - 7, .35): m.add(m.filt(m.noise(.05), 2500, 8000) * np.hanning(int(SR * .05)) * .025 * rng.random(), t, 1.0, 0)   # candles crackle
m.sting(.2, .3, 0); m.thump(.4, .4, 0, 60)
# the breaths: three belong to the friends, and one that does not
for t in np.arange(T1('l2') - 5.4 + 7.5, T1('l2') + 18, 2.3):
    pass
for i, (pan, a) in enumerate([(-.6, .06), (-.2, .06), (.2, .06)]): m.breath(T0('l2') - 3.4 + i * .3, 1.7, a, pan)
for t in np.arange(T0('l2') - .6, T0('l5'), 2.2): m.breath(t, 1.9, .09, .9)           # the fourth, always on the right
m.breath(T0('l2') + .2, 2.0, .12, .95)
for k, (a, b) in enumerate(BO):
    m.thump(a, .6 + .1 * k, 0, 52); m.sting(a, .35 + .1 * k, 0); m.creak(a + .1, .9, 200, .08, .6 - .3 * k, False)
m.heartbeat(T0('l3'), BO[3][0], 1.0, .5, .03, .14, .6)
m.click(T1('r5') + .2, .4, 0); m.add(m.filt(m.noise(.6), 100, 900) * np.hanning(int(SR * .6)) * .2, T1('r5') + .6, 1.0, 0)
m.thump(BO[3][1] - .1, .8, 0, 48); m.sting(BO[3][1], .8, 0)
m.ding(T0('l6') - .1, 1760, .06, .3); m.sting(T1('l6') + .6, .6, 0)
m.save(sys.argv[1], fade=(.3, 1.2))
