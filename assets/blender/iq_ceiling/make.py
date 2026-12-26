"""人間とAIの「賢さメーター」と、その上のガラスの天井
blender -b --python make.py -- 出力.png [幅 高さ サンプル数]
環境変数: AI=AIの高さ(0〜1。1で天井にぶつかる) / HUM=人間の高さ / CEIL=天井の高さ倍率 / ONLY=1 でAIのメーターだけ
動く版: FR=AIの高さをカンマ区切り → 出力_00.png … を連番で描く"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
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
cw = W - .5
box((0, 0, ZT), (cw, 1.5, .16), CEILG, .03).visible_shadow = False
box((0, -.765, ZT), (cw + .06, .05, .13), STEEL(), .02); box((0, .765, ZT), (cw + .06, .05, .13), STEEL(), .02)
for q in (-1, 1):
    box((q * cw / 2, 0, ZT), (.05, 1.56, .13), STEEL(), .02)
    for y in (-.70, .70):
        cyl((q * (cw / 2 - .02), y, ZT / 2), .055, ZT, STEEL(), .01); cyl((q * (cw / 2 - .02), y, .08), .12, .10, GUN(), .02); cyl((q * (cw / 2 - .02), y, ZT + .13), .09, .08, COPPER(), .02)
box((0, -.795, ZT), (cw * .94, .012, .035), EDGE, .004)
camera((.6 if not ONLY else .5, -12.6, 5.9), (0, 0, 1.72), 68 if not ONLY else 74)
for i, a in enumerate(FR):
    z = .4 + a * (zmax - .4); L = liquid(X0, z, WARM) + chip(X0, z)
    render(out if len(FR) == 1 else out.replace(".png", f"_{i:02d}.png"))
    for o in L: bpy.data.objects.remove(o, do_unlink=True)
