"""動く版：AIロボット60体が波のように動きまわり、人の駒6つが前であわてる。くり返し再生できる"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _anim import *
import random
out, w, h, s, N, a, b, st = aargs(); reset(w, h, s); crystal_world(); studio(.55, (0, 0, .8)); camera((0, -13.5, 7.6), (0, .15, .5), 46)
eye = mat("eye", (1, 1, 1), emit=2.0); vis = mat("visor", (.01, .05, .16), 0, .03, coat=1)
gbox((0, 1.0, -.12), (10.4, 6.0, .24), ICE(), .07); gbox((0, -2.6, -.12), (6.6, 1.15, .24), ICE(), .07)
old = set(bpy.data.objects)
cyl((0, 0, .05), .27, .1, CHROME(), .03, v=32); gbox((0, 0, .33), (.42, .32, .42), BLUE(), .08); arms = []
for q in (-1, 1): cyl((q * .27, 0, .33), .055, .34, CHROME(), .02, v=16)
body = new_since(old); old = set(bpy.data.objects)
cyl((0, 0, .57), .07, .1, CHROME(), 0, v=20); gbox((0, 0, .80), (.52, .40, .38), BLUE(), .1); box((0, -.19, .80), (.40, .05, .22), vis, .02)
for q in (-1, 1): ball((q * .095, -.218, .81), .036, eye, 14); cyl((q * .28, 0, .8), .07, .07, CHROME(), .01, (0, math.pi / 2, 0), 20)
cyl((0, 0, 1.05), .014, .16, CHROME(), 0, v=10); ball((0, 0, 1.14), .04, COPPER(), 14); head = new_since(old)
def copy(objs, off):
    r = []
    for o in objs: c = o.copy(); bpy.context.collection.objects.link(c); c.location = o.location + Vector(off); r.append(c)
    return r
rnd = random.Random(2); BOT = []
for r in range(5):
    for c in range(12):
        p = ((c - 5.5) * .83, -1.25 + r * 1.12, 0); g = group(copy(body, p), p); hd = group(copy(head, p), p); hd.parent = g; hd.matrix_parent_inverse = g.matrix_world.inverted(); BOT.append((g, hd, Vector(p), c, r, rnd.random(), rnd.choice((1, 2)), rnd.choice((-1, 1))))
for o in body + head: bpy.data.objects.remove(o)
MEN = []
for i in range(6):
    x = (i - 2.5) * 1.0; old = set(bpy.data.objects); cyl((x, -2.6, .06), .32, .12, CHROME(), .03, v=48)
    bpy.ops.mesh.primitive_cone_add(radius1=.29, radius2=.13, depth=.72, location=(x, -2.6, .48), vertices=64); done(bpy.context.object, HONEY(), bevel=.05); torus((x, -2.6, .84), .14, .04, HONEY()); ball((x, -2.6, 1.06), .235, HONEY()); MEN.append((group(new_since(old), (x, -2.6, 0)), x, i))
W = 2 * math.pi
def fn(t):
    for g, hd, p, c, r, u, k, q in BOT:
        g.location = p + Vector((.09 * math.sin(W * (k * t + u)), .07 * math.cos(W * (k * t + u)), .30 * max(0, math.sin(W * (2 * t - c / 12 - r * .08))) ** 2)); g.rotation_euler = (0, .07 * math.sin(W * (2 * t + u)), 0); hd.rotation_euler = (0, 0, .55 * q * math.sin(W * (k * t + u)))
    for g, x, i in MEN: v = W * (2 * t + i * .37); g.location = (x + .11 * math.sin(v), -2.6, .10 * abs(math.sin(2 * v))); g.rotation_euler = (0, .20 * math.sin(v + .6), 0)
play(out, range(a, b, st), fn, N)
