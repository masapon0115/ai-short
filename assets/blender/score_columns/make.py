"""点数くらべ：目盛り付きガラス管2本。中の棒の高さ＝点数（0〜100の正しい比率）。A,B を変えれば使い回せる"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
A, B = float(os.environ.get("A", 65)), float(os.environ.get("B", 61))   # 点数。SWAP=1 で色を入れかえる
out, w, h, s = args(); reset(w, h, s); studio(1.0, (0, 0, 1.6))
H = 3.4                                              # 100点の高さ
box((0, 0, -.14), (6.4, 2.3, .28), BLACK(), .1)
box((0, 0, .012), (6.0, 1.95, .03), DARKMETAL(), .012)
for x in (-3.0, 3.0):
    for y in (-.95, .95): screw((x * .96, y * .9, .04), .05)
MA, MB = AMBER(), mat("silver", (.50, .60, .70), 1, .2, bump=.08, scale=(1, 1, 10))
if os.environ.get("SWAP"): MA, MB = MB, MA
for x, v, m in ((-1.45, A, MA), (1.45, B, MB)):
    z0 = .34
    cyl((x, 0, .13), .82, .22, STEEL(), .04); cyl((x, 0, .28), .68, .12, GUN(), .03)
    for k in range(8):
        t = k * math.pi / 4 + .2; screw((x + .74 * math.cos(t), .74 * math.sin(t), .25), .035)
    cyl((x, 0, z0 + H * v / 200), .40, H * v / 100, m, .05)          # 点数の棒
    torus((x, 0, z0 + H * v / 100), .40, .022, STEEL())
    g = cyl((x, 0, z0 + H / 2), .56, H, GLASS(), 0)                    # 外のガラス管
    bpy.context.view_layer.objects.active = g
    import bmesh; bm = bmesh.new(); bm.from_mesh(g.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.normal.z) > .9], context="FACES_ONLY"); bm.to_mesh(g.data); bm.free()
    sd = g.modifiers.new("s", "SOLIDIFY"); sd.thickness = .04
    for k in range(1, 10):                                             # 10点ごとの目盛り
        z = z0 + H * k / 10; big = k == 5
        box((x + .60, -.06, z), (.05, .035, .03 if big else .018), STEEL(), .004)
        box((x + .69, -.06, z), (.20 if big else .12, .035, .022), STEEL(), .004)
    box((x + .80, -.03, z0 + H / 2), (.045, .05, H), GUN(), .01)
    cyl((x, 0, z0 + H + .05), .64, .12, STEEL(), .03); cyl((x, 0, z0 + H + .14), .40, .08, GUN(), .02)
    torus((x, 0, z0 + H - .03), .58, .03, RUBBER()); torus((x, 0, z0 + .04), .58, .03, RUBBER())
    tube([(x, .5, .2), (x, .9, .12), (x * .6, .98, .08), (0, .95, .07)], .035, RUBBER())
camera((0, -12.8, 3.7), (0, 0, 1.86), 68)
render(out)
