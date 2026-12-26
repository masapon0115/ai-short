"""下り階段：上の段にガラス板18枚と銀の玉、1段下にガラス板9枚と琥珀の玉、いちばん下に目標の台（文字は後から重ねる）"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
out, w, h, s = args(1500, 1000, 72); reset(w, h, s); studio(1.1, (0, 0, 1.3))
NA, NB = int(os.environ.get("NA", 18)), int(os.environ.get("NB", 9)); X = (math.pi / 2, 0, 0)
PLATE = mat("plate", (.55, .75, .86), 0, .06, .55, 1.45, coat=1); BRASS = mat("brass", (.80, .60, .30), 1, .24)
TARGET = mat("target", (.55, .85, .72), 0, .15, .3, 1.45, coat=1)
def step(cx, wd, top):
    box((cx, 0, top / 2), (wd, 2.2, top), GUN(), .05); box((cx, 0, top + .02), (wd - .08, 2.12, .05), STEEL(), .02)
    box((cx, -1.11, top - .10), (wd - .16, .03, .05), BRASS, .01)
    for e in (-1, 1): screw((cx + e * (wd / 2 - .14), -1.11, top - .27), .05, X)
    for k in range(int((top - .5) / .13)): box((cx, -1.105, .16 + k * .13), (wd - .7, .03, .045), BLACK(), .01)          # 放熱のすきま
def stack(x, y, z, n):
    cyl((x, y, z + .05), .06, .1, STEEL()); box((x, y, z + .05), (.95, .95, .05), DARKMETAL(), .02)
    for k in range(n): box((x, y, z + .12 + k * .082), (.84, .84, .05), PLATE, .015)
    t = z + .12 + n * .082
    for a in (-.34, .34):
        for b in (-.34, .34): cyl((x + a, y + b, (z + t) / 2 + .02), .022, t - z, BRASS, .004, v=24); screw((x + a, y + b, t), .045)
def orb(x, y, z, m):
    torus((x, y, z + .06), .2, .045, STEEL()); cyl((x, y, z + .03), .27, .05, GUN(), .02); ball((x, y, z + .42), .34, m, 96)
box((0, 0, -.1), (7.6, 2.7, .2), BLACK(), .07)
A, B = 1.75, .95
step(-2.35, 2.35, A); step(0, 2.35, B)
stack(-2.85, .1, A + .04, NA); stack(-.5, .1, B + .04, NB)
orb(-1.75, -.35, A + .04, mat("chrome", (.75, .77, .8), 1, .07)); orb(.62, -.35, B + .04, AMBER())
# 目標の台
box((2.4, 0, .1), (2.3, 2.2, .2), GUN(), .05); cyl((2.4, -.1, .24), .85, .1, STEEL(), .03); cyl((2.4, -.1, .3), .72, .06, TARGET, .02)
for r in (.5, .27): torus((2.4, -.1, .335), r, .022, STEEL())
cyl((2.4, -.1, .34), .07, .04, BRASS, .01)
camera((.8, -12.5, 4.6), (-.08, 0, 1.42), 57)
render(out)
