"""人間とAIの「賢さメーター」と、その上のガラスの天井
blender -b --python make.py -- 出力.png [幅 高さ サンプル数]
環境変数: AI=AIの高さ(0〜1。1で天井にぶつかる) / HUM=人間の高さ / CEIL=天井の高さ倍率 / ONLY=1 でAIのメーターだけ
動く版: FR=AIの高さをカンマ区切り → 出力_00.png … を連番で描く
突き破る版: BREAK=割れてからの秒をカンマ区切り（マイナスはひびが広がる途中）。TOP=ピクセル で上に余白を足す"""
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
out, w, h, s = args(1500, 1000, 96); reset(w, h, s); E = os.environ.get
HUM = float(E("HUM", ".55")); CE = float(E("CEIL", "1")); FR = [float(v) for v in E("FR", E("AI", ".97")).split(",")]; ONLY = E("ONLY", "0") == "1"
ZT = 3.55 * CE; studio(1.1, (0, 0, 1.9)); softbox((2, -7, 5), (0, 0, 2.4), 3, 220)
sc = bpy.context.scene; sc.cycles.film_transparent_glass = False
WARM = mat("fluid", (.86, .30, .03), 0, .12, coat=1, emit=.06); SILV = mat("silv", (.55, .62, .70), .6, .22, coat=1)
GOLD = mat("goldpin", (.83, .60, .28), 1, .22); PCB = mat("pcb", (.03, .13, .11), 0, .3, coat=.6)
CEILG = mat("ceil", (.55, .80, .96), 0, .04, .72, 1.45, coat=1); EDGE = mat("edge", (.35, .75, 1), emit=1.6)
X0 = 0 if ONLY else 1.35; W = 2.5 if ONLY else 5.6
box((0, 0, -.12), (W, 1.9, .24), BLACK(), .1); box((0, 0, .01), (W - .3, 1.6, .03), DARKMETAL(), .01)
for x in (-1, 1):
    for y in (-.68, .68): screw((x * (W / 2 - .22), y, .04), .05)
def gauge(x, m):
    cyl((x, 0, .12), .60, .20, STEEL(), .05); cyl((x, 0, .26), .50, .10, GUN(), .03); torus((x, 0, .33), .47, .035, COPPER())
    for k in range(8): a = k * math.pi / 4 + .2; screw((x + .55 * math.cos(a), .55 * math.sin(a), .23), .03)
    for k in range(11):                                   # 目盛り
        z = .45 + k * .28 * CE; box((x + .60, -.05, z), (.20 if k % 5 == 0 else .11, .03, .022), STEEL(), .004)
    box((x + .71, -.03, .45 + 1.4 * CE), (.03, .03, 2.86 * CE), STEEL(), .006)
def liquid(x, top, m):
    rings = [torus((x, 0, .6 + .5 * k), .402, .012, STEEL()) for k in range(int((top - .7) / .5) + 1)]
    c = cyl((x, 0, .32 + (top - .32) / 2), .40, top - .32, m, .03); r = cyl((x, 0, top + .015), .42, .05, STEEL(), .015); return [c, r] + rings
def chip(x, z):                                          # 柱の先頭に立つAIチップ（正面向き）
    o = []; y = -.47; c = z - .30; X = (math.pi / 2, 0, 0)
    o.append(box((x, y, c), (.78, .07, .78), PCB, .02)); o.append(box((x, y - .05, c), (.52, .06, .52), STEEL(), .02)); o.append(box((x, y - .085, c), (.42, .02, .42), BLACK(), .01))
    for i in range(8):
        t = -.315 + i * .09
        for q in (-1, 1): o.append(box((x + t, y, c + q * .405), (.04, .045, .06), GOLD, .006)); o.append(box((x + q * .405, y, c + t), (.06, .045, .04), GOLD, .006))
    cu = bpy.data.curves.new("t", "FONT"); cu.body = "AI"; cu.size = .26; cu.extrude = .008; cu.align_x = cu.align_y = "CENTER"
    f = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(f); f.location = (x, y - .10, c); f.rotation_euler = X; cu.materials.append(mat("let", (.80, .83, .88), 1, .2)); o.append(f)
    return o
def human(x, z):                                          # 金色の人の駒
    cyl((x, 0, z + .05), .27, .08, GOLD, .03); prof = [(.22, .08), (.15, .2), (.115, .42), (.20, .60), (.10, .68)]
    v = []; f = []; N = 64
    for r, zz in prof: v += [(r * math.cos(2 * math.pi * j / N), r * math.sin(2 * math.pi * j / N), zz) for j in range(N)]
    for i in range(len(prof) - 1): f += [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for j in range(N)]
    me = bpy.data.meshes.new("p"); me.from_pydata(v, [], f); o = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(o); o.location = (x, 0, z); done(o, GOLD)
    m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 2; ball((x, 0, z + .82), .17, GOLD)
gauge(X0, WARM); zmax = ZT - .30
if not ONLY:
    gauge(-1.35, SILV); zh = .4 + HUM * (zmax - .4); liquid(-1.35, zh, SILV); human(-1.35, zh + .02)
# ガラスの天井：厚い板・金属の枠・支柱
cw = W - .5; BRK = [float(v) for v in E("BREAK", "").split(",") if v]
if not BRK: box((0, 0, ZT), (cw, 1.5, .16), CEILG, .03).visible_shadow = False
box((0, -.765, ZT), (cw + .06, .05, .13), STEEL(), .02); box((0, .765, ZT), (cw + .06, .05, .13), STEEL(), .02)
for q in (-1, 1):
    box((q * cw / 2, 0, ZT), (.05, 1.56, .13), STEEL(), .02)
    for y in (-.70, .70):
        cyl((q * (cw / 2 - .02), y, ZT / 2), .055, ZT, STEEL(), .01); cyl((q * (cw / 2 - .02), y, .08), .12, .10, GUN(), .02); cyl((q * (cw / 2 - .02), y, ZT + .13), .09, .08, COPPER(), .02)
if not BRK: box((0, -.795, ZT), (cw * .94, .012, .035), EDGE, .004)
camera((.6 if not ONLY else .5, -12.6, 5.9), (0, 0, 1.72), 68 if not ONLY else 74)
TOP = int(E("TOP", "0"))
if TOP: sc.render.resolution_y = h + TOP; sc.camera.data.sensor_fit = "HORIZONTAL"; sc.camera.data.shift_y = TOP / 2 / w
if BRK:                                                  # 板をぶつかった点のまわりで細かく割り、飛ばす
    random.seed(5); hx, hy = X0, -.05; P = []
    for k in range(26): a = random.uniform(0, 6.283); r = random.uniform(.08, .55); P.append((hx + r * math.cos(a), hy + r * math.sin(a)))
    for k in range(34): a = random.uniform(0, 6.283); r = random.uniform(.5, 1.5); P.append((hx + r * math.cos(a), hy + .7 * r * math.sin(a)))
    P += [(random.uniform(-cw / 2, cw / 2), random.uniform(-.75, .75)) for k in range(26)]; P = [q for q in P if abs(q[0]) < cw / 2 and abs(q[1]) < .75]
    def clip(poly, m, n):
        o = []
        for k in range(len(poly)):
            A, B = poly[k], poly[(k + 1) % len(poly)]; da = (A[0] - m[0]) * n[0] + (A[1] - m[1]) * n[1]; db = (B[0] - m[0]) * n[0] + (B[1] - m[1]) * n[1]
            if da <= 0: o.append(A)
            if da * db < 0: t = da / (da - db); o.append((A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t))
        return o
    SH = []; SHARD = mat('shard', (.70, .88, .98), 0, .02, .93, 1.45, coat=1)
    for q in P:
        poly = [(-cw / 2, -.75), (cw / 2, -.75), (cw / 2, .75), (-cw / 2, .75)]
        for r in P:
            if r is not q and poly: poly = clip(poly, ((q[0] + r[0]) / 2, (q[1] + r[1]) / 2), (r[0] - q[0], r[1] - q[1]))
        if len(poly) < 3: continue
        cx = sum(v[0] for v in poly) / len(poly); cy = sum(v[1] for v in poly) / len(poly); n = len(poly); v = [((x - cx) * .985, (y - cy) * .985, z) for z in (-.022, .022) for x, y in poly]
        f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
        me = bpy.data.meshes.new("s"); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new("s", me); bpy.context.collection.objects.link(o); me.materials.append(SHARD); o.visible_shadow = False
        d = math.hypot(cx - hx, cy - hy); a = math.atan2(cy - hy, cx - hx); k = math.exp(-d * .75)
        SH.append((o, cx, cy, d, (math.cos(a) * (1.0 + 2.2 * k) * random.uniform(.7, 1.2), math.sin(a) * (.8 + 1.4 * k) - .35, (1.2 + 5.6 * k) * random.uniform(.75, 1.15)), [random.uniform(-6, 6) for _ in range(3)], random.uniform(0, 1)))
    zc = .4 + .97 * (zmax - .4)
    for i, t in enumerate(BRK):
        u = min(1, max(0, t) / .55); z = zc + (.03 * (1 + t / .4) if t < 0 else .03 + 1.22 * (1 - (1 - u) ** 3)); L = liquid(X0, z, WARM) + chip(X0, z)
        for o, cx, cy, d, vel, w3, r in SH:
            tt = max(0, t - d * .07); fl = ZT - .10 - r * .05; tl = (vel[2] + math.sqrt(vel[2] ** 2 + 19.6 * fl)) / 9.8; lift = .05 * max(0, 1 + t / .4) * math.exp(-d * 2.2) if t < 0 else .05 * math.exp(-d * 2.2)
            o.location = (cx + vel[0] * tt, cy + vel[1] * tt, max(.10 + r * .05, ZT + lift + vel[2] * tt - 4.9 * tt * tt)); o.rotation_euler = [q * min(tt, tl) if t >= 0 else (r - .5) * .10 * max(0, 1 + t / .4) * math.exp(-d) for q in w3]
            if ZT + vel[2] * tt - 4.9 * tt * tt < -.6 and (abs(o.location.x) > W / 2 or abs(o.location.y) > .9): o.location.z = -50
        render(out if len(BRK) == 1 else out.replace(".png", f"_{i:02d}.png"))
        for o in L: bpy.data.objects.remove(o, do_unlink=True)
    sys.exit()
for i, a in enumerate(FR):
    z = .4 + a * (zmax - .4); L = liquid(X0, z, WARM) + chip(X0, z)
    render(out if len(FR) == 1 else out.replace(".png", f"_{i:02d}.png"))
    for o in L: bpy.data.objects.remove(o, do_unlink=True)
