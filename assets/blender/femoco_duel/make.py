"""まん中に酵素の金属のかたまり（FeMoCo：鉄7・モリブデン1・硫黄9・炭素1）、左に量子コンピューター、右にAIチップ。ONLY=1 で金属のかたまりだけ"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
out, w, h, s = args(1500, 1000, 72); reset(w, h, s); studio(1.1, (0, 0, 1.6)); X = (math.pi / 2, 0, 0)
ONLY = os.environ.get("ONLY") == "1"
FE = mat("fe", (.62, .30, .17), 1, .2); MO = mat("mo", (.30, .52, .60), 1, .16); SU = mat("su", (.80, .58, .10), 0, .1, .1, coat=1); CA = mat("ca", (.05, .05, .06), 0, .15, coat=1)
GOLD = mat("gold", (.83, .60, .28), 1, .2)
def rod(a, b, r, m):
    a, b = Vector(a), Vector(b); d = b - a; cyl((a + b) / 2, r, d.length, m, 0, d.to_track_quat("Z", "Y").to_euler(), 32)
def cluster(c, k):
    P = lambda r, deg, z: (c[0] + k * r * math.cos(math.radians(deg)), c[1] + k * r * math.sin(math.radians(deg)), c[2] + k * z)
    A = [20, 140, 260]; at = {"T": (P(0, 0, 2.05), FE, .30), "M": (P(0, 0, -2.1), MO, .38), "C": (P(0, 0, 0), CA, .2)}
    for i, a in enumerate(A):
        at[f"u{i}"] = (P(.88, a, .78), FE, .30); at[f"d{i}"] = (P(.88, a, -.78), FE, .30)
        at[f"b{i}"] = (P(1.62, a, 0), SU, .27); at[f"su{i}"] = (P(1.12, a + 60, 1.62), SU, .27); at[f"sd{i}"] = (P(1.12, a + 60, -1.62), SU, .27)
    bonds = []
    for i in range(3):
        j = (i + 2) % 3
        bonds += [(f"u{i}", f"b{i}"), (f"d{i}", f"b{i}"), (f"u{i}", "C"), (f"d{i}", "C"), (f"su{i}", "T"), (f"sd{i}", "M"), (f"u{i}", f"su{i}"), (f"u{i}", f"su{j}"), (f"d{i}", f"sd{i}"), (f"d{i}", f"sd{j}")]
    for a, b in bonds: rod(at[a][0], at[b][0], .065 * k, STEEL())
    for p, m, r in at.values(): ball(p, r * k, m, 64)
def pedestal(x, r, z=.0):
    cyl((x, 0, z + .08), r, .16, BLACK(), .05); cyl((x, 0, z + .19), r * .88, .08, STEEL(), .025); cyl((x, 0, z + .24), r * .8, .03, DARKMETAL(), .008)
if ONLY:
    pedestal(0, 1.25); cyl((0, 0, .38), .09, .3, STEEL(), .01); cluster((0, 0, 2.0), .72); camera((0, -10, 2.6), (0, 0, 1.75), 72)
else:
    pedestal(0, 1.05); cyl((0, 0, .5), .07, .5, STEEL(), .01); cluster((0, -.2, 1.95), .60)
    # 量子コンピューター（つり下げ式の冷凍機）
    q = -2.75; box((q, .35, 3.62), (2.1, 1.3, .14), GUN(), .04)
    for e in (-1, 1): box((q + e * .95, .55, 1.8), (.12, .12, 3.6), GUN(), .03)
    box((q, .45, .08), (2.2, 1.4, .16), BLACK(), .05)
    Z = [3.4, 2.75, 2.15, 1.6, 1.12]; RR = [.80, .70, .60, .50, .40]
    for z, r in zip(Z, RR):
        cyl((q, 0, z), r, .07, GOLD, .015)
        for k in range(16): a = k * math.pi / 8; screw((q + r * .88 * math.cos(a), r * .88 * math.sin(a), z + .04), .025)
    for i in range(4):
        z1, z0, r = Z[i], Z[i + 1], RR[i + 1]
        for k in range(3): a = math.radians(30 + 120 * k); cyl((q + r * .8 * math.cos(a), r * .8 * math.sin(a), (z1 + z0) / 2), .035, z1 - z0, STEEL(), .005, v=24)
        for k in range(14):                                                     # 同軸ケーブル
            a = 2 * math.pi * k / 14 + .1; c_, s_ = math.cos(a), math.sin(a); m = z1 - z0
            tube([(q + r * .62 * c_, r * .62 * s_, z1), (q + r * (.62 + .2 * (k % 2)) * c_, r * .8 * s_, z1 - m * .4), (q + r * .55 * c_, r * .55 * s_, z1 - m * .65), (q + r * .55 * c_, r * .55 * s_, z0)], .014, COPPER() if k % 2 else STEEL())
    cyl((q, 0, .88), .25, .42, GOLD, .03); cyl((q, 0, .63), .2, .1, STEEL(), .02)
    # AIチップ
    p = 2.75; pedestal(p, 1.1); cyl((p, .1, .5), .1, .5, STEEL(), .01)
    zc = 1.85; box((p, 0, zc), (2.1, .12, 2.1), mat("pcb", (.03, .13, .11), 0, .3, coat=.6), .05); box((p, -.10, zc), (1.4, .1, 1.4), STEEL(), .04); box((p, -.17, zc), (1.0, .05, 1.0), BLACK(), .02)
    for k in range(16):
        t = -.9 + k * .12
        for a, b in ((t, 1.07), (t, -1.07), (1.07, t), (-1.07, t)): box((p + a, 0, zc + b), (.05, .06, .09) if abs(b) > 1 else (.09, .06, .05), GOLD, .008)
    for k in range(9):
        t = -.6 + k * .15
        for e in (-1, 1): box((p + t, -.08, zc + e * .84), (.07, .05, .05), COPPER(), .006); box((p + e * .84, -.08, zc + t), (.05, .05, .07), BLACK(), .006)
    f = bpy.data.fonts.load("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"); cu = bpy.data.curves.new("t", "FONT"); cu.body = "AI"; cu.font = f; cu.size = .62; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = .012
    o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o); o.location = (p, -.205, zc); o.rotation_euler = X; cu.materials.append(mat("txt", (.85, .87, .9), 1, .2))
    camera((0, -13.5, 3.2), (0, 0, 1.85), 60)
render(out)
