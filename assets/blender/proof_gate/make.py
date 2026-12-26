"""「安全の証拠」がそろうと開くゲート。左に証拠の書類、まん中にAIチップ、奥に金属の扉
blender -b --python make.py -- 出力.png [幅 高さ サンプル数]   環境変数 OPEN=扉の開き(0〜1) / OPENS=カンマ区切りで連番
DOC=0 で書類なし（ゲートがまん中に来る） / LABEL=チップの文字（既定 AI） / LAMP=amber で待機中の琥珀色のランプ"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
out, w, h, s = args(1500, 1000, 96); reset(w, h, s); studio(1.1, (0, 0, 1.6)); softbox((-3, -7, 4), (0, 0, 1.5), 3, 200)
OP = [float(v) for v in os.environ.get("OPENS", os.environ.get("OPEN", "1")).split(",")]
X = (math.pi / 2, 0, 0); GOLD = mat("goldpin", (.83, .60, .28), 1, .22); PCB = mat("pcb", (.03, .13, .11), 0, .3, coat=.6)
PAPER = mat("paper", (.86, .85, .80), 0, .35, coat=.4); INK = mat("ink", (.10, .13, .20), 0, .4); GRN = mat("grn", (.03, .38, .17), 0, .15, coat=1)
box((0, .1, -.12), (6.4, 3.0, .24), BLACK(), .1); box((0, .1, .01), (6.1, 2.7, .03), DARKMETAL(), .01)
for x in (-2.95, 2.95):
    for y in (-1.15, 1.35): screw((x, y, .04), .055)
DOC = os.environ.get("DOC", "1") == "1"; GX, GY = (.95 if DOC else 0), .75                                     # ゲートの中心
for q in (-1, 1):
    box((GX + q * 1.62, GY, 1.65), (.50, .62, 3.3), STEEL(), .06); box((GX + q * 1.62, GY - .33, 1.65), (.26, .05, 2.8), GUN(), .02)
    for z in (.35, 1.0, 1.65, 2.3, 2.95): screw((GX + q * 1.62, GY - .37, z), .055, X)
    cyl((GX + q * 1.62, GY, 3.36), .17, .12, COPPER(), .03)
    tube([(GX + q * 1.95, GY - .1, .1), (GX + q * 2.0, GY - .15, 1.0), (GX + q * 1.92, GY - .1, 2.2), (GX + q * 1.62, GY - .1, 3.42)], .035, RUBBER())
box((GX, GY, 3.12), (2.9, .56, .46), STEEL(), .06); box((GX, GY - .30, 3.12), (1.5, .05, .26), BLACK(), .02)
LAMP = mat("lamp", (1, .42, .05) if os.environ.get("LAMP") == "amber" else (.10, .85, .38), emit=2.2)
for k in range(5): cyl((GX - .48 + k * .24, GY - .335, 3.12), .055, .03, LAMP, .008, X, 32)
# AIチップ（扉の前に立つ）
CX, CY = GX, -.35
cyl((CX, CY, .07), .50, .10, STEEL(), .03); cyl((CX, CY, .20), .09, .22, GUN(), .01)
box((CX, CY, .92), (1.22, .11, 1.22), PCB, .03); box((CX, CY - .08, .92), (.80, .08, .80), STEEL(), .03); box((CX, CY - .125, .92), (.62, .02, .62), BLACK(), .015)
for k in range(11):
    t = -.5 + k * .1
    for a, b in ((t, .635), (t, -.635), (.635, t), (-.635, t)): box((CX + a, CY, .92 + b), (.045, .06, .08) if abs(b) > .6 else (.08, .06, .045), GOLD, .008)
cu = bpy.data.curves.new("t", "FONT"); cu.body = os.environ.get("LABEL", "AI"); cu.size = .36 if len(cu.body) < 3 else .23; cu.extrude = .012; cu.align_x = "CENTER"; cu.align_y = "CENTER"
o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o); o.location = (CX, CY - .14, .92); o.rotation_euler = X; cu.materials.append(mat("let", (.75, .78, .82), 1, .2))
# 証拠の書類（重なった紙・クリップ・緑のチェック）
def sheet(x, y, z, r, top):
    p = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(p); p.location = (x, y, z); p.rotation_euler = (math.radians(-12), 0, r); q = []
    q.append(box((0, 0, 0), (1.42, .03, 1.92), PAPER, .012))
    if top:
        q.append(box((0, -.02, .70), (.86, .012, .10), INK, .004))
        for k in range(6): q.append(box((-.10 + (.06 if k % 2 else 0), -.02, .44 - k * .17), (.98 if k % 2 == 0 else .86, .012, .045), INK, .004))
        q.append(box((0, -.03, .94), (.46, .09, .16), STEEL(), .03)); q.append(cyl((0, -.05, 1.04), .07, .08, GUN(), .01, X))
        q.append(cyl((.42, -.05, -.62), .34, .07, GRN, .025, X)); q.append(torus((.42, -.085, -.62), .29, .018, GOLD, X))
        q.append(tube([(.27, -.11, -.62), (.38, -.11, -.74), (.58, -.11, -.48)], .035, mat("wh", (.9, .9, .88), 0, .2, coat=1)))
        q[-1].data.splines[0].bezier_points[1].handle_left_type = q[-1].data.splines[0].bezier_points[1].handle_right_type = "VECTOR"
    for a in q: a.parent = p
if DOC:
    sheet(-1.98, -.02, 1.20, .16, False); sheet(-2.03, -.12, 1.18, .08, False); sheet(-2.08, -.24, 1.16, .0, True)
    box((-2.08, -.18, .13), (1.7, .7, .18), GUN(), .04); box((-2.08, -.46, .22), (1.7, .08, .16), STEEL(), .02)
    tube([(-1.2, .0, .08), (-.9, .3, .09), (-.85, .7, .09)], .04, RUBBER())
camera((-.5, -13.2, 3.5), (-.02, .1, 1.60), 63)
for i, a in enumerate(OP):
    D = []
    for q in (-1, 1):                                  # 左右に開く扉（ストライプと取っ手）
        x = GX + q * (.69 + a * .92); m = DARKMETAL()
        D.append(box((x, GY + .02, 1.47), (1.36, .20, 2.80), GUN(), .03)); D.append(box((x, GY - .09, 1.47), (1.08, .04, 2.46), STEEL(), .02))
        for z in (.55, 1.47, 2.39): D.append(box((x, GY - .125, z), (1.0, .03, .07), DARKMETAL(), .01))
        D.append(box((x - q * .40, GY - .15, 1.47), (.08, .08, .62), COPPER(), .02))
    render(out if len(OP) == 1 else out.replace(".png", f"_{i:02d}.png"))
    for o in D: bpy.data.objects.remove(o, do_unlink=True)
