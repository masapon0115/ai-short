"""AIの「重み」を説明する部品セット（1つずつ透明PNG。動画側で動かして組み合わせる）
blender -b --python make.py -- 出力フォルダ 部品名,部品名,… [サンプル数]   （部品名 all で全部）
同じフォルダに meta_<名前>.json（1単位=何px、原点の位置）も書く。関節や回転の中心に使う"""
import sys, os, json, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
from _laptop import laptop, text, X90
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; SMP = int(A[2]) if len(A) > 2 else 48
GOLD = lambda: mat("goldpin", (.83, .60, .28), 1, .22); PCB = lambda: mat("pcb", (.03, .13, .11), 0, .3, coat=.6)
WHITE = lambda: mat("white", (.80, .80, .78), 0, .2, coat=1); PAPER = lambda: mat("paper", (.84, .84, .81), 0, .55)
RED = lambda: mat("red", (.50, .03, .03), 0, .12, coat=1); BLUEP = lambda: mat("bluep", (.05, .20, .48), 0, .12, coat=1); GREEN = lambda: mat("green", (.05, .36, .17), 0, .15, coat=1)
CY = lambda: mat("cyl_e", (.35, .75, 1), emit=1.4); LET = lambda: mat("let", (.80, .83, .88), 1, .2); INK = lambda: mat("ink", (.08, .10, .14), 0, .5); CLEAR = lambda: mat("clear", (.72, .88, .98), 0, .05, .55, 1.45, coat=1)
X = X90; Y9 = (0, math.pi / 2, 0)
P = {}
def part(size, el=8, az=0, k=1.0):
    def d(f): P[f.__name__] = (f, size, el, az, k); return f
    return d
def frame(sz, y, w, d, m, b=.03):                       # 四角い枠
    for q in (-1, 1): box((q * (sz - w) / 2, y, 0), (w, d, sz), m, b); box((0, y, q * (sz - w) / 2), (sz, d, w), m, b)
def pins(half, y=0, n=15, m=None):
    for i in range(n):
        t = -half * .88 + i * 2 * half * .88 / (n - 1)
        for q in (-1, 1): box((t, y, q * (half + .05)), (.06, .07, .13), m or GOLD(), .01); box((q * (half + .05), y, t), (.13, .07, .06), m or GOLD(), .01)
def caps(y):
    random.seed(3)
    for i in range(13):
        t = -.84 + i * .14
        for q in (-1, 1):
            for a, b in ((t, q * .84), (q * .84, t)): box((a, y, b), (.055, .05, .075), random.choice([STEEL, BLACK, COPPER])(), .008)
def body():
    box((0, 0, 0), (2, .14, 2), PCB(), .03); pins(1); caps(-.09)
@part(2.7, 6, -9)
def chip(): body(); box((0, -.11, 0), (1.42, .1, 1.42), STEEL(), .04); box((0, -.165, 0), (1.18, .03, 1.18), BLACK(), .02); text("AI", (0, -.19, 0), .62, LET())
@part(2.7, 6, -9)
def chip_blue():
    box((0, 0, 0), (2, .14, 2), mat("pcb2", (.03, .08, .22), 0, .3, coat=.6), .03); pins(1); caps(-.09); box((0, -.11, 0), (1.42, .1, 1.42), COPPER(), .04); box((0, -.165, 0), (1.18, .03, 1.18), BLACK(), .02); text("AI", (0, -.19, 0), .62, mat("letg", (.95, .70, .32), 1, .2))
@part(2.7, 6, 0)
def chip_open():
    body(); frame(1.56, -.12, .09, .16, STEEL()); box((0, -.075, 0), (1.42, .02, 1.42), DARKMETAL(), .01); random.seed(8)
    for i in range(7):
        for j in range(7):
            x, z = -.585 + i * .195, -.585 + j * .195; hot = (i, j) in ((2, 4), (4, 2), (5, 5)); a = random.uniform(-2.4, 2.4)
            cyl((x, -.13, z), .078, .10, AMBER() if hot else STEEL(), .015, X, 32); cyl((x, -.09, z), .092, .02, GUN(), .005, X, 32)
            box((x + .04 * math.sin(a), -.185, z + .04 * math.cos(a)), (.016, .012, .06), BLACK(), .003, (0, a, 0))
@part(1.8, 6, 0)
def lid(): box((0, 0, 0), (1.42, .1, 1.42), STEEL(), .04); box((0, -.06, 0), (1.18, .03, 1.18), BLACK(), .02); text("AI", (0, -.085, 0), .62, LET())
@part(1.3, 0, 0)
def knob():                                              # 正面から見たつまみ（回してよい）
    cyl((0, .05, 0), .56, .06, GUN(), .02, X); cyl((0, -.05, 0), .46, .2, STEEL(), .04, X); cyl((0, -.16, 0), .36, .03, DARKMETAL(), .01, X); box((0, -.19, .24), (.05, .03, .24), mat("ptr", (.95, .55, .12), 0, .2, coat=1), .01)
    for k in range(36): a = k * math.pi / 18; box((.47 * math.sin(a), -.05, .47 * math.cos(a)), (.03, .17, .03), GUN(), .006, (0, a, 0))
@part(1.3, 0, 0)
def knob_hot():
    cyl((0, .05, 0), .56, .06, COPPER(), .02, X); cyl((0, -.05, 0), .46, .2, AMBER(), .04, X); cyl((0, -.16, 0), .36, .03, mat("am2", (.55, .16, .01), 0, .2, coat=1), .01, X); box((0, -.19, .24), (.05, .03, .24), WHITE(), .01)
    for k in range(36): a = k * math.pi / 18; box((.47 * math.sin(a), -.05, .47 * math.cos(a)), (.03, .17, .03), AMBER(), .006, (0, a, 0))
@part(2.4, 10, 0)
def arm_base():
    cyl((0, 0, -.62), .62, .2, BLACK(), .05); cyl((0, 0, -.46), .52, .14, STEEL(), .04); cyl((0, 0, -.25), .34, .4, GUN(), .04); torus((0, 0, -.38), .36, .03, COPPER()); cyl((0, 0, 0), .3, .5, STEEL(), .05, X); cyl((0, -.27, 0), .19, .06, COPPER(), .02, X); screw((0, -.31, 0), .07, X)
    for k in range(8): a = k * math.pi / 4 + .2; screw((.55 * math.cos(a), .55 * math.sin(a), -.5), .035)
def link(L, m, m2):
    for y in (-.13, .13): box((L / 2, y, 0), (L, .07, .26), m, .05)
    box((L / 2, 0, 0), (L * .72, .18, .15), DARKMETAL(), .03); tube([(.1, -.19, .17), (L * .35, -.2, .27), (L * .7, -.2, .24), (L - .08, -.19, .15)], .024, mat("cab", (.72, .30, .05), 0, .35, coat=.4)); tube([(.1, -.14, .15), (L * .4, -.14, .21), (L - .08, -.14, .13)], .02, RUBBER())
    for x, r in ((0, .24), (L, .19)): cyl((x, 0, 0), r, .42, m2, .04, X); cyl((x, -.22, 0), r * .6, .05, COPPER(), .01, X); screw((x, -.25, 0), .05, X)
    for t in (.3, .5, .7): screw((L * t, -.17, -.05), .03, X)
@part(4.6, 4, 0)
def arm_upper(): link(2.0, WHITE(), STEEL())
@part(4.2, 4, 0)
def arm_fore(): link(1.7, WHITE(), GUN())
@part(1.9, 4, 0)
def gripper():                                           # 先端。下向き（-z）がつかむ方向
    cyl((0, 0, -.12), .15, .24, STEEL(), .03); box((0, 0, -.28), (.46, .24, .12), GUN(), .03)
    for q in (-1, 1): box((q * .18, 0, -.46), (.08, .18, .3), STEEL(), .02); box((q * .14, 0, -.65), (.07, .15, .14), RUBBER(), .02, (0, q * .35, 0)); screw((q * .15, -.13, -.28), .03, X)
@part(1.7, 14, 24)
def cube():                                              # 数字の結晶
    o = box((0, 0, 0), (1, 1, 1), CLEAR(), .07); o.visible_shadow = False; box((0, 0, 0), (.5, .5, .5), mat("core", (.35, .72, 1), emit=.9), .05)
@part(1.7, 14, 24)
def cube_hot(): o = box((0, 0, 0), (1, 1, 1), mat("hc", (1, .68, .28), 0, .05, .5, 1.45, coat=1), .07); o.visible_shadow = False; box((0, 0, 0), (.5, .5, .5), mat("core2", (1, .50, .08), emit=1.1), .05)
@part(3.6, 9, 0)
def case():                                              # ガラスケース（中に絵を置いてから重ねる）
    g = box((0, 0, .1), (2.5, 1.3, 2.3), GLASS(), .08); g.visible_shadow = False
    for q in (-1, 1): box((q * 1.25, -.66, .1), (.05, .05, 2.3), STEEL(), .015)
    box((0, -.66, 1.26), (2.55, .06, .06), STEEL(), .015); box((0, 0, 1.3), (2.6, 1.4, .07), STEEL(), .03); cyl((0, 0, 1.38), .16, .1, COPPER(), .03)
@part(3.8, 9, 0)
def plinth(): box((0, 0, -.1), (3.2, 1.7, .3), BLACK(), .08); box((0, 0, .06), (3, 1.5, .03), DARKMETAL(), .01); box((0, -.86, -.1), (2.6, .02, .05), CY(), .008); [screw((a * 1.4, b * .65, .08), .05) for a in (-1, 1) for b in (-1, 1)]
@part(3.4, 0, 0)
def redframe():
    frame(3.0, 0, .2, .22, RED(), .05)
    for a in (-1, 1):
        for b in (-1, 1): box((a * 1.4, -.04, b * 1.4), (.34, .3, .34), STEEL(), .04); screw((a * 1.4, -.2, b * 1.4), .07, X)
@part(3.4, 4, 0)
def doorframe():
    for q in (-1, 1): box((q * .95, 0, 0), (.22, .4, 3), STEEL(), .04); [screw((q * .95, -.21, -1.2 + k * .8), .05, X) for k in range(4)]
    box((0, 0, 1.55), (2.2, .46, .28), GUN(), .05); box((0, -.24, 1.55), (1.2, .02, .06), CY(), .008); box((0, 0, -1.55), (2.2, .6, .14), BLACK(), .04)
@part(3.2, 0, 0)
def door():
    box((0, 0, 0), (1.66, .12, 2.9), BLUEP(), .04)
    for z in (.75, -.75): box((0, -.07, z), (1.3, .05, 1.2), mat("bp2", (.07, .27, .58), 0, .16, coat=1), .05)
    cyl((.62, -.16, 0), .09, .14, COPPER(), .02, X); ball((.62, -.25, 0), .1, GOLD())
@part(3.0, 5, 0)
def plate(): box((0, 0, 0), (2.7, .16, .9), WHITE(), .1); box((0, .06, 0), (2.8, .12, 1.0), STEEL(), .1)
@part(3.0, 5, 0)
def plate_hot(): box((0, 0, 0), (2.7, .16, .9), AMBER(), .1); box((0, .06, 0), (2.8, .12, 1.0), STEEL(), .1)
@part(3.0, 5, 0)
def plate_dark(): box((0, 0, 0), (2.7, .16, .9), BLACK(), .1); box((0, .06, 0), (2.8, .12, 1.0), STEEL(), .1)
@part(5.4, 7, 0)
def machine():
    box((0, 0, 0), (4.2, 1.2, 2.5), GUN(), .12); box((0, -.61, 0), (3.7, .05, 2.0), DARKMETAL(), .04); box((0, 0, -1.36), (4.6, 1.5, .22), BLACK(), .06); box((0, 0, 1.3), (3.8, 1.0, .12), STEEL(), .04)
    for a in (-1, 1):
        for b in (-1, 1): screw((a * 1.95, -.61, b * 1.1), .06, X)
    box((-2.3, 0, 0), (.5, .9, .8), STEEL(), .06); box((-2.56, 0, 0), (.05, .7, .6), BLACK(), .02)
    for z in (.8, 0, -.8): box((2.2, 0, z), (.36, .7, .5), STEEL(), .05); box((2.4, 0, z), (.04, .5, .34), BLACK(), .01)
    for k in range(3): tube([(-1.2 + k * .5, .1, 1.35), (-1 + k * .5, .1, 1.62), (-.5 + k * .5, .1, 1.62), (-.3 + k * .5, .1, 1.35)], .05, COPPER())
@part(2.4, 8, -16)
def file():                                              # 重みのファイル（金属のカートリッジ）
    box((0, 0, 0), (1.3, .34, 1.7), BLUEP(), .08); box((0, -.18, .3), (1.0, .03, .8), WHITE(), .04); box((0, -.18, -.52), (.8, .03, .34), STEEL(), .03)
    for k in range(5): box((-.28 + k * .14, -.2, -.52), (.05, .02, .22), GOLD(), .006)
    for k in range(3): box((-.1 * k * .8, -.2, .52 - k * .2), (.74 - k * .16, .012, .07), INK(), .005)
@part(4.0, 20, 0)
def pc(): laptop((0, 0, -.7), 1, 0, "", 12, .9)
@part(5.0, 7, 0)
def printer():
    box((0, 0, 0), (3.6, 1.6, 1.5), WHITE(), .14); box((0, -.4, .82), (3.0, .9, .18), GUN(), .06); box((0, -.83, -.05), (2.7, .06, .3), BLACK(), .03); box((0, -.82, -.55), (3.2, .04, .18), STEEL(), .02); cyl((1.45, -.83, .48), .1, .08, RED(), .02, X); box((-1.2, -.82, .45), (.6, .04, .24), CY(), .02); box((0, 0, -.84), (3.8, 1.7, .18), BLACK(), .05)
@part(2.6, 0, 0)
def sheet(): box((0, 0, 0), (1.7, .02, 2.3), PAPER(), .01)
@part(3.0, 0, 0)
def clock():
    cyl((0, .05, 0), 1.3, .24, STEEL(), .06, X); cyl((0, -.08, 0), 1.14, .03, WHITE(), .01, X)
    for k in range(12): a = k * math.pi / 6; box((.98 * math.sin(a), -.1, .98 * math.cos(a)), (.05 if k % 3 else .08, .02, .15 if k % 3 else .24), INK(), .006, (0, a, 0))
    torus((0, -.1, 0), 1.2, .07, COPPER(), X)
@part(2.6, 0, 0)
def hand(): box((0, 0, .42), (.07, .05, 1.0), RED(), .02); cyl((0, -.02, 0), .11, .08, STEEL(), .02, X)
@part(4.6, 7, 0)
def tube_e():                                            # 空のガラス管（中身は動画側で足す）
    cyl((0, 0, -1.95), .85, .2, BLACK(), .05); cyl((0, 0, -1.8), .72, .14, STEEL(), .04); torus((0, 0, -1.72), .62, .045, COPPER()); g = tube([(0, 0, -1.72), (0, 0, 0), (0, 0, 1.75)], .56, GLASS(), .035); torus((0, 0, 1.76), .56, .05, STEEL())
    for k in range(11): box((.78, -.1, -1.6 + k * .32), (.26 if k % 5 == 0 else .14, .03, .03), STEEL(), .005)
    box((.92, -.08, 0), (.035, .035, 3.3), STEEL(), .008)
@part(4.6, 7, 0)
def liquid(): cyl((0, 0, 0), .5, 3.3, mat("fluid", (.86, .30, .03), 0, .12, coat=1, emit=.06), .04)
@part(4.6, 7, 0)
def liquid_s(): cyl((0, 0, 0), .5, 3.3, mat("silv", (.42, .52, .66), .5, .22, coat=1), .04)
def lampbody(m): cyl((0, 0, -.62), .5, .2, BLACK(), .05); cyl((0, 0, -.46), .42, .14, STEEL(), .04); cyl((0, 0, -.1), .32, .6, m, .05); ball((0, 0, .2), .32, m); [box((.36 * math.cos(k * math.pi / 3 + .3), .36 * math.sin(k * math.pi / 3 + .3), -.05), (.03, .03, .75), STEEL(), .01) for k in range(6)]; torus((0, 0, .3), .36, .025, STEEL())
@part(1.8, 9, 0)
def lamp_on(): lampbody(mat("lon", (.95, .10, .05), 0, .15, coat=1, emit=1.3))
@part(1.8, 9, 0)
def lamp_off(): lampbody(mat("loff", (.16, .03, .03), 0, .12, .2, coat=1))
@part(5.4, 5, 0)
def stand(): box((0, 0, -2.3), (2.8, 1.6, .22), BLACK(), .08); cyl((0, 0, -2.1), .5, .18, STEEL(), .05); cyl((0, 0, -1), .12, 2.2, STEEL(), .02); torus((0, 0, -1.95), .17, .05, COPPER()); torus((0, 0, -.2), .15, .04, COPPER()); cyl((0, 0, 0), .24, .4, GUN(), .04, X); cyl((0, -.22, 0), .15, .06, STEEL(), .02, X)
@part(6.2, 0, 0)
def beam(): box((0, 0, 0), (5.4, .14, .17), STEEL(), .06); box((0, -.08, 0), (4.8, .02, .06), GUN(), .01); [cyl((q * 2.6, 0, 0), .12, .3, COPPER(), .03, X) for q in (-1, 1)]
@part(3.8, 8, 0)
def pan():                                               # 原点＝つり下げる点
    for q in (-1, 1): tube([(0, 0, 0), (q * .45, -.1, -.75), (q * .88, 0, -1.5)], .016, STEEL())
    tube([(0, 0, 0), (0, -.4, -.8), (0, -.85, -1.5)], .016, STEEL()); cyl((0, 0, -1.55), .95, .08, STEEL(), .03); torus((0, 0, -1.5), .93, .045, STEEL()); cyl((0, 0, -1.5), .86, .02, DARKMETAL(), .005)
def lockb(op):
    box((0, 0, -.3), (1.3, .5, 1.05), GOLD(), .12); cyl((0, -.27, -.22), .14, .04, BLACK(), .01, X); box((0, -.27, -.42), (.09, .04, .28), BLACK(), .01); d = .28 if op else 0
    tube([(-.4, 0, .1), (-.4, 0, .5 + d), (0, 0, .92 + d), (.4, 0, .5 + d), (.4, 0, .36 if op else .1)], .1, STEEL())
@part(2.8, 7, -14)
def lock_c(): lockb(0)
@part(2.8, 7, -14)
def lock_o(): lockb(1)
def shieldm(sc, m, y, d):
    pts = [(0, 1.15), (.45, 1.0), (.95, .92), (.95, .1), (.72, -.55), (0, -1.2)]; pts = pts + [(-a, b) for a, b in pts[-2:0:-1]]; me = bpy.data.meshes.new("s"); n = len(pts)
    v = [(a * sc, y, b * sc) for a, b in pts] + [(a * sc, y + d, b * sc) for a, b in pts]; f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new("s", me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); o.select_set(False); return done(o, m, bevel=.07)
@part(3.0, 5, -12)
def shield(): shieldm(1.12, STEEL(), .05, .22); shieldm(.96, BLUEP(), -.09, .2); shieldm(.5, STEEL(), -.16, .1)
@part(2.6, 0, 0)
def arrow():                                             # 右向き
    box((-.2, 0, 0), (1.5, .16, .2), RED(), .04); o = cyl((.75, 0, 0), .34, .18, RED(), .03, X, 3); o.rotation_euler = (math.pi / 2, math.radians(90), 0)
@part(2.6, 0, 0)
def arrow_s():
    box((-.2, 0, 0), (1.5, .16, .2), STEEL(), .04); o = cyl((.75, 0, 0), .34, .18, STEEL(), .03, X, 3); o.rotation_euler = (math.pi / 2, math.radians(90), 0)
@part(2.4, 5, -10)
def letter(): box((0, 0, 0), (1.8, .12, 1.2), WHITE(), .05); tube([(-.86, -.075, .56), (-.4, -.08, .2), (0, -.08, -.06), (.4, -.08, .2), (.86, -.075, .56)], .018, GUN()); cyl((0, -.08, -.08), .15, .05, BLUEP(), .02, X)
@part(3.0, 0, 0)
def keyp():                                              # 鍵。原点＝軸の中心
    torus((0, 0, .95), .36, .1, GOLD(), X); cyl((0, 0, 0), .09, 1.3, GOLD(), .02); [box((.18, 0, -.5 + k * .2), (.3, .12, .12), GOLD(), .02) for k in range(2)]; cyl((0, 0, .58), .15, .1, COPPER(), .02)
@part(2.6, 10, 0)
def globe():
    ball((0, 0, 0), 1, mat("sea", (.04, .20, .42), 0, .12, coat=1), 96)
    for k in range(6): torus((0, 0, 0), 1.004, .008, STEEL(), (math.pi / 2, 0, k * math.pi / 6))
    for z in (-.5, 0, .5): torus((0, 0, z), math.sqrt(1 - z * z) + .004, .008, STEEL())
@part(2.2, 12, 0)
def button(): box((0, 0, -.35), (1.6, 1.1, .4), BLACK(), .1); cyl((0, 0, -.1), .5, .16, STEEL(), .04); cyl((0, 0, .06), .4, .24, RED(), .06)
@part(3.6, 6, 0)
def books():
    random.seed(4); z = -1.4
    for r in range(4):
        x = -1.5
        while x < 1.45:
            w = random.uniform(.16, .3); h = random.uniform(.55, .68); c = random.choice([(.06, .14, .28), (.30, .07, .06), (.08, .22, .15), (.55, .45, .30), (.12, .12, .15)]); box((x + w / 2, 0, z + h / 2), (w - .01, .7, h), mat("bk%.2f" % c[0], c, 0, .4, coat=.3), .02); box((x + w / 2, -.355, z + h * .78), (w * .7, .01, .04), GOLD(), .003); x += w
        box((0, 0, z - .03), (3.2, .8, .06), STEEL(), .02); z += .74
@part(4.2, 5, -18)
def tower():
    box((0, 0, 0), (1.3, 1.2, 3.4), mat("bldg", (.10, .16, .24), .3, .18, coat=1), .04)
    for r in range(11):
        for c in range(5): box((-.46 + c * .23, -.61, -1.4 + r * .28), (.16, .02, .18), mat("win", (.95, .80, .52), emit=.9), .005); box((-.66, -.42 + c * .21, -1.4 + r * .28), (.02, .15, .18), mat("win", (1, 1, 1)), .005)
    box((0, 0, 1.78), (1.0, .9, .16), GUN(), .03); cyl((.2, 0, 2.0), .02, .4, STEEL(), 0)
@part(2.2, 8, -18)
def house():
    box((0, 0, -.3), (1.2, 1, .9), WHITE(), .03); 
    for q in (-1, 1): box((q * .34, 0, .33), (.95, 1.2, .08), mat("roof", (.28, .10, .07), 0, .4, coat=.3), .02, (0, q * .62, 0))
    box((-.25, -.51, -.2), (.3, .03, .3), mat("win", (.95, .80, .52), emit=.9), .01); box((.25, -.51, -.42), (.28, .03, .6), mat("wood", (.20, .09, .04), 0, .35, coat=.5), .01)
@part(2.4, 8, 0)
def pawn():
    G = GOLD(); cyl((0, 0, -.92), .5, .14, G, .05); prof = [(.42, -.86), (.28, -.6), (.2, -.2), (.34, .15), (.16, .32)]; N = 64; v = []; f = []
    for r, z in prof: v += [(r * math.cos(2 * math.pi * j / N), r * math.sin(2 * math.pi * j / N), z) for j in range(N)]
    for i in range(len(prof) - 1): f += [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for j in range(N)]
    me = bpy.data.meshes.new("p"); me.from_pydata(v, [], f); o = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(o); done(o, G); m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 2; ball((0, 0, .58), .33, G)
@part(3.0, 0, 0)
def lens(): torus((-.3, 0, .3), .72, .09, STEEL(), X); g = cyl((-.3, 0, .3), .66, .05, mat("lg", (.8, .92, 1), 0, .02, .9, 1.3), .02, X); g.visible_shadow = False; box((.62, 0, -.62), (.95, .16, .2), BLACK(), .07, (0, math.pi / 4, 0)); box((.27, 0, -.27), (.2, .14, .15), COPPER(), .02, (0, math.pi / 4, 0))
@part(4.4, 5, 0)
def monitor(): box((0, 0, .25), (3.8, .16, 2.3), BLACK(), .08); box((0, -.085, .25), (3.56, .01, 2.06), mat("scr2", (.012, .03, .07), 0, .4, emit=1), .01); cyl((0, .05, -1.1), .12, .5, STEEL(), .02); box((0, 0, -1.36), (1.4, .8, .08), STEEL(), .03)
@part(3.8, 3, 0)
def board(): box((0, 0, 0), (3.2, .16, 2.3), WHITE(), .06); box((0, .06, 0), (3.36, .14, 2.46), STEEL(), .06)
@part(3.4, 5, 0)
def roller(): cyl((0, 0, 0), .3, 1.7, mat("rol", (.86, .30, .03), 0, .5), .08, Y9); [cyl((q * .88, 0, 0), .3, .06, STEEL(), .01, Y9) for q in (-1, 1)]; tube([(.9, 0, 0), (1.15, 0, 0), (1.15, 0, -.45), (.5, 0, -.6), (0, 0, -.75)], .05, STEEL()); cyl((0, 0, -1.15), .12, .8, BLACK(), .05)
@part(3.0, 0, 0)
def brush(): cyl((0, 0, .75), .08, 1.3, mat("wood", (.20, .09, .04), 0, .35, coat=.5), .04); cyl((0, 0, .02), .13, .3, STEEL(), .02); o = cyl((0, 0, -.32), .12, .42, mat("brs", (.86, .30, .03), 0, .5), .05); o.scale = (1, .5, 1)
@part(3.0, 5, 0)
def cam(): box((0, 0, 0), (1.7, .7, 1.1), BLACK(), .1); cyl((0, -.5, 0), .42, .5, STEEL(), .04, X); cyl((0, -.78, 0), .33, .06, mat("ln", (.03, .06, .14), 0, .03, coat=1), .02, X); torus((0, -.8, 0), .36, .04, COPPER(), X); box((-.5, 0, .62), (.4, .4, .16), GUN(), .03); cyl((.6, -.37, .36), .07, .04, RED(), .01, X)
@part(3.0, 38, 0)
def station(): cyl((0, 0, -.1), 1.2, .24, BLACK(), .06); cyl((0, 0, .04), 1.1, .06, STEEL(), .02); torus((0, 0, .08), .92, .03, CY()); cyl((0, 0, .08), .84, .02, DARKMETAL(), .005)
@part(3.2, 26, 0)
def step(): box((0, 0, 0), (2.4, 1.6, .7), GUN(), .06); box((0, 0, .36), (2.3, 1.5, .04), STEEL(), .015); box((0, -.81, 0), (2.0, .02, .06), CY(), .008); [screw((q * 1.05, -.81, .22), .04, X) for q in (-1, 1)]
@part(9.0, 34, 0, 1.25)
def sea():                                               # 無数の玉の海。まん中の一角だけ琥珀色
    random.seed(2); b0 = ball((0, 0, 0), .105, mat("bd", (.30, .52, .78), .1, .1, coat=1), 20); b1 = ball((0, 0, 0), .105, AMBER(), 20)
    for i in range(-30, 31):
        for j in range(-24, 26):
            x = i * .23 + (j % 2) * .115; y = j * .21; hot = 0 <= i <= 1 and -4 <= j <= -3; o = bpy.data.objects.new("b", (b1 if hot else b0).data); bpy.context.collection.objects.link(o); o.location = (x, y, random.uniform(-.02, .02))
    b0.location = b1.location = (0, 0, -50); box((0, 0, -.2), (14.6, 11, .1), DARKMETAL(), .02)
@part(3.0, 5, 0)
def scroll(): [box((q * .02, -.02 * q, 0), (1.9, .5 - .04 * q, 2.4), PAPER(), .03) for q in range(1)]; box((0, -.27, 0), (1.92, .03, 2.42), BLUEP(), .03); box((0, -.29, .5), (1.4, .02, .5), PAPER(), .01); [box((-.1 * k, -.29, -.2 - k * .22), (1.4 - .2 * k, .02, .06), STEEL(), .005) for k in range(3)]

def brainm(M, freq=6.2):                                 # しわは雑音のうねり。左右の半球を寄せて置く
    from mathutils import noise
    for q in (-1, 1):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=7, radius=1, location=(0, 0, 0)); o = bpy.context.object
        for v in o.data.vertices:
            n = v.co.normalized(); w = noise.noise_vector(n * 1.6 + Vector((q * 9, 3, 1))) * .45; a = noise.noise((n + w) * 1.9 + Vector((q * 5, 0, 0))); g = min(1, abs(math.sin(a * freq * 1.6)) * 1.5) ** .8
            r = .88 + .12 * g; x, y, z = n.x * .60 * r, n.y * 1.08 * r, n.z * .74 * r
            if z < -.2: z = -.2 + (z + .2) * .5
            v.co = (q * .23 + x * (1 if q * n.x > 0 else .5), y, z)
        done(o, M)
@part(3.2, 14, -24)
def brain():                                             # チップに載った「AIの脳」
    M = mat("aibrain", (.56, .68, .84), .15, .14, coat=1); brainm(M)
    for v in list(bpy.data.objects): v.location.z += .34
    box((0, 0, -.42), (2.1, 2.1, .16), PCB(), .04); box((0, 0, -.31), (1.7, 1.7, .1), STEEL(), .04); box((0, 0, -.25), (1.5, 1.5, .04), mat("glowp", (.95, .42, .06), emit=.75), .02)
    for i in range(13):
        t = -.9 + i * .15
        for q in (-1, 1): box((t, q * 1.1, -.42), (.07, .16, .07), GOLD(), .01); box((q * 1.1, t, -.42), (.16, .07, .07), GOLD(), .01)
    for q in (-1, 1):
        for k in (-.5, 0, .5): tube([(q * .95, k - .1, -.3), (q * 1.02, k - .05, .05), (q * .80, k, .28), (q * .58, k, .34)], .028, COPPER())


names = list(P) if A[1] == "all" else A[1].split(","); PPU = 300; os.makedirs(OUT, exist_ok=True)
for n in names:
    f, size, el, az, k = P[n]; ppu = min(PPU, 1500 / size); px = int(size * ppu); sc = reset(px, px, SMP); studio(1.0, (0, 0, 0)); sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ.get("TH", "1")); f()
    e, a = math.radians(el), math.radians(az); c = camera((40 * math.sin(a) * math.cos(e), -40 * math.cos(a) * math.cos(e), 40 * math.sin(e)), (0, 0, 0)); c.data.type = "ORTHO"; c.data.ortho_scale = size / k; c.data.clip_end = 200
    render(os.path.join(OUT, n + ".png")); json.dump({"ppu": ppu * k, "ox": px / 2, "oy": px / 2}, open(os.path.join(OUT, "meta_" + n + ".json"), "w")); print("DONE", n, flush=True)
