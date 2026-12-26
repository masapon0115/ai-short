"""だれが上限を決める？ まん中に上限のつまみ、まわりに会社のビル・議会の建物・市民の駒
blender -b --python make.py -- 出力.png [幅 高さ サンプル数]   環境変数 ANG=つまみの針の角度(度)"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
out, w, h, s = args(1500, 1000, 96); reset(w, h, s); studio(1.1, (0, 0, 1.2)); softbox((0, -7, 5), (0, 0, 1), 4, 200)
A = math.radians(float(os.environ.get("ANG", "0"))); X = (math.pi / 2, 0, 0)
GOLD = mat("goldpin", (.83, .60, .28), 1, .22); MARB = mat("marb", (.80, .79, .75), 0, .22, coat=.8); WIN = mat("win", (.10, .28, .42), .3, .06, coat=1); LIT = mat("lit", (1, .78, .42), emit=.9)
WARM = mat("warm", (.86, .30, .03), 0, .12, coat=1, emit=.2)
box((0, .1, -.12), (6.6, 3.2, .24), BLACK(), .1); box((0, .1, .01), (6.3, 2.9, .03), DARKMETAL(), .01)
for x in (-3.05, 3.05):
    for y in (-1.25, 1.45): screw((x, y, .04), .055)
def ped(x, y, r=.86): cyl((x, y, .13), r, .22, STEEL(), .05); cyl((x, y, .27), r * .9, .07, GUN(), .02); torus((x, y, .24), r * .96, .02, COPPER())
ped(-2.12, .45); ped(0, .85, 1.0); ped(2.12, .45)
# 会社のビル（窓の明かりつき）
x, y = -2.12, .45
box((x, y, 1.35), (.86, .72, 2.1), WIN, .03); box((x + .30, y - .12, .95), (.62, .72, 1.3), GUN(), .03); box((x, y, 2.43), (.92, .78, .08), STEEL(), .02); cyl((x - .2, y, 2.68), .02, .45, STEEL(), 0); box((x + .15, y, 2.55), (.3, .3, .16), GUN(), .02)
for i in range(4):
    for k in range(9):
        if (i * 5 + k * 3) % 4: box((x - .31 + i * .205, y - .365, .55 + k * .215), (.13, .02, .12), LIT if (i * 7 + k * 5) % 3 else WIN, .004)
for k in range(10): box((x, y - .37, .44 + k * .215), (.86, .02, .025), STEEL(), .003)
# 議会の建物（円柱とドーム）
x, y = 0, .85
box((x, y, .40), (1.62, .95, .18), MARB, .02); box((x, y, .52), (1.50, .86, .08), MARB, .01); box((x, y + .1, .88), (1.36, .6, .66), MARB, .01)
for k in range(8): cyl((x - .63 + k * .18, y - .34, .87), .045, .62, MARB, .005, v=32)
box((x, y - .02, 1.24), (1.52, .88, .10), MARB, .015); cyl((x, y, 1.36), .50, .16, MARB, .02)
for k in range(16): a = k * math.pi / 8; cyl((x + .40 * math.cos(a), y + .40 * math.sin(a), 1.62), .028, .36, MARB, .003, v=24)
cyl((x, y, 1.62), .32, .36, MARB, .01); cyl((x, y, 1.83), .47, .06, MARB, .015); o = ball((x, y, 1.85), .42, MARB, 64); o.scale = (1, 1, 1.12)
for k in range(12): a = k * math.pi / 6; tube([(x + .425 * math.cos(a) * math.cos(b), y + .425 * math.sin(a) * math.cos(b), 1.85 + .476 * math.sin(b)) for b in (0, .4, .8, 1.2, 1.45)], .012, MARB)
cyl((x, y, 2.40), .09, .20, MARB, .01); cyl((x, y, 2.56), .03, .16, GOLD, .005); ball((x, y, 2.67), .05, GOLD, 24)
# 市民の駒
def pawn(x, y, k, m):
    z = .30; cyl((x, y, z + .04 * k), .27 * k, .08 * k, m, .03 * k); prof = [(.22, .08), (.15, .2), (.115, .42), (.20, .60), (.10, .68)]; v = []; f = []; N = 64
    for r, zz in prof: v += [(r * k * math.cos(2 * math.pi * j / N), r * k * math.sin(2 * math.pi * j / N), zz * k) for j in range(N)]
    for i in range(4): f += [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for j in range(N)]
    me = bpy.data.meshes.new("p"); me.from_pydata(v, [], f); o = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(o); o.location = (x, y, z); done(o, m)
    q = o.modifiers.new("s", "SUBSURF"); q.levels = q.render_levels = 2; ball((x, y, z + .82 * k), .17 * k, m)
for dx, dy, k in ((-.40, .28, 1.45), (.42, .30, 1.45), (0, .02, 1.75), (-.48, -.32, 1.2), (.48, -.32, 1.2)): pawn(2.12 + dx, .45 + dy, k, GOLD)
# 上限のつまみ（手前の操作盤）
T = math.radians(62); p = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(p); p.location = (0, -.95, .52); p.rotation_euler = (T, 0, 0); Q = []
Q.append(box((0, 0, 0), (2.5, .98, .20), GUN(), .06)); Q.append(box((0, 0, .105), (2.34, .84, .02), BLACK(), .01)); Q.append(cyl((0, 0, .17), .36, .16, STEEL(), .04)); Q.append(cyl((0, 0, .27), .29, .10, GUN(), .03))
Q.append(box((.13 * math.sin(A), .13 * math.cos(A), .33), (.05, .26, .03), WARM, .01, (0, 0, -A)))
for k in range(13):
    a = math.radians(-120 + k * 20); Q.append(box((.43 * math.sin(a), .43 * math.cos(a), .125), (.022, .07, .02), WARM if k > 8 else STEEL(), .003, (0, 0, -a)))
for q in (-1, 1):
    for z in (-.3, 0, .3): Q.append(cyl((q * .95, z, .13), .07, .05, LIT if z == 0 else STEEL(), .015))
for a in Q: a.parent = p
for q in (-1, 1): box((q * 1.0, -.80, .24), (.14, .5, .44), STEEL(), .03)
camera((.3, -13.0, 4.0), (0, 0, 1.18), 62)
render(out)
