#!/usr/bin/env python3
"""Sound design for 'Слепое пятно' (5 min). Event times follow lines.json. Usage: python3 -I make_audio.py out.wav"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'shared'))
import numpy as np
from sfx import Mix, SR
LN = {l['key']: l for l in json.load(open(os.path.join(HERE, 'lines.json'), encoding='utf-8'))}
T0 = lambda k: LN[k]['t']; T1 = lambda k: LN[k]['end']; END = 300.0
SA = (5.8, T1('r1') + 5.5); SB = (SA[1], T0('r2') - .7); SC = (SB[1], T0('l3') - 1.2); SE = (SC[1], T0('r5') - .3); SF = (SE[1], T0('r7') + 3.8); SG = (SF[1], T0('l8') - .7); SH = (SG[1], END)
m = Mix(END, seed=44); rng = m.rng
BK = [T0('r3') + .15, T0('l4') + .5, T0('r4') + .2, T1('r4') + 1.4, T0('l5') - 4, T0('l5') + 2.4, T0('a6') - 1.5, T0('a6') + 3.5, T0('l6') - 4, T0('l6') + 1.7, T0('l6') + 5, T0('l6') + 8.5]
m.drone([(0, 0), (6, .05), (SB[0], .1), (SC[0], .14), (SE[0], .16), (SE[1], .32), (SF[1], .22), (SG[1], .04), (SH[0] + 4, .02), (T0('l9'), .1), (END - 12.6, .25), (END - 12.4, 0), (END, 0)], 36, 39.2)
m.wind([(0, 0), (5.5, 0), (7, .1), (SA[1], .08), (SA[1] + 1, 0), (SH[0], 0), (SH[0] + 2, .08), (END - 13, .06), (END - 12.5, 0), (END, 0)])
m.room([(0, 0), (SB[0], 0), (SB[0] + .5, .25), (SC[0], .25), (SC[0] + .3, 0), (SE[0], 0), (SE[0] + .3, .3), (SE[1], .3), (SE[1] + .1, 0), (SG[0], 0), (SG[0] + .3, .2), (SG[1], .2), (SG[1] + .1, 0), (END, 0)], hum=100)
# A: the phone, the footsteps, the school door
m.ding(T0('a2') + .1, 1568, .1, .3)
for k in ('k1', 'k2', 'k3', 'k4', 'k5', 'k6'):
    m.add(m.filt(m.noise(T1(k) - T0(k)), 2200, 8000) * .02, T0(k), 1.0, -.4)
m.steps(T1('r1') + 1.0, SA[1] - 1.3, .62, .08, -.2, .2); m.creak(SA[1] - 2.9, 2.2, 190, .1, .3, False); m.thump(SA[1] - .7, .25, 0, 70)
# B: the corridor
m.steps(SB[0], T0('p1') - .4, .7, .06, -.3, .2); m.steps(T0('p1') - .4, T0('p5') - .8, .62, .06, -.2, .2); m.steps(T1('p6') + 1.2, SB[1] - .6, .42, .09, .2, .2)
for t in np.arange(SB[0] + 3, SB[1] - 2, 3.1): m.click(t, .12, rng.uniform(-.6, .6))
m.thump(T0('p5') + 1.3, .6, 0, 60); m.sting(T0('p6') - .05, .55, 0); m.thump(T0('p6') + .05, .5, 0, 55)
# C: key and camera
m.steps(SC[0], SC[0] + 2.8, .44, .08, -.5, 0)
for k in range(5): m.bell(T0('r2') - .2 + k * .13, 2600 + rng.uniform(-200, 200), .05, .3)
m.ding(T0('l2') + .3, 1760, .1, .3)
# E: the dark corridor: it moves when the light goes out; they run
m.heartbeat(SE[0], SE[1] - .3, .9, .38, .01, .26, .85)
for t in BK: m.thump(t, .55, 0, 52); m.whoosh(t + .05, .18, .3)
m.sting(T0('r3') + .15, .45, 0); m.sting(T0('r4') + .2, .5, 0)
for (a, b) in ((T0('r4') + 3.9, T0('r4') + 6.3), (T0('l5') + 3.0, T0('l5') + 4.9), (T0('l6') - .7, T0('l6') + 1.2)):
    m.steps(a, b, .27, .17, -.3, .5); m.breath(a - .1, 2.0, .13, 0)
m.breath(T0('a5') + .5, 1.8, .1, -.2); m.breath(T0('a6') - .3, 1.8, .12, .3)
m.creak(T0('l6') + 8.3, 1.2, 160, .08, .3, True)
# F: inside the music room: the soft steps behind its back
m.heartbeat(SF[0], SF[1], .85, .6, .01, .3, .5)
for t in np.arange(T0('r6') + 1.2, T1('r7') + .6, .9): m.step(t, .06, rng.uniform(-.4, 0))
m.breath(T0('r6') - .2, 2.2, .1, .3); m.breath(T1('l7') + .6, 2.2, .1, .3)
m.click(T1('r7') + 2.6, .5, -.6); m.thump(T1('r7') + 2.9, .8, -.4, 55); m.sting(T1('r7') + 2.9, .6, 0)
# G: the locked door: knocks from inside
for t in (SG[0] + 1.8, SG[0] + 2.4, SG[0] + 2.8): m.thump(t, .55, .3, 80)
m.rattle(SG[0] + 2.2, SG[0] + 3.0, .3, .1); m.steps(SG[0] + 3.4, SG[1] - .2, .6, .07, 0, -.4)
# H: dawn, birds, then the window
for t in np.arange(SH[0] + 1, END - 14, .9): m.add(m.sine(rng.choice([2600, 3100, 3600, 2900]), .1, .05) * .035, t + rng.random() * .3, 1.0, rng.uniform(-.8, .8))
m.sting(END - 12.5, .9, 0); m.thump(END - 12.5, .8, 0, 50); m.thump(END - 7.5, .9, 0, 45)
m.save(sys.argv[1], fade=(.3, 2.0))
