"""AIチップを守るガラスの盾に、金属の文字（シンハラ文字など）が激突して砕け散る。AIの目が開いてニヤリと笑う
静止画: blender -b --python make.py -- 出力.png [幅 高さ サンプル数]   環境変数 T=秒（既定 .75。HIT=.20秒で当たり、BURST=.42秒で砕ける）
動く版: FRAMES=0:60:1 FPS=30 を付けると 出力_0000.png … を連番で描く
LETTERS=飛んでくる文字（結合のいらない文字だけ。既定 හලස）/ FONT=書体 / LABEL=チップの文字（既定 AI）"""
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
from mathutils import noise
out, W, H, S = args(1080, 1080, 64); reset(W, H, S); random.seed(11); V = Vector
sc = bpy.context.scene; sc.render.use_persistent_data = True; sc.cycles.film_transparent_glass = False; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 20
HIT = float(os.environ.get("HIT", ".20")); BURST = float(os.environ.get("BURST", ".42")); X = (math.pi / 2, 0, 0)
t0 = (0, 0, 0); softbox((-6, -8, 6), t0, 3, 900, (1, .96, .90), 5); softbox((7, -6, 2), t0, 1.2, 420, (.82, .90, 1), 7); softbox((0, -5, 9), t0, 6, 420, size_y=1.5); softbox((-5, 5, 5), t0, 2, 700, (.8, .88, 1), 6); softbox((5, 5, 4), t0, 2, 700, (.8, .88, 1), 6)
# ---- AIチップ ----
GOLD = mat("goldpin", (.83, .60, .28), 1, .2); PCB = mat("pcb", (.02, .10, .085), 0, .28, coat=.8, bump=.04); DIE = mat("die", (.010, .012, .018), .2, .16, coat=1); CAPM = mat("cap", (.42, .33, .22), 0, .35, coat=.4); LET = mat("let", (.62, .65, .70), 1, .22)
box((0, 0, 0), (5, .24, 5), PCB, .06); box((0, -.17, 0), (3.9, .2, 3.9), STEEL(), .07); box((0, -.27, 0), (3.6, .06, 3.6), GUN(), .03); box((0, -.30, 0), (3.44, .05, 3.44), DIE, .02)
for k in range(21):
    t = -2.2 + k * .22
    for q in (-1, 1): box((t, 0, q * 2.60), (.11, .15, .30), GOLD, .02); box((q * 2.60, 0, t), (.30, .15, .11), GOLD, .02)
for k in range(17):
    t = -1.76 + k * .22
    for q in (-1, 1): box((t, -.14, q * 2.18), (.12, .08, .19), CAPM if k % 3 else BLACK(), .015); box((q * 2.18, -.14, t), (.19, .08, .12), CAPM if k % 4 else BLACK(), .015)
for a in (-1, 1):
    for b in (-1, 1): screw((a * 1.84, -.27, b * 1.84), .05, X)
def text(body, size, m, ext, bev, font=None):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = body; cu.size = size; cu.extrude = ext; cu.bevel_depth = bev; cu.bevel_resolution = 4; cu.align_x = cu.align_y = "CENTER"
    if font: cu.font = bpy.data.fonts.load(font)
    o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o); cu.materials.append(m); o.rotation_euler = X; return o
o = text(os.environ.get("LABEL", "AI"), .52, LET, .008, 0); o.location = (0, -.335, 1.30)
GLOW = mat("glow", (1, .36, .03), 0, .3, emit=1); ES = GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
def plate(P):
    n = len(P); v = [(x, y, z) for y in (-.330, -.345) for x, z in P]; f = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    me = bpy.data.meshes.new("g"); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new("g", me); bpy.context.collection.objects.link(o); me.materials.append(GLOW); return o
def face(op, m):
    """op=目の開き(0〜1.2) m=ニヤリ(0〜1)"""
    D = []; N = 40; ES.default_value = .5 + .75 * min(1, op)
    for q in (-1, 1):
        w, h = .46, .035 + .47 * op
        up = [(q * .82 + (-1 + 2 * k / N) * w, .30 + q * (-1 + 2 * k / N) * .20 * m + (1 - m) * h * .55 * math.sqrt(max(0, 1 - (-1 + 2 * k / N) ** 2))) for k in range(N + 1)]
        dn = [(q * .82 + (1 - 2 * k / N) * w, .30 + q * (1 - 2 * k / N) * .20 * m - h * (.55 + .35 * m) * math.sqrt(max(0, 1 - (1 - 2 * k / N) ** 2))) for k in range(1, N)]
        D.append(plate(up + dn))
    hw = .45 + .72 * m; th = .05 + .30 * m; xs = [-hw + 2 * hw * k / N for k in range(N + 1)]; mid = lambda x: -.72 + m * (.24 * x * x + .14 * max(0, x) ** 1.6 - .05)
    D.append(plate([(x, mid(x) + .012) for x in xs] + [(x, mid(x) - th * max(0, 1 - (x / hw) ** 2) ** .8) for x in xs[::-1][1:-1]])); return D
# ---- ガラスの盾：盾の形を、当たった点のまわりほど細かく割る ----
YS = -2.0; HP = V((.25, -.15))
OUT = [V(p) for p in ((-2.35, 2.45), (2.35, 2.45), (2.42, .4), (2.15, -.9), (1.5, -1.95), (.7, -2.6), (0, -2.95), (-.7, -2.6), (-1.5, -1.95), (-2.15, -.9), (-2.42, .4))]
def clip(P, a, b):                                       # a に近い側だけ残す
    m = (a + b) / 2; n = b - a; R = []
    for k in range(len(P)):
        p, q = P[k], P[(k + 1) % len(P)]; dp, dq = (p - m).dot(n), (q - m).dot(n)
        if dp <= 0: R.append(p)
        if (dp < 0 < dq) or (dq < 0 < dp): R.append(p + (q - p) * (dp / (dp - dq)))
    return R
pts = []
for r, n in ((.10, 4), (.38, 8), (.80, 11), (1.35, 14), (2.0, 16), (2.75, 16)):
    for k in range(n):
        a = 2 * math.pi * (k + random.uniform(-.3, .3)) / n + r; p = HP + V((math.cos(a), math.sin(a))) * r * random.uniform(.86, 1.14)
        if abs(p.x) < 2.6 and -3.1 < p.y < 2.7: pts.append(p)
GL = mat("shieldglass", (.80, .92, .97), 0, .03, 1, 1.35); EDGE = mat("edge", (.62, .84, .92), 0, .08, .85, 1.45, coat=1, emit=.06); CRK = mat("crk", (.93, .98, 1), emit=1.6); shards = []; cracks = []
for i, a in enumerate(pts):
    P = OUT
    for j, b in enumerate(pts):
        if i != j and P: P = clip(P, a, b)
    if len(P) < 3: continue
    CELL = P
    for P in ([[CELL[0], CELL[k], CELL[k + 1]] for k in range(1, len(CELL) - 1)] if len(CELL) < 6 else [CELL[:len(CELL) // 2 + 1], CELL[len(CELL) // 2:] + CELL[:1]]):   # 鋭い破片にする
     C = sum(P, V((0, 0))) / len(P); n = len(P); I = [C + (p - C) * .99 for p in P]; J = [C + (p - C) * .965 for p in P]; th = .065
     vs = [(p.x - C.x, -th, p.y - C.y) for p in J] + [(p.x - C.x, -th * .5, p.y - C.y) for p in I] + [(p.x - C.x, th * .5, p.y - C.y) for p in I] + [(p.x - C.x, th, p.y - C.y) for p in J]
     fs = [tuple(range(n))[::-1], tuple(range(3 * n, 4 * n))] + [(r * n + k, r * n + (k + 1) % n, (r + 1) * n + (k + 1) % n, (r + 1) * n + k) for r in range(3) for k in range(n)]
     me = bpy.data.meshes.new("s"); me.from_pydata(vs, [], fs); me.materials.append(GL); me.materials.append(EDGE)
     for q in me.polygons: q.material_index = 1 if q.index > 1 else 0
     me.validate(); me.update(); o = bpy.data.objects.new("s", me); bpy.context.collection.objects.link(o); o.visible_shadow = False
     d = C - HP; r = d.length; shards.append((o, C, d.normalized() if r > .01 else V((0, 1)), r, V([random.gauss(0, 1) for _ in range(3)]), random.uniform(.7, 1.3)))
    for k in range(len(CELL)):                          # ひびの線
        p, q = CELL[k], CELL[(k + 1) % len(CELL)]; m = ((p + q) / 2 - HP).length
        cu = bpy.data.curves.new("k", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .012 / (1 + .5 * m); sp = cu.splines.new("POLY"); sp.points.add(1); sp.points[0].co = (p.x, YS - .12, p.y, 1); sp.points[1].co = (q.x, YS - .12, q.y, 1)
        e = bpy.data.objects.new("k", cu); bpy.context.collection.objects.link(e); cu.materials.append(CRK); e.visible_shadow = False; cracks.append((e, m))
vs = [(p.x, y, p.y) for y in (YS - .05, YS + .05) for p in OUT]; n = len(OUT); me = bpy.data.meshes.new("pane"); me.from_pydata(vs, [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]); me.materials.append(GL); pane = bpy.data.objects.new("pane", me); bpy.context.collection.objects.link(pane); pane.visible_shadow = False   # 割れる前の一枚ガラス
FR = mat("frame", (.62, .66, .72), 1, .16, bump=.06)     # 盾のふち（砕けると4つに割れて飛ぶ）
rim = []
for k in range(len(OUT)):
    p, q = OUT[k], OUT[(k + 1) % len(OUT)]; L = (q - p).length; c = (p + q) / 2
    o = box((c.x, YS, c.y), (L + .16, .34, .20), FR, .05, (0, -math.atan2(q.y - p.y, q.x - p.x), 0)); rim.append((o, c, o.rotation_euler.copy(), V([random.gauss(0, 1) for _ in range(3)])))
# ---- 飛んでくる文字 ----
CH = mat("chrome", (.80, .55, .24), 1, .14, bump=.05); F = os.environ.get("FONT", "/usr/share/fonts/truetype/noto/NotoSansSinhala-Bold.ttf"); LT = []
for ch, p0, p1, sz, dl in zip(os.environ.get("LETTERS", "හලස"), ((1.9, -11.2, -1.7), (-4.2, -10, 2.6), (4.6, -9.5, 3.0)), ((.25, YS - .35, -.15), (-1.35, YS - .3, 1.15), (1.45, YS - .3, 1.2)), (2.5, 1.5, 1.5), (0, .06, .10)):
    o = text(ch, sz, CH, .16 * sz / 2, .03, F); LT.append((o, V(p0), V(p1), dl, V([random.gauss(0, .5) for _ in range(3)])))
def pose(t):
    for o in pose.D: bpy.data.objects.remove(o, do_unlink=True)
    u = t - BURST; op = .0 if u < 0 else min(1.25, u / .07 * 1.25) if u < .3 else 1.25 - .25 * min(1, (u - .3) / .3); m = max(0, min(1, (u - .55) / .45)); m = m * m * (3 - 2 * m); pose.D = face(op, m)
    pane.hide_render = u > 0
    for o, C, d, r, ax, sp in shards:
        o.hide_render = u <= 0
        if u <= 0: o.location = (C.x, YS + (.05 * max(0, 1 - r) if t > HIT else 0), C.y); o.rotation_euler = (0, 0, 0) if t < HIT else tuple(ax * .03 * max(0, 1 - r / 2.5))
        else:
            k = 1 - math.exp(-u * 3.2); v = sp / (.55 + .35 * r); o.location = (C.x + d.x * k * (1.5 + 1.1 * sp), YS - k * 4.0 * v - .25 * u, C.y + d.y * k * (1.5 + 1.1 * sp) - .25 * u * u); o.rotation_euler = tuple(ax * (k * 1.7 + .12 * u))
    for e, m_ in cracks: e.hide_render = u > 0 or m_ > (.55 if t < HIT else 1.2 + 13 * (t - HIT))
    for o, c, r0, ax in rim:
        k = max(0, 1 - math.exp(-max(0, u) * 2.6)); o.location = (c.x * (1 + 1.35 * k), YS - 1.2 * k, c.y * (1 + 1.35 * k) - .2 * max(0, u) ** 2); o.rotation_euler = (r0[0] + ax.x * k, r0[1] + ax.y * k, r0[2] + ax.z * k)
    for o, p0, p1, dl, ax in LT:
        q = min(1, max(0, (t - dl) / HIT)); o.location = p0.lerp(p1, q * q * .6 + q * .4); w = 1 - q
        if u > 0: k = 1 - math.exp(-u * 3); s = 1 if p1.x > 0 else -1; o.location = p1 + V((s * (4.6 if p1.z > 0 else 2.3) * k, -1.6 * k, (2.0 if p1.z > 0 else -3.9) * k - .3 * u * u))
        o.rotation_euler = (X[0] - .30 + ax.x * w + ax.y * max(0, u) * .5, ax.y * w * .7, (.32 if p1.x < 1 else -.32) + ax.z * w + ax.x * max(0, u) * .5)
    sh = .10 * math.exp(-max(0, t - BURST) * 9) * (t > BURST) + .05 * (HIT < t < BURST); cam.location = (random.uniform(-sh, sh), -13.5 - .0 * t, .5 + random.uniform(-sh, sh))
pose.D = []; cam = camera((0, -13.5, .5), (0, 0, -.1), 66)
if os.environ.get("FRAMES"):
    a, b, s = map(int, os.environ["FRAMES"].split(":")); fps = float(os.environ.get("FPS", 30))
    for i in range(a, b, s): random.seed(i); pose(i / fps); render(out[:-4] + f"_{i:04d}.png")
else: pose(float(os.environ.get("T", ".75"))); render(out)
