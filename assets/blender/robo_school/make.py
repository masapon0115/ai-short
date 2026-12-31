"""ロボット先生（みどり・めがね・角帽）と、生徒ロボのピコ（きいろ・アンテナ）。顔（目・口）は動画側で描く
blender -b --python make.py -- 出力フォルダ 部品名,…|all [サンプル数]  体・頭・腕を別々の透明PNGにして、動画側で動かす"""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; SMP = int(A[2]) if len(A) > 2 else 48; X = (math.pi / 2, 0, 0); Y9 = (0, math.pi / 2, 0)
C = lambda n, c, **k: mat(n, c, 0, .16, coat=1, **k)
TEAL = lambda: C("teal", (.02, .42, .40)); TEAL2 = lambda: C("teal2", (.01, .24, .30)); YEL = lambda: C("yel", (.95, .52, .03)); ORG = lambda: C("org", (.90, .20, .04)); WHT = lambda: C("wht", (.86, .86, .84)); PNK = lambda: C("pnk", (.90, .20, .32)); NAV = lambda: C("nav", (.03, .05, .16)); SCR = lambda: C("scr", (.012, .02, .05)); GLD = lambda: mat("gld", (.9, .62, .2), 1, .2)
P = {}
def part(sz):
    def d(f): P[f.__name__] = (f, sz); return f
    return d
def rbox(loc, size, m, b): return box(loc, size, m, b)
def head(m, m2, w, h):
    rbox((0, 0, 0), (w, 1.3, h), m, .34); rbox((0, -.60, -.02), (w * .84, .22, h * .72), m2, .22); rbox((0, -.70, -.02), (w * .76, .12, h * .62), SCR(), .18)
    for q in (-1, 1): cyl((q * (w / 2 + .06), 0, 0), .27, .22, m2, .06, Y9); cyl((q * (w / 2 + .18), 0, 0), .16, .08, GLD(), .03, Y9)
@part(4.4)
def t_head():
    head(TEAL(), WHT(), 2.3, 1.75); rbox((0, .05, 1.0), (1.25, 1.1, .26), NAV(), .08); o = rbox((0, .05, 1.2), (2.1, 2.1, .1), NAV(), .03); o.rotation_euler = (math.radians(-8), 0, math.radians(38)); ball((0, .0, 1.29), .09, GLD())
    tube([(0, 0, 1.29), (.7, -.7, 1.22), (.98, -.98, .95), (1.0, -1.0, .62)], .03, GLD()); cyl((1.0, -1.0, .48), .08, .3, GLD(), .03)
@part(4.0)
def t_body():
    rbox((0, 0, 0), (1.75, 1.15, 1.6), TEAL(), .34); rbox((0, -.56, .1), (1.1, .1, .85), WHT(), .1)
    for q in (-1, 1): o = rbox((q * .22, -.64, .62), (.36, .1, .22), PNK(), .06); o.rotation_euler = (0, q * .35, 0)
    ball((0, -.66, .62), .1, PNK())
    for k, m in enumerate((PNK, GLD, YEL)): cyl((-.3 + k * .3, -.63, -.08), .09, .06, m(), .02, X)
    for q in (-1, 1): cyl((q * .45, 0, -.98), .2, .5, NAV(), .05); rbox((q * .47, -.14, -1.3), (.56, .85, .3), WHT(), .13); ball((q * .92, 0, .5), .24, NAV())
    cyl((0, 0, .92), .3, .3, NAV(), .05)
@part(3.0)
def t_arm():                                             # 肩が原点、下へ伸びる
    cyl((0, 0, -.42), .15, .8, NAV(), .05); torus((0, 0, -.3), .16, .035, GLD()); ball((0, 0, -.86), .2, TEAL()); cyl((0, 0, -1.0), .24, .14, WHT(), .05); [rbox((q * .12, 0, -1.2), (.13, .22, .3), WHT(), .06) for q in (-1, 1)]
@part(4.0)
def p_head():
    head(YEL(), WHT(), 2.15, 1.6); cyl((0, 0, .95), .06, .5, NAV(), .02); ball((0, 0, 1.28), .2, PNK()); torus((0, 0, .8), .16, .05, ORG())
    for q in (-1, 1): ball((q * .8, -.62, -.42), .13, C("cheek", (.95, .30, .30)))
@part(3.6)
def p_body():
    rbox((0, 0, 0), (1.5, 1.05, 1.35), YEL(), .36); rbox((0, -.5, .02), (.8, .1, .6), WHT(), .1); cyl((0, -.57, .02), .2, .08, PNK(), .03, X)
    for q in (-1, 1): rbox((q * .56, -.44, .12), (.17, .22, 1.1), ORG(), .06); cyl((q * .38, 0, -.82), .17, .42, NAV(), .05); rbox((q * .4, -.13, -1.1), (.5, .78, .28), ORG(), .12); ball((q * .8, 0, .4), .21, NAV())
    rbox((0, .62, .1), (1.2, .5, 1.1), ORG(), .16); cyl((0, 0, .78), .26, .26, NAV(), .05)
@part(2.8)
def p_arm(): cyl((0, 0, -.36), .13, .68, NAV(), .05); torus((0, 0, -.25), .14, .03, PNK()); ball((0, 0, -.74), .18, YEL()); cyl((0, 0, -.86), .21, .12, WHT(), .05); [rbox((q * .11, 0, -1.03), (.12, .2, .26), WHT(), .05) for q in (-1, 1)]
@part(3.4)
def pointer(): cyl((0, 0, .7), .045, 2.0, C("wood", (.55, .26, .08)), .02); ball((0, 0, 1.72), .1, PNK())
names = list(P) if A[1] == "all" else A[1].split(",")
for n in names:
    f, sz = P[n]; px = int(sz * 230); reset(px, px, SMP); studio(1.15, (0, 0, 0)); bpy.context.scene.render.threads_mode = "FIXED"; bpy.context.scene.render.threads = int(os.environ.get("TH", "2")); bpy.context.scene.view_settings.look = "AgX - Punchy" if "AgX - Punchy" in [i.identifier for i in bpy.types.ColorManagedViewSettings.bl_rna.properties["look"].enum_items] else bpy.context.scene.view_settings.look
    f(); e, a = math.radians(6), math.radians(-10); c = camera((40 * math.sin(a) * math.cos(e), -40 * math.cos(a) * math.cos(e), 40 * math.sin(e)), (0, 0, 0)); c.data.type = "ORTHO"; c.data.ortho_scale = sz; c.data.clip_end = 200
    render(os.path.join(OUT, n + ".png")); json.dump({"ppu": 230, "ox": px / 2, "oy": px / 2}, open(os.path.join(OUT, "meta_" + n + ".json"), "w")); print("DONE", n, flush=True)
