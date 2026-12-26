"""スーツケース2つ：左は服がぐちゃぐちゃであふれ、右は同じ大きさにきれいに巻いてたくさん入っている"""
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
out, w, h, s = args(1500, 1000, 64); reset(w, h, s); studio(1.15, (0, 0, .8)); random.seed(4)
SHELL = mat("shell", (.50, .53, .57), 1, .26, bump=.08, scale=(1, 14, 1)); LINER = mat("liner", (.06, .07, .10), 0, .7)
LEATHER = mat("leather", (.16, .07, .035), 0, .4, coat=.3, bump=.25)
CL = [mat(f"cl{i}", c, 0, .75, bump=.35, scale=(4, 4, 4)) for i, c in enumerate([(.62, .60, .55), (.10, .17, .30), (.45, .47, .50), (.24, .30, .27), (.70, .66, .58)])]
W, D, H, T = 2.7, 1.75, .62, .07
def case(cx):
    def b(x, y, z, sx, sy, sz, m, bv=.03, r=(0, 0, 0)): return box((cx + x, y, z), (sx, sy, sz), m, bv, r)
    b(0, 0, .16, W, D, T, SHELL, .03)
    for e in (-1, 1):
        b(0, e * (D / 2 - T / 2), .16 + H / 2, W, T, H, SHELL, .03); b(e * (W / 2 - T / 2), 0, .16 + H / 2, T, D, H, SHELL, .03)
    b(0, 0, .21, W - .16, D - .16, .03, LINER, .01)
    for k in range(9): b(-W / 2 + .3 + k * (W - .6) / 8, -D / 2 - .012, .16 + H / 2, .07, .035, H - .14, SHELL, .015)      # 前面のリブ
    for x in (-W / 2, W / 2):
        for y in (-D / 2, D / 2): cyl((cx + x * .985, y * .975, .16 + H / 2), .075, H + .05, GUN(), .03)                 # 角の補強
    for x in (-.8, .8):                                                                                               # 留め金
        b(x, -D / 2 - .05, .16 + H - .09, .24, .05, .2, STEEL(), .02); b(x, -D / 2 - .085, .16 + H - .06, .12, .03, .1, COPPER(), .01)
    b(0, -D / 2 - .06, .45, .62, .05, .05, LEATHER, .02)
    tube([(cx - .3, -D / 2 - .05, .45), (cx - .26, -D / 2 - .2, .42), (cx, -D / 2 - .24, .41), (cx + .26, -D / 2 - .2, .42), (cx + .3, -D / 2 - .05, .45)], .04, LEATHER)
    for x in (-W / 2 + .25, W / 2 - .25): cyl((cx + x, -D / 2 + .15, .07), .09, .1, RUBBER(), .02, (0, math.pi / 2, 0))
    # ふた（うしろに開いている）
    a = math.radians(-14); y0 = D / 2 + .03; z0 = .16 + H
    def l(x, u, v, sx, su, sv, m, bv=.03):   # u=高さ方向 v=手前方向
        b(x, y0 - v * math.cos(a) - u * math.sin(a), z0 + u * math.cos(a) - v * math.sin(a), sx, sv, su, m, bv, (a, 0, 0))
    l(0, D / 2, -.2, W, D, T, SHELL); l(0, D / 2, -.15, W - .15, D - .15, .02, LINER, .01)
    for e in (0, 1): l(0, e * (D - T) + T / 2, -.08, W, T, .28, SHELL)
    for e in (-1, 1): l(e * (W / 2 - T / 2), D / 2, -.08, T, D, .28, SHELL)
    for e in (-1, 1): l(e * .5, D / 2, -.125, .07, D - .2, .02, LEATHER, .008)                                             # 内側のベルト
def cloth(cx, x, y, z, sx, sy, m, amp, seed):                                                                    # くしゃくしゃの布
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=90, y_subdivisions=90, size=1, location=(cx + x, y, z), rotation=(random.uniform(-.3, .3), random.uniform(-.3, .3), random.uniform(0, 6)))
    o = bpy.context.object; o.scale = (sx, sy, 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    from mathutils import noise
    for v in o.data.vertices:
        p = v.co; q = Vector((p.x * 1.5 + seed, p.y * 1.5, seed * .7)); r = noise.noise(q) * 1.0 + abs(noise.noise(q * 2.3)) * .8 + noise.noise(q * 5) * .16
        d = (p.x / sx * 2) ** 2 + (p.y / sy * 2) ** 2
        p.z = r * amp - d * .13; p.x += noise.noise(q + Vector((9, 0, 0))) * .28; p.y += noise.noise(q + Vector((0, 9, 0))) * .28
    m2 = o.modifiers.new("s", "SOLIDIFY"); m2.thickness = .035; return done(o, m)
L, R = -1.65, 1.65
case(L); case(R)
for k in range(13): cloth(L, random.uniform(-.75, .75), random.uniform(-.35, .4), .48 + k * .055, random.uniform(1.1, 1.5), random.uniform(.8, 1.1), CL[k % 5], .42, k * 3.7)
cloth(L, -.85, -.78, .82, .9, .75, CL[1], .3, 55); cloth(L, .8, -.78, .84, .85, .8, CL[4], .3, 71)
def roll(x, y, z, r, ln, m):                                                                                     # うず巻きに巻いた服
    n = 150; pts = []
    for i in range(n):
        t = i / (n - 1); a = t * 2 * math.pi * 4.2; q = r * (.14 + .86 * t); pts.append((q * math.cos(a), q * math.sin(a)))
    v = [(R + x + p[0], y + e * ln / 2, z + p[1]) for e in (-1, 1) for p in pts]; f = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    me = bpy.data.meshes.new("r"); me.from_pydata(v, [], f); o = bpy.data.objects.new("r", me); bpy.context.collection.objects.link(o)
    mo = o.modifiers.new("s", "SOLIDIFY"); mo.thickness = r * .15; mo.offset = 0; b = o.modifiers.new("b", "BEVEL"); b.width = .012; b.segments = 2; done(o, m)
N = 8; r = (W - .2) / N / 2
for lay in range(2):
    for i in range(N):
        for j, y in enumerate((-.4, .4)): roll(-(W - .2) / 2 + r + i * 2 * r, y, .24 + r + lay * 2 * r * .97, r * .97, .76, CL[(i + lay * 2 + j) % 5])
camera((0, -9.2, 6.0), (0, .22, .95), 50)
render(out)
