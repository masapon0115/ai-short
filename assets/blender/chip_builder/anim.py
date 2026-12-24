"""動く版：小さいAIが次のAIの心臓部を運んで組み立て、できたAIがさらに大きいAIを組み立てる"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _anim import *
out, w, h, s, N, a, b, st = aargs(); reset(w, h, s); crystal_world(); studio(.55, (0, 0, 1.2)); camera((0, -14, 5.6), (0, 0, 1.45), 50)
GOLD = mat("gold", (.95, .66, .26), 1, .08)
gbox((0, 0, .1), (9.6, 3.6, .2), ICE()); box((0, -1.83, .1), (9, .04, .08), COPPER(), .01)
def chip(x, k):
    old = set(bpy.data.objects); z = .36; A = 1.25 * k; gcyl((x, 0, z), A * .72, .3, ICE(), .06, 24); B = z + .15
    gbox((x, 0, B + .07), (A, A, .16), BLUE(), .05); box((x, 0, B + .2), (A * .62, A * .62, .16), CHROME(), .04); n = int(6 * k)
    for i in range(n):
        t = (i - (n - 1) / 2) * A * .84 / n
        for q in (-1, 1): box((x + t, q * A * .53, B + .05), (.06, A * .12, .05), GOLD, .01); box((x + q * A * .53, t, B + .05), (A * .12, .06, .05), GOLD, .01)
    for i in (-1, 1):
        for j in (-1, 1): box((x + i * A * .4, j * A * .4, B + .18), (.12, .09, .09), ICE(), .02)
    return B + .28, A * .46
xs = (-3.55, -.75, 2.85); ks = (.85, 1.3, 1.85); C = [chip(x, k) for x, k in zip(xs, ks)]
def gem_mat(i):                                      # 完成すると内側から光る
    m = HONEY().copy(); m.name = f"core{i}"; m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, .5, .1, 1); return m
G = [gbox((0, 0, 0), (C[i][1], C[i][1], .24), gem_mat(i), .07) for i in range(3)]
def rest(i): return Vector((xs[i], 0, C[i][0] + .12))
def stick(r, L, m): return cyl((0, 0, 0), r, L, m, .03)
class Arm:
    def __init__(s, x, k, L1, L2):
        y = 1.0; X = (math.pi / 2, 0, 0); s.k = k; s.A = Vector((x, y, .85)); s.L = (L1, L2); cyl((x, y, .35), .38 * k, .32, CHROME(), .05); cyl((x, y, .6), .28 * k, .3, ICE(), .06)
        s.j = [ball((0, 0, 0), r * k, CHROME()) for r in (.27, .25, .19)]; s.d = [cyl((0, 0, 0), r * k, .56 * k, m, .02, X) for r, m in ((.16, BLUE()), (.15, HONEY()), (.1, BLUE()))]
        s.s1, s.s2 = stick(.17 * k, L1, ICE()), stick(.13 * k, L2, ICE()); s.p = stick(.09 * k, .6, CHROME()); s.f = [box((0, 0, 0), (.05, .16, .34), CHROME(), .015) for _ in (0, 1)]; s.b = box((0, 0, 0), (1, .14, .07), CHROME(), .01)
        s.c = tube([(0, 0, i) for i in range(4)], .035, BLUE())
    def put(s, tip, gap):
        A = s.A; D = Vector(tip) + Vector((0, 0, .95)); d = D - A; r = min(d.length, sum(s.L) - .01); L1, L2 = s.L; u = d.normalized(); c = (L1 * L1 + r * r - L2 * L2) / (2 * r); hh = math.sqrt(max(0, L1 * L1 - c * c))
        up = (Vector((0, 0, 1)) - u * u.z).normalized(); E = A + u * c + up * hh
        for o, P in zip(s.j, (A, E, D)): o.location = P
        for o, P in zip(s.d, (A, E, D)): o.location = P
        for o, p, q in ((s.s1, A, E), (s.s2, E, D)): o.location = (p + q) / 2; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (q - p).to_track_quat("Z", "Y")
        s.p.location = D - Vector((0, 0, .32))
        for q, o in zip((-1, 1), s.f): o.location = Vector(tip) + Vector((q * gap, 0, .2))
        s.b.location = Vector(tip) + Vector((0, 0, .36)); s.b.scale = (2 * gap + .06, 1, 1)
        for bp, P in zip(s.c.data.splines[0].bezier_points, (A + Vector((-.25, 0, .1)), (A + E) / 2 + Vector((-.36, 0, .1)), E + Vector((-.05, 0, .36)), D + Vector((0, 0, .24)))): bp.co = P
arms = [Arm(-2.3, .85, 1.75, 1.75), Arm(.75, 1.1, 2.3, 2.3)]
def glow(i, v): G[i].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
def lerp(p, q, u): return p + (q - p) * u
def pose(i, t):
    """腕iの動き t:0→1。左のAIの上から部品を持ち上げ、右のAIに置いて、少し離れる"""
    src = rest(i) + Vector((.1, .1, .75)); dst = rest(i + 1); up = Vector((0, 0, 1.15)); g = C[i + 1][1] * .5 + .04
    if t < .2: return src, g, src
    if t < .75: u = ease((t - .2) / .55); p = lerp(src, dst + Vector((0, 0, .8)), u) + Vector((0, 0, .45 * math.sin(math.pi * u))); return p, g, p
    if t < .9: p = lerp(dst + Vector((0, 0, .8)), dst, ease((t - .75) / .15)); return p, g, p
    u = ease((t - .9) / .1); return dst + Vector((0, 0, .7 * u)), g + .08 * u, dst
def fn(t):
    T = t * 7.5; t1 = (T - .1) / 3.1; t2 = (T - 3.2) / 3.3; G[0].location = rest(0); glow(0, .16 + .10 * math.sin(T * 4))
    tip, g, gm = pose(0, min(1, max(0, t1))); arms[0].put(tip + Vector((0, 0, .04 * math.sin(T * 2) if t1 > 1 else 0)), g); k = ease((t1 - .0) / .18); G[1].location = gm; G[1].scale = (max(.01, k),) * 3
    glow(1, .0 if t1 < .9 else .22 * ease((t1 - .9) / .1) + .08 * math.sin((T - 3) * 4) * ease(t1 - .95))
    tip, g, gm = pose(1, min(1, max(0, t2))); arms[1].put(tip + Vector((0, 0, .05 * math.sin(T * 2) if t2 > 1 or t2 < 0 else 0)), g); k = ease(t2 / .18); G[2].location = gm; G[2].scale = (max(.01, k),) * 3
    glow(2, 0 if t2 < .9 else (.34 + .08 * math.sin(T * 4)) * ease((t2 - .9) / .1))
play(out, range(a, b, st), fn, N)
