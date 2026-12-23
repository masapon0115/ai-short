"""輪が1つの機械（左）と、輪が4つの機械（右）。軽い1回と賢い4回の見くらべ"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
out, w, h, s = args(1500, 1000, 96); reset(w, h, s); studio(1.05, (0, 0, 1.6))
camera((0, -13.5, 4.2), (0, 0, 1.55), 60)
lamp = mat("lamp", (1, .55, .14), emit=2.4); X = (math.pi / 2, 0, 0)
def machine(cx, n):
    box((cx, 0, .28), (3.2, 2.6, .56), GUN(), .12); box((cx, -1.32, .28), (2.7, .05, .34), BLACK(), .04)
    for k in range(4): ball((cx - .6 + k * .4, -1.36, .28), .075, lamp if k < n else mat("lampoff", (.12, .13, .15), 0, .2), 28)
    for x in (-1.4, 1.4): screw((cx + x, -1.1, .58), .07); screw((cx + x, 1.1, .58), .07)
    cyl((cx, 0, .68), .75, .24, STEEL(), .05)
    for k in range(n):
        y = (k - (n - 1) / 2) * .5; z = 2.05
        torus((cx + (k - (n - 1) / 2) * .30, y, z), 1.12, .13, GLASS(), X); torus((cx + (k - (n - 1) / 2) * .30, y, z), 1.12, .055, mat("glow", (.95, .30, .02), emit=.42), X)
        for a in (.25, .75, 1.25, 1.75):
            o = torus((cx + (k - (n - 1) / 2) * .30 + 1.12 * math.cos(a * math.pi), y, z + 1.12 * math.sin(a * math.pi)), .17, .05, STEEL())
            o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((-math.sin(a * math.pi), 0, math.cos(a * math.pi))).to_track_quat("Z", "Y")
        cyl((cx + (k - (n - 1) / 2) * .30, y, .84), .09, .24, COPPER(), .02)
machine(-2.15, 1); machine(2.15, 4)
render(out)
