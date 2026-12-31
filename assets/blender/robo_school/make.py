"""ロボット先生（みどり・めがね・角帽）と、生徒ロボのピコ（きいろ・アンテナ）。顔（目・口）は動画側で描く
blender -b --python make.py -- 出力フォルダ 部品名,…|all [サンプル数]  体・頭・腕を別々の透明PNGにして、動画側で動かす"""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; SMP = int(A[2]) if len(A) > 2 else 48; X = (math.pi / 2, 0, 0); Y9 = (0, math.pi / 2, 0)
VIVID = os.environ.get("VIVID", "1") == "1"                # 1=強い色とつや
C = lambda n, c, **k: mat(n, VC.get(n, c) if VIVID else c, 0, .10 if VIVID else .16, coat=1, **k)
VC = dict(teal=(.0, .46, .40), teal2=(.0, .20, .26), yel=(1.0, .42, .0), org=(1.0, .16, .0), wht=(.80, .82, .88), pnk=(1.0, .06, .16), nav=(.008, .016, .10), scr=(.002, .004, .012), pur=(.26, .05, .90), cheek=(1.0, .12, .12), ice=(.10, .55, .95), oni=(.90, .36, .02), leaf=(.02, .55, .06))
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
@part(4.2)
def a_head():                                            # ためされるAI。むらさきの丸いテレビ頭
    m = C("pur", (.36, .16, .80)); head(m, WHT(), 2.6, 2.0); cyl((0, 0, 1.12), .22, .24, WHT(), .06); o = torus((0, 0, 1.42), .3, .06, GLD(), X)
    for q in (-1, 1): ball((q * 1.0, -.62, -.62), .1, PNK())
@part(3.0)
def a_base():
    m = C("pur", (.36, .16, .80)); cyl((0, 0, .45), .3, .5, NAV(), .06); cyl((0, 0, 0), 1.05, .6, m, .16); cyl((0, 0, -.34), 1.2, .16, WHT(), .06); torus((0, 0, .22), .8, .05, GLD())
    for k in range(5): a = math.radians(-90 + (k - 2) * 24); ball((1.03 * math.cos(a), 1.03 * math.sin(a), 0), .1, [PNK, GLD, YEL, TEAL, ORG][k]())
@part(3.0)
def dial():                                              # 斜め上から見る大きなつまみ。DIAL=角度
    r = math.radians(-float(os.environ.get("ROT", "0"))); cyl((0, 0, -.35), 1.25, .22, WHT(), .06); cyl((0, 0, -.2), 1.12, .1, NAV(), .03)
    for k in range(11): a = math.radians(225 - k * 27); box((1.16 * math.cos(a), 1.16 * math.sin(a), -.22), (.07, .07, .05), (PNK if k > 7 else GLD)(), .02)
    cyl((0, 0, .1), .86, .6, PNK(), .12); cyl((0, 0, .42), .74, .06, WHT(), .02)
    for k in range(24): a = r + k * math.pi / 12; box((.86 * math.cos(a), .86 * math.sin(a), .06), (.09, .09, .44), PNK(), .035, (0, 0, a))
    a = r + math.pi / 2; box((.40 * math.cos(a), .40 * math.sin(a), .47), (.13, .55, .08), NAV(), .03, (0, 0, a - math.pi / 2))
def knob_base(r):                                        # つまむ所（ひれ）のある大きなつまみ
    cyl((0, 0, -.35), 1.25, .22, WHT(), .06); cyl((0, 0, -.2), 1.12, .1, NAV(), .03)
    for k in range(11): a = math.radians(225 - k * 27); box((1.16 * math.cos(a), 1.16 * math.sin(a), -.22), (.07, .07, .05), (PNK if k > 7 else GLD)(), .02)
    cyl((0, 0, .1), .86, .6, PNK(), .12); cyl((0, 0, .42), .74, .06, WHT(), .02)
    for k in range(24): a = r + k * math.pi / 12; box((.86 * math.cos(a), .86 * math.sin(a), .06), (.09, .09, .44), PNK(), .035, (0, 0, a))
    a = r + math.pi / 2; box((0, 0, .62), (.20, 1.24, .40), NAV(), .08, (0, 0, r)); box((.50 * math.cos(a), .50 * math.sin(a), .83), (.09, .22, .03), GLD(), .012, (0, 0, r))
def hand_on(r):                                          # ひれを両がわからはさむ手
    for q in (-1, 1):
        x = q * .20; box((x * math.cos(r), x * math.sin(r), .72), (.14, .30, .40), WHT(), .06, (0, 0, r)); x = q * .17; box((x * math.cos(r), x * math.sin(r), .95), (.18, .26, .16), WHT(), .06, (0, 0, r))
    cyl((0, 0, 1.07), .24, .15, WHT(), .05); torus((0, 0, 1.16), .2, .035, PNK()); ball((0, 0, 1.28), .2, YEL())
ROT = lambda: math.radians(-float(os.environ.get("ROT", "0")))
@part(3.2)
def knob(): knob_base(ROT())
@part(3.2)
def knobh(): knob_base(ROT()); hand_on(ROT())
@part(3.2)
def hand(): hand_on(ROT())
@part(4.0)
def fridge():
    rbox((0, 0, 0), (1.7, 1.3, 3.0), C("ice", (.55, .80, .92)), .18); rbox((0, -.64, .75), (1.55, .12, 1.25), WHT(), .1); rbox((0, -.64, -.68), (1.55, .12, 1.45), WHT(), .1)
    for z in (.45, -.25): cyl((.6, -.78, z), .05, .5, STEEL(), .02)
    rbox((-.4, -.72, 1.0), (.3, .04, .3), PNK(), .04); rbox((-.1, -.72, .8), (.24, .04, .24), YEL(), .04)
@part(3.4)
def curry():
    cyl((0, 0, -.1), 1.4, .1, WHT(), .04); torus((0, 0, -.03), 1.32, .07, WHT()); o = ball((-.45, 0, .05), .75, WHT()); o.scale = (1, .95, .5); o = ball((.42, -.1, .0), .82, mat("roux", (.42, .15, .02), 0, .12, coat=1)); o.scale = (1, 1, .28)
    for x, y, m in ((.3, -.5, ORG), (.75, -.2, YEL), (.5, .25, ORG), (.1, -.1, GLD), (.85, .3, TEAL)): o = rbox((x, y, .22), (.24, .24, .18), m(), .05); o.rotation_euler = (.3, .2, x * 3)
@part(2.8)
def onion():
    m = C("oni", (.80, .42, .10)); o = ball((0, 0, 0), .85, m); o.scale = (1, 1, .9)
    for k in range(10): a = k * math.pi / 5; tube([(.12 * math.cos(a), .12 * math.sin(a), .84), (.80 * math.cos(a), .80 * math.sin(a), .25), (.80 * math.cos(a), .80 * math.sin(a), -.25), (.1 * math.cos(a), .1 * math.sin(a), -.77)], .018, C("oni2", (.50, .20, .03)))
    [tube([(0, 0, .75), (q * .1, 0, 1.0), (q * .28, 0, 1.2)], .06, C("leaf", (.10, .50, .15))) for q in (-1, 0, 1)]
# 向きを変えて何枚も描く： 名前@開始:終了:きざみ（度）。dial・knob・knobh（手つき）・hand は回転角
import itertools
SPIN = ("dial", "knob", "knobh", "hand")
names = list(P) if A[1] == "all" else A[1].split(",")
for spec in names:
    n, _, rg = spec.partition("@"); vals = [None]
    if rg: a0, a1, st = map(int, rg.split(":")); vals = list(range(a0, a1 + 1, st))
    f, sz = P[n]; pp = int(os.environ.get("PPU", "230"))
    for v in vals:
        tag = n if v is None else "%s_%+03d" % (n, v)
        if v is not None and os.path.exists(os.path.join(OUT, tag + ".png")): continue
        if n in SPIN and v is not None: os.environ["ROT"] = str(v)
        px = int(sz * pp); reset(px, px, SMP); studio(1.15, (0, 0, 0)); sc = bpy.context.scene; sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ.get("TH", "2"))
        if VIVID:                                         # 色をにごらせず、照り返しをくっきり出す
            sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = float(os.environ.get("EXPO", "-.95"))
            sc.world.node_tree.nodes["Background"].inputs[1].default_value = .10
            softbox((-3.2, -9, 7.5), (0, 0, 0), 1.3, 760, (1, 1, 1), .8); softbox((5.5, -7, 5), (0, 0, 0), .7, 260, (1, .96, .9), 3.5); softbox((7, 4, 2), (0, 0, 0), 2.2, 520, (1, .25, .35), 3); softbox((-7, 4, 1), (0, 0, 0), 2.2, 420, (.25, .55, 1), 3)
        else:
            try: sc.view_settings.look = "AgX - Punchy"
            except TypeError: pass
        yaw = -10 if v is None else (0 if n in SPIN else v); el = 42 if n in SPIN else 6
        before = set(bpy.data.objects); f(); e = bpy.data.objects.new("yaw", None); bpy.context.collection.objects.link(e)
        for o in list(bpy.data.objects):
            if o not in before and o is not e and o.parent is None: o.parent = e
        e.rotation_euler = (0, 0, math.radians(yaw)); er = math.radians(el); c = camera((0, -40 * math.cos(er), 40 * math.sin(er)), (0, 0, 0)); c.data.type = "ORTHO"; c.data.ortho_scale = sz; c.data.clip_end = 200
        render(os.path.join(OUT, tag + ".png")); json.dump({"ppu": pp, "ox": px / 2, "oy": px / 2}, open(os.path.join(OUT, "meta_" + tag + ".json"), "w")); print("DONE", tag, flush=True)
