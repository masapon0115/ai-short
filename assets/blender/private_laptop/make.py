"""ガラスのドームの中で動くノートPC。中に個人カードと錠前、外にハブと、差し込み口から抜けるネット線
blender -b --python make.py -- 出力.png [幅 高さ サンプル数]   環境変数 PULL=0〜1 で抜け具合、PULLS（カンマ区切り）で連番"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *; from _laptop import *
out, w, h, s = args(1500, 1000, 96); reset(w, h, s); studio(1.1, (0, 0, 1.4)); softbox((-3, -7, 4), (0, 0, 1.3), 3, 170)
base(8.0, 4.0); CX = -1.05; BR = mat("brass", (.80, .58, .27), 1, .2)
# ドームの土台と、角丸のガラスケース
box((CX, .05, .10), (5.1, 3.1, .18), STEEL(), .08); box((CX, .05, .20), (4.8, 2.8, .04), GUN(), .02)
g = box((CX, .05, 1.62), (4.62, 2.62, 2.80), GLASS(), .30); m = g.modifiers.new("s", "SOLIDIFY"); m.thickness = .05; m.offset = -1
for q in (-1, 1): box((CX + q * 2.42, -1.2, .25), (.16, .16, .12), BR, .03)
cyl((CX, .05, 3.06), .16, .10, STEEL(), .02); ball((CX, .05, 3.22), .15, BR)
laptop((CX - .45, .10, .22), .92, .10)
# 個人情報カード（顔の印と行）
def card(x, y, z, rz, rx=-.22):
    b = set(bpy.data.objects); P = mat("paper", (.84, .84, .80), 0, .3, coat=.5); I = mat("ink", (.13, .22, .36), 0, .35)
    box((0, 0, .36), (1.02, .035, .68), P, .03); cyl((-.30, -.025, .46), .085, .012, I, .003, X90); box((-.30, -.025, .25), (.25, .012, .16), I, .05)
    for k, v in enumerate((.42, .34, .40)): box((.02 + v / 2, -.025, .52 - k * .14), (v, .012, .045), I, .004)
    return group([o for o in bpy.data.objects if o not in b], (x, y, z), 1, (rx, 0, rz))
card(CX + 1.52, -.05, .24, -.22); card(CX + 1.60, -.45, .24, -.12)
# 錠前（ケースの前）
LX, LY = CX, -1.72
box((LX, LY, .42), (.72, .30, .60), BR, .07); box((LX, LY - .155, .42), (.56, .02, .44), mat("brass2", (.62, .43, .19), 1, .3), .01)
tube([(LX - .22, LY, .70), (LX - .22, LY, .92), (LX, LY, 1.14), (LX + .22, LY, .92), (LX + .22, LY, .70)], .06, STEEL())
cyl((LX, LY - .17, .47), .07, .02, BLACK(), .004, X90); box((LX, LY - .17, .35), (.05, .02, .18), BLACK(), .004)
# ハブと、差し込み口から抜けるコネクター（PULL=0 差さっている 〜 1 抜けて手前に落ちた）
RX, RY = 2.72, .35; PX = RX + .02                                    # PX＝使っている口の位置
box((RX, RY + .5, .42), (2.05, 1.05, .66), mat("shell", (.70, .72, .74), 0, .22, coat=.8), .10); box((RX, RY - .035, .40), (1.72, .02, .40), BLACK(), .01)
HOLE = mat("hole", (.004, .004, .005), 0, .8); FR = mat("frame", (.42, .44, .47), 1, .3)
for k in range(4):
    x = RX - .63 + k * .4333 - .0
    if k == 1: PX = x
    box((x, RY - .048, .39), (.34, .02, .29), FR, .012); box((x, RY - .056, .375), (.27, .02, .20), HOLE, .006); box((x, RY - .056, .485), (.12, .02, .05), HOLE, .004)
for q in (-.75, .75): cyl((RX + q, RY + .92, 1.30), .045, 1.2, BLACK(), .02); cyl((RX + q, RY + .92, .77), .07, .12, GUN(), .01)
BL = mat("lan", (.10, .28, .52), 0, .35, coat=.6); C = mat("clear", (.80, .88, .94), 0, .08, .35, 1.45, coat=1)
def plug(p):
    """コネクター1つと、ケースへ続くケーブル。先端(+x)を口に向ける"""
    b = set(bpy.data.objects); e = p * p * (3 - 2 * p); drop = max(0, (p - .35) / .65) ** 2
    y = RY - .06 - 1.05 * e; z = .375 - .245 * drop; rz = math.pi / 2 + .30 * drop
    box((0, 0, 0), (.42, .25, .19), C, .02); box((-.27, 0, 0), (.20, .20, .17), BL, .04); box((.0, 0, .115), (.32, .08, .025), C, .008, (0, -.10, 0))
    for k in range(8): box((.13, -.084 + k * .024, .092), (.15, .012, .012), BR, .002)
    x = PX - .10 * drop; group([o for o in bpy.data.objects if o not in b], (x, y, z), 1, (0, 0, rz))
    dx, dy = math.cos(rz), math.sin(rz); q = lambda d, zz: (x - dx * d, y - dy * d, zz)
    tube([q(.36, z), q(.62, max(.10, z - .10)), (x - .62, min(y - .55, -1.25) + .18, .09), (CX + 2.95, -.75, .09), (CX + 2.72, -.30, .10), (CX + 2.45, .05, .13)], .058, BL)
    on = p < .12
    for k in range(4): cyl((RX - .63 + k * .4333, RY - .05, .64), .028, .02, mat("on", (.12, .85, .35), emit=2.2) if (k == 1 and on) else GUN(), .004, X90)
    return [o for o in bpy.data.objects if o not in b]
camera((.2, -13.4, 4.6), (0, -.05, 1.35), 55)
P = [float(v) for v in os.environ.get("PULLS", os.environ.get("PULL", "1")).split(",")]
if "BORDER" in os.environ:                                          # ハブのまわりだけ描く（動く版を速く作る）: 左,右,下,上（0〜1）
    r = bpy.context.scene.render; r.use_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = map(float, os.environ["BORDER"].split(",")); r.use_persistent_data = True
for i, p in enumerate(P):
    D = plug(p); render(out if len(P) == 1 else out.replace(".png", f"_{i:02d}.png"))
    for o in D: bpy.data.objects.remove(o, do_unlink=True)
