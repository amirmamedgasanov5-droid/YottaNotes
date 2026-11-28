#!/usr/bin/env python3
"""Sound design for 'Слепое пятно'. Scene times mirror index.html (derived from lines.json). Usage: python3 -I make_audio.py out.wav"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'shared'))
import numpy as np
from sfx import Mix, SR
LN = {l['key']: l for l in json.load(open(os.path.join(HERE, 'lines.json'), encoding='utf-8'))}
T0 = lambda k: LN[k]['t']; T1 = lambda k: LN[k]['end']; END = 172.0
A = (5.8, T0('b1') - 1.6); B = (A[1], T1('c4') + 3.0); C = (B[1], T0('d1') - .4); Dd = (C[1], T0('e1') - .5); Ee = (Dd[1], T0('f1') - .4); F = (Ee[1], T0('g1') - .5); Gg = (F[1], END)
m = Mix(END, seed=21); rng = m.rng
m.drone([(0, 0), (6, .05), (A[1], .1), (B[1], .16), (C[1], .06), (Dd[1], .2), (Ee[1], .3), (F[0] + 1, .06), (T0('f2') + 3, .02), (F[1], .12), (Gg[0] + 2, .03), (T1('g3'), .2), (T1('g3') + 1.6, 0), (END, 0)], 36, 39.2)
m.wind([(0, 0), (5.5, 0), (7, .1), (A[1], .08), (A[1] + 1, 0), (Gg[0], 0), (Gg[0] + 2, .08), (T0('g3'), .05), (END, 0)])
m.room([(0, 0), (B[0], 0), (B[0] + .5, .25), (B[1], .25), (B[1] + .3, 0), (Ee[0], 0), (Ee[0] + .3, .3), (Ee[1], .3), (Ee[1] + .1, 0), (END, 0)], hum=100)
# A: steps to the door, door creak
m.steps(T0('a3') + .9, A[1] - 1.5, .44, .1, -.3, .2); m.creak(A[1] - 2.9, 2.2, 190, .1, .3, False); m.thump(A[1] - .7, .25, 0, 70)
# B: steps along the corridor, the photo, the door lock
m.steps(B[0], T0('b1') + 1, .44, .09, -.3, .2); m.steps(T0('b1') + 2, T0('b5') - .5, .46, .08, -.2, .2)
for t in np.arange(B[0] + 3, B[1] - 2, 3.1): m.click(t, .12, rng.uniform(-.6, .6))                      # failing tubes
m.thump(T0('b5') + 1.3, .6, 0, 60); m.sting(T0('b6') - .05, .55, 0); m.thump(T0('b6') + .05, .5, 0, 55)
m.steps(T1('b6') + 2, T0('c1') + .6, .5, .09, .3, .3)
m.click(T0('c4') + .5, .5, 0); m.creak(T0('c4') + .8, 1.6, 170, .1, .3, False)
# C: the camera, a beep
m.steps(C[0], C[0] + 2.8, .46, .08, -.5, 0); m.ding(T1('c5') + .3, 1760, .1, .3)
# D: the tape; every cut it is closer
m.add(m.filt(m.noise(Dd[1] - Dd[0]), 3000, 9000) * .03, Dd[0], 1.0, 0); m.whine(Dd[0], Dd[1], 900, 20, .012)
for t in (T0('d2'), T0('d3'), T0('d4')): m.thump(t, .45, 0, 58); m.sting(t, .25, 0)
for t in (T0('d4') + .1, T0('d4') + 1.3): m.add(m.noise(.5) * np.hanning(int(SR * .5)) * .18, t, 1.0, 0)
m.add(m.noise(.5) * np.hanning(int(SR * .5)) * .3, Dd[1] - .4, 1.0, 0)
# E: pulse, lights-out thumps, the run, the fall
m.heartbeat(Ee[0], Ee[1] - .3, .8, .36, .02, .28, .85)
cutsE = [Ee[0] + 1.6, T0('e2') + .5, T0('e2') + 2.6, T0('e3') - .6, T0('e3') + .9, T0('e4') - .2]
for t in cutsE: m.thump(t, .55, 0, 52); m.whoosh(t + .05, .18, .3)
m.steps(T0('e2') - .1, T0('e3') - .05, .26, .16, .3, -.5); m.thump(T0('e3') - .02, .55, -.2, 70); m.sting(T0('e4') + .5, .6, 0)
for t in np.arange(T0('e4') + .6, T0('e4') + 2.2, .13): m.add(m.sine(1800 + 90 * rng.random(), .04, .02) * .04, t, 1.0, 0)   # pixels crawling
# F: the dark, heavy steps, a breath next to them
m.heartbeat(F[0], F[1] - 1, 1.1, .8, .015, .14, .3)
for t in (T0('f2') + 6, T0('f2') + 7.2, T0('f2') + 9, T0('f2') + 10.6, T0('f2') + 11.6, T0('f2') + 13.2): m.thump(t, .3, rng.uniform(-.5, .5), 55)
m.breath(T0('f2') + 11.8, 2.2, .1, -.1)
# G: birds, a long tone, the cut
for t in np.arange(Gg[0] + 1, T0('g3'), .9): m.add(m.sine(rng.choice([2600, 3100, 3600, 2900]), .1, .05) * .035, t + rng.random() * .3, 1.0, rng.uniform(-.8, .8))
m.sting(T0('g3') + 2.4, .6, 0); m.thump(T1('g3') + 1.2, .6, 0, 48)
m.save(sys.argv[1], fade=(.3, 1.2))
