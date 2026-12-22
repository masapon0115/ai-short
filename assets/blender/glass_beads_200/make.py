"""200個に1個（0.5%）：金属の皿に並んだ200個のガラス玉。1個だけ琥珀色"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
out, w, h, s = args(); reset(w, h, s); studio(1.35, (0, 0, 0))
NX, NY, P, R = 20, 10, .40, .178
W, D = NX * P + .3, NY * P + .3
box((0, 0, -.2), (W + .7, D + .7, .26), BLACK(), .12)
box((0, 0, -.05), (W + .1, D + .1, .06), mat("plate", (.22, .26, .33), 1, .32, bump=.1, scale=(14, 1, 1)), .02)
for y in (-1, 1): box((0, y * (D / 2 + .1), .06), (W + .4, .16, .26), STEEL(), .05)
for x in (-1, 1): box((x * (W / 2 + .1), 0, .06), (.16, D + .05, .26), STEEL(), .05)
for x in (-1, 1):
    for y in (-1, 1): screw((x * (W / 2 + .1), y * (D / 2 + .1), .2), .055)
b0 = ball((0, 0, -9), R, GLASS(), 40); a0 = ball((0, 0, -9), R, AMBER(), 40)
for i in range(NX):
    for j in range(NY):
        hit = (i, j) == (13, 4); src = a0 if hit else b0
        x, y = (i - (NX - 1) / 2) * P, (j - (NY - 1) / 2) * P
        o = bpy.data.objects.new("b", src.data); bpy.context.collection.objects.link(o); o.location = (x, y, R); o.visible_shadow = hit
        t = torus((x, y, 0), .11, .02, GUN()) if (i + j) % 1 == 0 and i == 0 and j == 0 else None
        if t: ring = t
        else:
            q = bpy.data.objects.new("r", ring.data); bpy.context.collection.objects.link(q); q.location = (x, y, 0)
camera((0, -9.6, 10.6), (0, -.1, 0), 52)
render(out)
