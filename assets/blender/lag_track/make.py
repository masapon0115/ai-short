"""レールの上で、先頭のAIチップ（最先端）から、ノートPCが後ろへ一気に下がって止まる。カメラは横から上（鳥瞰）へ
blender -b --python make.py -- 出力.png [幅 高さ サンプル数]     止まった後の1枚
FRAMES=0-40 STEP=1 を付けると動きの連番（30fps・ぶれ付き）を 出力_000.png〜 に描く。POINTS=ファイル.json で、文字を重ねる位置を書き出す"""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *; from _laptop import *
from bpy_extras.object_utils import world_to_camera_view as proj
out, w, h, s = args(1500, 1000, 96); sc = reset(w, h, s); studio(1.7, (0, 0, .6)); softbox((3, -7, 5), (3, 0, .8), 3, 260); softbox((-4, -6, 7), (-4, 0, .5), 3, 260)
N = 40; X0, X1 = 4.0, -4.0; LY, FY = -1.0, 1.0                       # 先頭の位置・止まる位置・2本のレール
GOLD = mat("goldpin", (.83, .60, .28), 1, .22); PCB = mat("pcb", (.03, .13, .11), 0, .3, coat=.6); LT = mat("mark", (.55, .62, .70), 0, .4, emit=.55)
box((0, 0, -.14), (11.4, 4.6, .28), BLACK(), .12); box((0, 0, .005), (11.1, 4.3, .03), DARKMETAL(), .01)
for y in (LY, FY):
    for q in (-.42, .42): box((0, y + q, .06), (10.8, .07, .09), STEEL(), .02)
    for k in range(9):                                               # 進む向きの矢印
        x = -4.4 + k * 1.1
        for q in (-1, 1): box((x, y + q * .10, .025), (.34, .06, .012), LT, .003, (0, 0, -q * .62))
for k in range(12):                                                  # 1か月ごとの目盛り
    x = X0 + (X1 - X0) * k / 11; box((x, 0, .035), (.045, .62 if k in (0, 11) else .34, .03), GOLD if k in (0, 11) else LT, .008)
for x in (-5.35, 5.35):
    for y in (-1.95, 1.95): screw((x, y, .03), .06)
def cart(y):
    b = [box((0, 0, .20), (2.05, 1.30, .12), GUN(), .04), box((0, 0, .27), (1.9, 1.16, .03), STEEL(), .01)]
    for a in (-.7, .7):
        for q in (-.42, .42): b.append(cyl((a, q, .14), .10, .12, COPPER(), .02, X90, 40))
    return b
b0 = set(bpy.data.objects); cart(FY)                                 # 最先端のAIチップ
cyl((0, .1, .33), .46, .10, STEEL(), .03); box((0, .1, .74), (.62, .46, .74), GUN(), .04); box((0, -.14, .74), (.46, .02, .56), STEEL(), .01); Z = 2.02
box((0, .1, Z), (1.62, .14, 1.62), PCB, .04); box((0, 0, Z), (1.08, .10, 1.08), STEEL(), .04); box((0, -.055, Z), (.86, .03, .86), BLACK(), .02)
for k in range(13):
    t = -.66 + k * .11
    for a, b in ((t, .84), (t, -.84), (.84, t), (-.84, t)): box((a, .1, Z + b), (.05, .07, .10) if abs(b) > .8 else (.10, .07, .05), GOLD, .008)
text("AI", (0, -.08, Z), .50, mat("let", (.9, .93, 1), emit=1.0))
group([o for o in bpy.data.objects if o not in b0], (X0, FY, 0))
b0 = set(bpy.data.objects); cart(LY); laptop((0, .02, .28), .66, 0); PC = group([o for o in bpy.data.objects if o not in b0], (X0, LY, 0))
cam = camera((3.4, -9.2, 3.3), (3.55, 0, 1.25), 50); tgt = Vector((0, 0, 0))
def e3(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def state(f):
    t = f / 30; u = min(1, max(0, (t - .22) / .72)); v = 1 - (1 - u) ** 3.2                       # 一気に下がって、すっと止まる
    k = (t - .94) / .30; hop = .10 * math.sin(math.pi * 2 * min(1, k)) * (1 - min(1, k)) if k > 0 else 0
    c = e3((t - .20) / 1.0); A, B = Vector((3.4, -9.2, 3.3)), Vector((0, -12.2, 12.0)); TA, TB = Vector((3.55, 0, 1.25)), Vector((0, -.10, .1))
    return X0 + (X1 - X0) * v - hop, A.lerp(B, c), TA.lerp(TB, c), 50 - 3.0 * c
for f in range(N + 1):
    x, cl, tg, ln = state(f); PC.location.x = x; PC.keyframe_insert("location", frame=f)
    cam.location = cl; q = (tg - cl).to_track_quat("-Z", "Y"); cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = q; cam.data.lens = ln
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f); cam.data.keyframe_insert("lens", frame=f)
if "POINTS" in os.environ:                                           # 文字・寸法線を重ねるための画面上の位置（0〜1、上が0）
    P = {}
    for f in (0, N):
        sc.frame_set(f); x = PC.location.x; dg = bpy.context.evaluated_depsgraph_get()
        q = lambda *a: (lambda v: [round(v.x, 4), round(1 - v.y, 4)])(proj(sc, cam, Vector(a)))
        P[str(f)] = {"pc_top": q(x, LY + .5, 1.55), "ai_top": q(X0, FY, 3.0), "d0": q(X0, -2.0, .03), "d1": q(X1, -2.0, .03), "e0": q(X0, -1.1, .3), "e1": q(X1, -1.7, .3)}
    json.dump(P, open(os.environ["POINTS"], "w"))
if "FRAMES" in os.environ:
    a, b = map(int, os.environ["FRAMES"].split("-")); st = int(os.environ.get("STEP", "1")); r = sc.render; r.use_motion_blur = True; r.motion_blur_shutter = .45; r.use_persistent_data = True
    for f in range(a, b + 1, st): sc.frame_set(f); render(out.replace(".png", f"_{f:03d}.png"))
else: sc.frame_set(N); render(out)
