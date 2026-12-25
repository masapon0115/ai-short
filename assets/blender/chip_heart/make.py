"""心臓のように脈打つAIチップと、砕け散るガラスのシールド（動く版つき）
静止画: blender -b --python make.py -- 出力.png [幅 高さ サンプル数]   環境変数 T=秒（既定 3.05。2.75秒で割れる）
動く版: FRAMES=開始:終わり:刻み FPS=20 を付けると 出力_0000.png … を連番で描く。SHIELD=0 でシールドなし
BURST=割れる秒 / BEATS=鼓動の秒をカンマ区切り（最初の3拍でひびが伸びる。CRACKT で指定も可）/ NOCRACK=1 でひびなし（逆再生でシールドが組み上がる）
ASM=秒 を付けると、散らばった破片が集まってその秒にシールドが完成する
ANG=縦,傾き,横（度）/ NUM=表面の文字（既定 8）"""
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
from mathutils import Matrix, Euler, noise
import bmesh
out, W, H, S = args(1080, 1400, 96); reset(W, H, S); random.seed(8); V = Vector
sc = bpy.context.scene; sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "High Contrast"; sc.render.use_persistent_data = True
sc.cycles.film_transparent_glass = False; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 24
bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.10, .14, .22, 1); bg.inputs[1].default_value = .4
_f = lambda k, d: tuple(map(float, os.environ.get(k, d).split(",")))
BURST = _f("BURST", "2.75")[0]; BEATS = _f("BEATS", ".30,1.15,1.95,2.62,3.45,4.3"); CT = _f("CRACKT", ",".join(map(str, BEATS[1:4]))); ANG = _f("ANG", "-20,5,-26"); ASM = _f("ASM", "0")[0]
def g(x): return 0 if x <= 0 else x / .085 * math.exp(1 - x / .085)
def pulse(t): return sum((.62 + .16 * min(i, 3)) * (g(t - b) + .5 * g(t - b - .24)) for i, b in enumerate(BEATS)) + .10 + .10 * min(1, t / BURST) + .16 * (t > BURST)

SUB = mat("sub", (.012, .022, .040), .1, .28, coat=.8, bump=.05); TILE = mat("tile", (.022, .025, .034), .25, .22, coat=.7, bump=.05)
FRAME = mat("fr", (.30, .33, .38), 1, .20, bump=.12); GOLD = mat("goldc", (.95, .60, .22), 1, .16); CAPM = mat("cap", (.30, .22, .15), .1, .4, coat=.4)
HOT = mat("hot", (1, .20, .03), emit=6); VEIN = mat("vein", (1, .30, .05), emit=3); NUM = mat("num", (.50, .53, .58), 1, .20, bump=.08)
nt = HOT.node_tree; no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 3.2; no.inputs["Detail"].default_value = 5; cr = nt.nodes.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].position = .36; cr.color_ramp.elements[0].color = (.35, .012, .0, 1); cr.color_ramp.elements[1].position = .66; cr.color_ramp.elements[1].color = (1, .42, .09, 1)
nt.links.new(no.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], nt.nodes["Principled BSDF"].inputs["Emission Color"])
E_HOT = nt.nodes["Principled BSDF"].inputs["Emission Strength"]; E_VEIN = VEIN.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]

root = bpy.data.objects.new("root", None); bpy.context.collection.objects.link(root); keep = []
def add(o, p=root): o.parent = p; keep.append(o); return o
def line(pts, r, m):
    cu = bpy.data.curves.new("l", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 2
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for a, p in zip(sp.points, pts): a.co = (*p, 1)
    o = bpy.data.objects.new("l", cu); bpy.context.collection.objects.link(o); cu.materials.append(m); return add(o)
# ---- 基板（正面は -Y） ----
add(box((0, .22, 0), (5.0, .26, 5.0), SUB, .10)); add(box((0, .42, 0), (4.6, .2, 4.6), FRAME, .06))
for i in range(19):
    a = (i - 9) * .25
    for q in (1, -1): add(box((a, .20, q * 2.60), (.13, .16, .34), GOLD, .02)); add(box((q * 2.60, .20, a), (.34, .16, .13), GOLD, .02))
for (w, d, x, z) in ((3.5, .24, 0, 1.63), (3.5, .24, 0, -1.63), (.24, 3.5, 1.63, 0), (.24, 3.5, -1.63, 0)): add(box((x, -.02, z), (w, .30, d), FRAME, .05))   # 金属の枠
for x in (1, -1):
    for z in (1, -1): add(cyl((x * 1.63, -.19, z * 1.63), .12, .08, NUM, .015, (math.pi / 2, 0, 0), 32)); add(cyl((x * 1.63, -.235, z * 1.63), .06, .03, BLACK(), 0, (math.pi / 2, 0, 0), 6)); add(cyl((x * 2.28, .06, z * 2.28), .10, .06, GOLD, .01, (math.pi / 2, 0, 0), 32))
for i in range(44):                                                  # 小さな部品
    k = i % 4; u = random.uniform(-1.95, 1.95); v = random.choice((1.93, 2.12, 2.28)); x, z = ((u, v), (u, -v), (v, u), (-v, u))[k]
    s = (.15, .10, .08) if k < 2 else (.08, .10, .15); add(box((x, .05, z), s, CAPM if i % 3 else BLACK(), .012))
    for q in (1, -1): add(box((x + (q * .07 if k < 2 else 0), .05, z + (0 if k < 2 else q * .07)), (.03, .105, .085) if k < 2 else (.085, .105, .03), FRAME, .005))
for i in range(15):                                                  # 血管のような配線
    a = (i - 7) * .215; b = a * 1.12
    for k in range(4):
        P = [(a, 1.74), (a, 1.84 + .012 * abs(i - 7)), (b, 1.98 + .012 * abs(i - 7)), (b, 2.46)]
        line([((x, .075, z), (z, .075, -x), (-x, .075, -z), (-z, .075, x))[k] for x, z in P], .013 if i % 2 else .02, VEIN if i % 2 == 0 else GOLD)
# ---- 心臓部：小さな装甲が並び、すき間から光がもれる ----
N = 7; R = 1.50; tiles = []
def dome(x, z, A):
    r2 = (max(abs(x), abs(z)) * .55 + math.hypot(x, z) * .45) / R; h = math.cos(math.pi / 2 * min(1, r2)) ** 1.25; return A * 1.05 * h, 1 + .12 * A * h
for i in range(N):
    for j in range(N):
        x = (i - (N - 1) / 2) * 2 * R / N; z = (j - (N - 1) / 2) * 2 * R / N; o = add(box((0, 0, 0), (2 * R / N * .965, .22, 2 * R / N * .965), TILE, .035)); tiles.append((o, x, z, random.uniform(-1, 1)))
bpy.ops.mesh.primitive_grid_add(x_subdivisions=48, y_subdivisions=48, size=2 * R); core = add(bpy.context.object); done(core, HOT); base = [v.co.copy() for v in core.data.vertices]
f = bpy.data.fonts.load("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"); c = bpy.data.curves.new("t", "FONT"); c.body = os.environ.get("NUM", "8"); c.font = f; c.size = 2.9; c.extrude = .05; c.bevel_depth = .025; c.bevel_resolution = 3; c.align_x = "CENTER"; c.align_y = "CENTER"
num = bpy.data.objects.new("n", c); bpy.context.collection.objects.link(num); c.materials.append(NUM); add(num); num.rotation_euler = (math.pi / 2, 0, 0)
hl = bpy.data.lights.new("h", "POINT"); hl.color = (1, .32, .08); hl.shadow_soft_size = .5; ho = bpy.data.objects.new("h", hl); bpy.context.collection.objects.link(ho); add(ho); ho.location = (0, -2.3, 0)
# ---- シールド：多面体のガラス ----
gm = bpy.data.materials.new("shield"); gm.use_nodes = True; n = gm.node_tree.nodes; L = gm.node_tree.links.new; n.clear()
o_ = n.new("ShaderNodeOutputMaterial"); mx = n.new("ShaderNodeMixShader"); tr = n.new("ShaderNodeBsdfTransparent"); gl = n.new("ShaderNodeBsdfGlossy"); lw = n.new("ShaderNodeLayerWeight"); mr = n.new("ShaderNodeMapRange")
tr.inputs[0].default_value = (.95, .98, 1, 1); gl.inputs[0].default_value = (.42, .52, .62, 1); gl.inputs[1].default_value = .09; lw.inputs[0].default_value = .30
mr.inputs["To Min"].default_value = .035; mr.inputs["To Max"].default_value = .62; L(lw.outputs["Facing"], mr.inputs[0]); L(mr.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(gl.outputs[0], mx.inputs[2]); L(mx.outputs[0], o_.inputs[0])
EDGE = mat("edge", (.42, .74, 1), emit=1.1); CRACK = mat("crack", (1, .50, .16), emit=5); shards = []
if os.environ.get("SHIELD") != "0":
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=4.05)
    for v in bm.verts: v.co = (v.co + V(noise.noise_vector(v.co * 1.7)) * .42).normalized() * 4.05
    hit = V((.35, -1, .25)).normalized()
    for fc in bm.faces:
        P = [v.co.copy() for v in fc.verts]; C = sum(P, V()) / 3; nn = C.normalized(); near = max(0, nn.dot(hit)); cracked = random.random() < near ** 1.6 * 1.05
        sub = [P]
        if near > .55: M = [(P[k] + P[(k + 1) % 3]) / 2 + V(noise.noise_vector(P[k] * 5)) * .12 for k in range(3)]; sub = [[P[0], M[0], M[2]], [M[0], P[1], M[1]], [M[2], M[1], P[2]], M]
        for q, tri in enumerate(sub):
            C = sum(tri, V()) / 3; I = [p.lerp(C, .006) for p in tri]; e = [p.lerp(C, .02 + .022 / max(.2, (p - C).length)) for p in tri]
            vs = [p - C for p in I] + [p - C for p in e] + [p - C - nn * .07 for p in I]
            me = bpy.data.meshes.new("s"); me.from_pydata([tuple(v) for v in vs], [], [(3, 4, 5)] + [(k, (k + 1) % 3, 3 + (k + 1) % 3, 3 + k) for k in range(3)] + [(8, 7, 6)] + [(k, 6 + k, 6 + (k + 1) % 3, (k + 1) % 3) for k in range(3)])
            for m in (gm, EDGE, CRACK): me.materials.append(m)
            o = bpy.data.objects.new("s", me); bpy.context.collection.objects.link(o); o.visible_shadow = False
            d = (nn + V([random.gauss(0, .22) for _ in range(3)])).normalized()
            shards.append((o, C, nn, d, random.uniform(.6, 1.35) * (1 + .5 * near), V([random.gauss(0, 1) for _ in range(3)]), cracked, 1.15 + (1 - near) * 1.7 + random.uniform(-.1, .1)))
# ひび：当たった点からギザギザに走る線（鼓動のたびに伸びる）
cracks = []; hv = V((-.18, -1, .10)).normalized(); ux = hv.cross(V((0, 0, 1))).normalized(); uz = ux.cross(hv)
def sph(a, q): return (hv * math.cos(q) + (ux * math.cos(a) + uz * math.sin(a)) * math.sin(q)) * 4.07
def crack(a, q0, q1, stage, w):
    pts = []; q = q0
    while q < q1: pts.append(sph(a, q)); q += random.uniform(.045, .10); a += random.gauss(0, .16) * min(1, .22 / max(q, .1))
    if len(pts) < 3: return a
    cu = bpy.data.curves.new("k", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = w; cu.bevel_resolution = 1; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for k, (b_, p_) in enumerate(zip(sp.points, pts)): b_.co = (*p_, 1); b_.radius = 1.15 - k / len(pts)
    o = bpy.data.objects.new("k", cu); bpy.context.collection.objects.link(o); cu.materials.append(CRK); o.visible_shadow = False; cracks.append((cu, o, stage)); return a
CRK = mat("crk", (.80, .92, 1), emit=2.6)
if shards:
    for k in range(13):
        a = 2 * math.pi * k / 13 + random.uniform(-.15, .15); st = k % 3; e = crack(a, .02, random.uniform(.45, .7) + .28 * (st == 0), st, .015)
        for _ in range(3): crack(a + random.uniform(-.5, .5), random.uniform(.18, .5), random.uniform(.5, 1.05), min(2, st + 1), .008)
    for q in (.13, .27, .43):
        for k in range(9):
            if random.random() < .7: a = 2 * math.pi * k / 9; cu_ = [sph(a + .7 * m / 4, q + random.uniform(-.025, .025)) for m in range(5)]; line(cu_, .007, CRK); o = keep.pop(); o.parent = None; o.visible_shadow = False; cracks.append((o.data, o, 1 if q < .2 else 2))
bpy.context.view_layer.update(); NS = 1.7 / max(num.dimensions)

def pose(t):
    A = pulse(t); E_HOT.default_value = 1.6 + 6 * A; E_VEIN.default_value = .3 + 5 * A; hl.energy = 2 + 14 * A
    for o, x, z, r in tiles:
        d, s = dome(x, z, A); e = .02; dx = (dome(x + e, z, A)[0] - dome(x - e, z, A)[0]) / (2 * e); dz = (dome(x, z + e, A)[0] - dome(x, z - e, A)[0]) / (2 * e)
        o.location = (x * (s + .06 * A), -.10 - d - .05 * A * (1 + r), z * (s + .06 * A)); o.rotation_euler = (-math.atan(dz) * .8 + r * .05 * A, 0, math.atan(dx) * .8)
    for v, b in zip(core.data.vertices, base): d, s = dome(b.x, b.y, A); v.co = (b.x * s, -.02 - d * .97, b.y * s)
    core.data.update(); num.location = (0, -.30 - dome(0, 0, A)[0] - .10 * A, 0); num.scale = (NS * (1 + .14 * A),) * 3
    k = 1 + .045 * A; root.scale = (k, k, k); root.rotation_euler = (math.radians(ANG[0]), math.radians(ANG[1]), math.radians(ANG[2] + 2.2 * t)); root.location = (random.uniform(-1, 1) * .03 * (BURST < t < BURST + .3), 0, 0)
    for o, C, nn, d, sp, ax, cr_, tc in shards:
        u = (ASM - t) * .6 if ASM else t - BURST; m = o.data
        idx = 1 if u > 0 else 0
        for p in list(m.polygons)[1:4]: p.material_index = idx
        if u <= 0: o.scale = (1,) * 3; o.location = C + nn * (.03 * A + (.035 + .05 * A if cr_ and t > tc else 0)); o.rotation_euler = tuple(ax * (.035 if cr_ and t > tc else 0))
        else:
            q = 5.2 * (1 - math.exp(-u * 1.5)) * sp; o.location = C + d * q + V((0, 0, -.5 * u * u)); o.rotation_euler = tuple(ax * (1 - math.exp(-u * 1.3)) * 2.6); o.scale = (.93,) * 3
    for cu, o, st in cracks:
        k = max(0, min(1, (t - (CT[st] - .02)) / .16)); cu.bevel_factor_end = k; o.hide_render = k <= 0 or t > BURST or bool(ASM) or bool(os.environ.get('NOCRACK')); o.location = -hv * 0
    bpy.context.view_layer.update()

t0 = (0, 0, 0); softbox((-6, -6, 6), t0, 2.4, 760, (1, .96, .90), 5); softbox((7, -4, 1), t0, 1, 260, (.60, .78, 1), 7); softbox((-4, 6, 5), t0, 1.5, 900, (.42, .64, 1), 7); softbox((5, 6, 4), t0, 1.5, 900, (.42, .64, 1), 7); softbox((0, -5, 9), t0, 5, 300, (1, 1, 1), 1.5)
camera((0, -15.5, 1.2), (0, 0, 0), 50)
if os.environ.get("FRAMES"):
    a, b, s = map(int, os.environ["FRAMES"].split(":")); fps = float(os.environ.get("FPS", 20))
    for i in range(a, b, s): pose(i / fps); render(out[:-4] + f"_{i:04d}.png")
else: pose(float(os.environ.get("T", 3.05))); render(out)
