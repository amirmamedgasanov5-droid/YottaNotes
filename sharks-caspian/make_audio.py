#!/usr/bin/env python3
"""Music + sound effects for '20 акул' (no voices). Event times come from lines.json keys.
Usage: python3 -I make_audio.py out.wav"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'shared'))
import numpy as np
from sfx import Mix, SR

LINES = {l['key']: l for l in json.load(open(os.path.join(HERE, 'lines.json'), encoding='utf-8'))}
SCN = {}
for l in LINES.values(): SCN.setdefault(l['scene'], l['t'])
T0 = lambda k: LINES[k]['t']; T1 = lambda k: LINES[k]['end']
cutT = lambda n: SCN[n] - .45
END = 98
m = Mix(END, seed=88); rng = m.rng; ta = m.ta
hz = lambda n: 440 * 2 ** ((n - 69) / 12)

# ---------------- helpers ----------------
def slide(at, f0, f1, d=.5, amp=.2, pan=0.0):
    tt = ta(d); fr = np.geomspace(f0, f1, len(tt)); s = np.sin(2 * np.pi * np.cumsum(fr) / SR) + .3 * np.sin(4 * np.pi * np.cumsum(fr) / SR)
    m.add(s * np.hanning(len(tt)) ** .5 * amp, at, 1.0, pan)
def boing(at, amp=.22, pan=0.0):
    d = .55; tt = ta(d); fr = 260 + 180 * np.sin(2 * np.pi * 9 * tt) * np.exp(-tt * 4) + 120 * np.exp(-tt * 3)
    m.add(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt * 5) * amp, at, 1.0, pan)
def punch(at, amp=.4, pan=0.0, f=110):
    m.add(m.filt(m.noise(.22), 500, 6000) * np.hanning(int(SR * .22)) * amp * .5, at - .08, 1.0, pan); m.thump(at, amp, pan, f)
def miss(at, amp=.12, pan=0.0): m.whoosh(at, amp, pan)
def clang(at, amp=.22, pan=.2): m.add((m.sine(520, 1.0, .25) + .6 * m.sine(1370, 1.0, .18) + .4 * m.sine(2410, 1.0, .1)) * amp, at, 1.0, pan)
def shutter(at, amp=.1): m.click(at, amp, 0); m.click(at + .06, amp * .8, 0)
def chime(at, notes=(72, 76, 79, 84), amp=.12, gap=.09):
    for i, n in enumerate(notes): m.add(m.sine(hz(n), .6, .18) * amp, at + i * gap, 1.0, 0)
def munch(at, n=6, amp=.1):
    for k in range(n): m.add(m.filt(m.noise(.08), 300, 2500) * m.env(.08, .03, .003) * amp * (.6 + .4 * rng.random()), at + k * .22, 1.0, 0)
def bellring(at, amp=.28):
    d = 1.8; m.add((m.sine(880, d, .55) + .6 * m.sine(1320, d, .4) + .4 * m.sine(2200, d, .25)) * amp, at, 1.0, 0)
def snore(t0, t1, amp=.07, pan=.7):
    t = t0
    while t < t1:
        m.add(m.filt(m.noise(1.1), 80, 380) * np.hanning(int(SR * 1.1)) ** 2 * amp, t, 1.0, pan); t += 2.4
def pop(at, amp=.12, pan=0.0): m.add(m.sine(700, .12, .03) * amp + m.sine(1100, .12, .02) * amp * .5, at, 1.0, pan)
def crowd(env_pts): m.bed(m.filt(rng.standard_normal(m.N), 500, 3000), env_pts)
def scribble(t0, t1, amp=.05):
    t = t0
    while t < t1: m.add(m.filt(m.noise(.12), 2500, 9000) * np.hanning(int(SR * .12)) * amp, t, 1.0, 0); t += .14
def fanfare(at, amp=.1):
    for i, n in enumerate((60, 64, 67, 72, 67, 72)):
        d = .16 if i < 5 else .7; m.add((m.square(hz(n), d) * .5 + m.sine(hz(n), d, 99) * .5) * m.env(d, d * .7, .004) * amp, at + i * .14, 1.0, 0)

CH = {'Am': (45, (57, 60, 64)), 'F': (41, (53, 57, 60)), 'C': (48, (60, 64, 67)), 'G': (43, (55, 59, 62)), 'Dm': (38, (50, 53, 57)), 'E': (40, (52, 56, 59))}
def music(t0, t1, bpm, prog, vol):
    beat = 60 / bpm; t = t0; bar = 0
    while t < t1 - .01:
        root, tri = CH[prog[bar % len(prog)]]
        for b in range(4):
            tb = t + b * beat
            if tb >= t1: break
            if b in (0, 2): m.add(m.square(hz(root + (12 if b == 2 and bpm > 130 else 0)), beat * .9) * m.env(beat * .9, .25, .004) * vol * 1.3, tb, 1.0, -.1)
            for k in range(2):
                n = tri[(b * 2 + k) % 3]; tt = tb + k * beat / 2
                if tt >= t1: break
                d = beat / 2
                m.add(np.sin(2 * np.pi * hz(n + 12) * ta(d)) * m.env(d, d * .8, .003) * vol * .9 + np.sign(np.sin(2 * np.pi * hz(n) * ta(d))) * m.env(d, d * .5, .003) * vol * .25, tt, 1.0, .15)
            m.add(m.filt(m.noise(.04), 6000, None) * m.env(.04, .012, .001) * vol * .5, tb + beat / 2, 1.0, .3)
            if bpm > 120: m.add(m.sine(70, .12, .04, attack=.002) * vol * 1.6, tb, 1.0, 0)
        t += 4 * beat; bar += 1




tk1 = T0('n2') + .2
music(2.5, T1('n13'), 96, ['C', 'Am', 'F', 'G'], .035)
m.room([(0, 0), (3, 0), (3.6, .35), (END, 0)], hum=45)
m.add(m.filt(rng.standard_normal(m.N), 120, 900) * .03, 0, 1.0, 0)    # constant water hum
slide(.4, 200, 1200, 1.0, .12); chime(1.6, (72, 79, 84, 88), .09)
for t in np.arange(T0('n1') - .5, T0('n1') + 1.0, .45): m.thump(t, .15, -.6, 60)          # crane
m.add(m.filt(m.noise(.8), 200, 1600) * np.hanning(int(SR * .8)) * .1, tk1 + .2, 1.0, 0)   # tank tips
for i in range(20):
    td = tk1 + .7 + i * .13 + .5
    m.add(m.filt(m.noise(.35), 400, 5000) * np.hanning(int(SR * .35)) * .12, td - .02, 1.0, -.7 + i * .07)   # splash
    m.thump(td + .05, .1, -.7 + i * .07, 120); pop(td + .15, .05, 0)
    m.add(m.sine(500 + 40 * (i % 7), .08, .03) * .06, td + .1, 1.0, 0)
for t in np.arange(T0('n3') + .6, T0('n3') + 3.2, .35): pop(t, .06, np.sin(t))
boing(T0('n4') + 1.0, .14, .5); slide(T0('n4') + 1.9, 300, 900, .5, .1, .5)
m.add(m.sine(160, .6, .25) * .12, T0('n4') + 1.0, 1.0, 0)                          # "bleh"
m.thump(T0('n5') + 3.55, .5, 0, 120); clang(T0('n5') + 3.6, .12, 0); chime(T0('n5') + 3.8, (76, 72, 67), .06, .14)
for t in np.arange(T0('n5') + 3.9, T0('n5') + 5.2, .2): m.add(m.sine(2200, .05, .02) * .05, t, 1.0, .3)    # shivering
slide(T0('n6') + .5, 400, 700, 1.0, .06, 0)
for t in np.arange(T0('n7') + .5, T1('n7'), .3): pop(t, .04, np.sin(t * 3))
munch(T0('n7') + 2.0, 5, .09)
for t in np.arange(T0('n8') + .5, T1('n8') - 1, 1.6): m.add(m.filt(m.noise(.9), 60, 400) * np.hanning(int(SR * .9)) * .09, t, 1.0, -.4)      # big fish swish
chime(T0('n8') + 3.0, (60, 64, 67), .05, .2)
for k, n in enumerate((84, 88, 86, 91)): m.add(m.sine(hz(n), .22, .12) * .07, T0('n9') + 1.0 + k * .45, 1.0, .3)                                 # seal whistle
m.steps(T0('n10') - .4, T0('n10') + .9, .3, .08, -.5, .2)
m.add(m.filt(m.noise(.7), 500, 4000) * np.hanning(int(SR * .7)) * .1, T0('n10') + 1.7, 1.0, 0); boing(T0('n10') + 2.2, .14, 0)
for t in (T0('n11') + 1.8, T0('n11') + 3.2): m.add(m.sine(220, .5, .3) * .1, t, 1.0, 0)
for k in range(3): m.add(m.sine(hz(52 + k * 2), .3, .2) * .09, T0('n12') + 2.4 + k * 2.3, 1.0, 0); m.thump(T0('n12') + 2.4 + k * 2.3, .2, 0, 90)
fanfare(T0('n13') + .5, .07); chime(T0('n13') + 1.8, (72, 76, 79, 84), .09, .12)
m.save(sys.argv[1], fade=(.3, 2.0))
