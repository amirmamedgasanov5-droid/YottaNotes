#!/usr/bin/env python3
"""Sound design for 'Квадраты': drones, hum that suddenly stops, heartbeat, breath. Usage: python3 -I make_audio.py out.wav"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'shared'))
import numpy as np
from sfx import Mix, SR
END = 162.0; m = Mix(END, seed=13); rng = m.rng
# low unsettling drone that grows; dips to nearly nothing when the fridge stops, and at the end
m.drone([(0, 0), (6, .04), (38, .1), (49.3, .13), (49.5, .01), (53, .02), (60, .14), (72, .2), (106, .28), (126, .34), (149, .42), (150.2, 0), (END, 0)], 38, 41.3)
m.room([(0, 0), (5, 0), (6, .25), (150, .3), (150.3, 0), (END, 0)], hum=50)
m.whine(28, 36, 1300, 40, .014); m.whine(139, 150, 1500, 50, .02)
# elevator
m.ding(10.05, 988, .2, .0); m.thump(10.1, .15, 0, 60)
m.add(m.filt(m.noise(9), 50, 320) * .1 * np.hanning(int(SR * 9)) ** .5, 12, 1.0, 0)          # motor
m.thump(20.7, .75, 0, 48); m.creak(20.8, 1.2, 140, .09, 0, True)                                 # it stops
for t in (24.3, 28.3): m.click(t, .3, 0); m.thump(t, .2, 0, 70)
m.ding(35.8, 784, .22, 0); m.steps(35.6, 37.4, .5, .12, .3, -.3)
# apartment: the fridge that hums... and stops
for f, a in ((50, .05), (100, .03), (150, .018)): m.add(m.sine(f, 11.5, 999) * a, 38, 1.0, -.5)
m.add(m.filt(m.noise(1.6), 1800, 6500) * np.hanning(int(SR * 1.6)) * .07, 41, 1.0, .1)         # water
m.thump(45.2, .1, 0, 90)
for t in (60.2, 66.4): m.thump(t, .35, .6, 55)                                                   # something knocks, far away
m.breath(53.5, 1.6, .06, -.5)
# peephole
m.heartbeat(72, 105.5, 1.0, .5, .045, .22, .7)
m.creak(99.8, 1.6, 200, .09, .3, False); m.click(101.2, .4, 0); m.rattle(101.3, 102.4, .3, .08)
for t in (81.9, 91.9): m.thump(t, .25, 0, 62)
# phone
m.vibrate(106.4, .5, .14, 0); m.vibrate(112.4, .5, .12, 0)
m.ding(120.2, 880, .25, 0); m.ding(120.8, 660, .18, 0)
# mirror
for t in (128, 137.5, 146): m.breath(t, 1.8, .1, -.4)
m.sting(145.5, .45, 0)
# the one frame
m.sting(154.0, .9, 0); m.thump(154.0, .8, 0, 55)
m.save(sys.argv[1], fade=(.3, 1.0))
