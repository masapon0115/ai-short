"""大写しのAIチップ。黒い表面に、光る目と口がニヤリと浮かび上がる
blender -b --python make.py -- 出力.png [幅 高さ サンプル数]
環境変数: G=表情の出かた(0〜1。既定1) / GS=カンマ区切りで連番 / LABEL=上に出す文字(既定 AGI) / MOOD=smile でニコニコ顔"""
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
out, w, h, s = args(1200, 1200, 96); reset(w, h, s); random.seed(3); bpy.context.scene.cycles.film_transparent_glass = False
softbox((-5, -7, 5), (0, 0, 0), 3, 420, (1, .97, .92), 5); softbox((6, -4, 2), (0, 0, 0), 1.4, 260, (.86, .93, 1), 6); softbox((0, -3, 7), (0, 0, 0), 6, 260, size_y=1.2)
X = (math.pi / 2, 0, 0); GOLD = mat("goldpin", (.83, .60, .28), 1, .2); PCB = mat("pcb", (.02, .10, .085), 0, .28, coat=.8, bump=.04); DIE = mat("die", (.010, .012, .018), .2, .16, coat=1); CAPM = mat("cap", (.42, .33, .22), 0, .35, coat=.4)
GS = [float(v) for v in os.environ.get("GS", os.environ.get("G", "1")).split(",")]
box((0, 0, 0), (5.0, .24, 5.0), PCB, .06); box((0, -.17, 0), (3.72, .20, 3.72), STEEL(), .07); box((0, -.27, 0), (3.36, .06, 3.36), GUN(), .03); box((0, -.30, 0), (3.20, .05, 3.20), DIE, .02)
for k in range(21):
    t = -2.2 + k * .22
    for q in (-1, 1): box((t, 0, q * 2.60), (.11, .15, .30), GOLD, .02); box((q * 2.60, 0, t), (.30, .15, .11), GOLD, .02)
for a in (-1, 1):
    for b in (-1, 1): screw((a * 1.74, -.27, b * 1.74), .05, X); cyl((a * 2.22, -.13, b * 2.22), .12, .03, GOLD, .008, X)
for k in range(17):
    t = -1.76 + k * .22
    for q in (-1, 1): box((t, -.14, q * 2.12), (.12, .08, .19), CAPM if k % 3 else BLACK(), .015); box((q * 2.12, -.14, t), (.19, .08, .12), CAPM if k % 4 else BLACK(), .015)
cu = bpy.data.curves.new("t", "FONT"); cu.body = os.environ.get("LABEL", "AGI"); cu.size = .56; cu.extrude = .008; cu.align_x = cu.align_y = "CENTER"; o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o); o.location = (0, -.335, 1.18); o.rotation_euler = X; cu.materials.append(mat("let", (.62, .65, .70), 1, .22))
GLOW = mat("glow", (1, .36, .03), 0, .3, emit=1); ES = GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; BC = GLOW.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
def plate(P):                                            # 光る形（上の線と下の線で囲む）
    n = len(P); v = [(x, y, z) for y in (-.330, -.345) for x, z in P]; f = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    me = bpy.data.meshes.new("g"); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new("g", me); bpy.context.collection.objects.link(o); me.materials.append(GLOW); return o
def face(g):
    e = min(1, g / .55); e = e * e * (3 - 2 * e); m = min(1, max(0, (g - .25) / .75)); m = 1 - (1 - m) ** 3; D = []; N = 40
    for q in (-1, 1):                                    # 目：内側へ下がる上まぶた＋丸い下。右目だけ少し細める
        op = (.36 if q < 0 else .36 - .10 * m) * (.12 + .88 * e); W = .40
        up = [(q * .74 + (-1 + 2 * k / N) * W, .34 + q * (-1 + 2 * k / N) * .15 * m) for k in range(N + 1)]
        dn = [(q * .74 + (1 - 2 * k / N) * W, .34 + q * (1 - 2 * k / N) * .15 * m - op * math.sqrt(max(0, 1 - (1 - 2 * k / N) ** 2))) for k in range(1, N)]
        D.append(plate((up + dn)))
    def mid(x): return -.62 + m * (.20 * x * x + .20 * max(0, x) ** 1.6 - .05)   # 口：右のはしがぐっと上がる
    hw = .55 + .50 * m; th = .035 + .20 * m
    T = lambda x: max(0, 1 - (x / hw) ** 2) ** .8 * (1 + .35 * x / hw * m)
    xs = [-hw + 2 * hw * k / N for k in range(N + 1)]
    D.append(plate([(x, mid(x) + .012) for x in xs] + [(x, mid(x) - th * T(x)) for x in xs[::-1][1:-1]]))
    if m > .15: c = bpy.data.curves.new("k", "CURVE"); t = tube([(hw - .06, -.337, mid(hw) + .11), (hw + .05, -.337, mid(hw) + .02), (hw + .04, -.337, mid(hw) - .10)], .022, GLOW); D.append(t)   # 口もとのくぼみ
    ES.default_value = 1.15 * e; BC.default_value = (1 * e + .01, .36 * e + .01, .03 * e + .015, 1)
    return D
def smile():                                             # ニコニコ：弓なりの目と、左右対称の大きな口、ほっぺ
    D = []; N = 40; ES.default_value = 1.15; BC.default_value = (1.01, .37, .045, 1)
    for q in (-1, 1):
        D.append(tube([(q * .74 - .36, -.335, .10), (q * .74 - .20, -.335, .33), (q * .74, -.335, .42), (q * .74 + .20, -.335, .33), (q * .74 + .36, -.335, .10)], .062, GLOW))
        for k in (-1, 0, 1): D.append(tube([(q * 1.24 + k * .10 - .02, -.335, -.24), (q * 1.24 + k * .10 + .02, -.335, -.12)], .018, GLOW))
    xs = [-.72 + 1.44 * k / N for k in range(N + 1)]
    D.append(plate([(x, -.30 - .05 * (1 - (x / .72) ** 2)) for x in xs] + [(x, -.30 - .62 * max(0, 1 - (x / .72) ** 2) ** .62) for x in xs[::-1][1:-1]])); return D
camera((1.1, -13.5, 1.5), (0, 0, 0), 78)
for i, g in enumerate(GS):
    D = smile() if os.environ.get("MOOD") == "smile" else face(g) if g > 0 else []
    render(out if len(GS) == 1 else out.replace(".png", f"_{i:02d}.png"))
    for o in D: bpy.data.objects.remove(o, do_unlink=True)
