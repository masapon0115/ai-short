"""AIの断面：ガラスの板52枚。入口14枚・まん中24枚（琥珀のふち。少し浮く）・出口14枚と、まん中を回る輪のレール"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
out, w, h, s = args(1500, 1000, 96); reset(w, h, s); studio(1.05, (0, 0, 1.4))
camera((-4.6, -13.6, 5.2), (0, 0, 1.4), 54)
box((0, 0, -.13), (9.2, 2.6, .26), BLACK(), .1); box((0, 0, .02), (8.9, 2.3, .04), DARKMETAL(), .01)
for x in (-4.3, 4.3):
    for y in (-1, 1): screw((x, y, .06), .06)
cool = mat("coolglass", (.62, .76, .86), 0, .06, .75, 1.3, coat=1); warm = mat("warmglass", (.95, .55, .16), 0, .08, .55, 1.3, coat=1, emit=0)
def plate(x, z, m, edge, sz=1.7):
    box((x, 0, z), (.055, sz, sz), m, .02)
    for a in (-1, 1):
        box((x, a * sz / 2, z), (.07, .05, sz + .05), edge, .01); box((x, 0, z + a * sz / 2), (.07, sz + .05, .05), edge, .01)
for k in range(14):
    plate(-3.9 + k * .13, 1.1, cool, STEEL()); plate(2.21 + k * .13, 1.1, cool, STEEL())
for k in range(24): plate(-1.72 + k * .15, 1.55, warm, COPPER())
for y in (-.92, .92):                                      # 支えの棒
    for x0, x1, z in ((-4.05, -2.05, .2), (2.05, 4.05, .2)): cyl(((x0 + x1) / 2, y, z), .05, x1 - x0, STEEL(), .01, (0, math.pi / 2, 0))
    cyl((0, y, .64), .05, 3.7, STEEL(), .01, (0, math.pi / 2, 0))
    for x in (-1.75, 1.75): cyl((x, y, .33), .06, .62, GUN(), .01)
# まん中だけをくり返す、上のガラスの戻り道
tube([(1.95, 0, 1.6), (2.12, 0, 2.6), (1.5, 0, 3.15), (0, 0, 3.25), (-1.5, 0, 3.15), (-2.12, 0, 2.6), (-1.95, 0, 1.6)], .13, GLASS(), .02)
for x in (-1.2, 0, 1.2): torus((x, 0, 3.2 + (.04 if x == 0 else 0)), .15, .045, STEEL(), (0, math.pi / 2, 0))
render(out)
