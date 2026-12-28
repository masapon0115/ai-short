"""1台のノートPCから、半透明の分身が幽体離脱のように浮き出て、画面の奥へ一気に離れる。奥行き（z軸）が時間で、床の月の目盛りの上を過去へ進む。カメラは斜め右から空へ登り、手前の本体は大きく見える
blender -b --python make.py -- 出力.png [幅 高さ サンプル数]     止まった後の1枚
FRAMES=0-66 STEP=1 を付けると動きの連番（30fps・ぶれ付き）を 出力_000.png〜 に描く。POINTS=ファイル.json で、文字を重ねる位置を書き出す"""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *; from _laptop import *
from bpy_extras.object_utils import world_to_camera_view as proj
out, w, h, s = args(1500, 1000, 96); sc = reset(w, h, s); studio(1.5, (0, 0, .6)); softbox((10, -3, 5), (4, 0, 1), 3, 520); softbox((9, 4, 4), (4, 1, 1.5), 2, 240); softbox((-3, -7, 8), (-7, 0, .5), 4, 700); softbox((-9, 2, 7), (-6, 0, .5), 4, 300)
N = 66; X0, X1 = 4.0, -7.0; CX = (X0 + X1) / 2                       # 本体の位置・分身が止まる位置（11か月ぶん離れる）
GOLD = mat("goldpin", (.83, .60, .28), 1, .22); LT = mat("mark", (.55, .62, .70), 0, .4, emit=.55)
box((CX + .2, 0, -.14), (15.4, 5.6, .28), BLACK(), .12); box((CX + .2, 0, .005), (15.1, 5.3, .03), DARKMETAL(), .01)
for y in (-1.95, 1.95): box((CX + .2, y, .06), (14.6, .07, .09), STEEL(), .02)
JP = bpy.data.fonts.load("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc")
for k in range(12):
    x = X0 + (X1 - X0) * k / 11
    for y in (-2.28, 2.28): box((x, y, .035), (.07, .46 if k in (0, 11) else .30, .03), GOLD if k in (0, 11) else LT, .008)       # 1か月ごとの目盛り
    if k:                                                            # 床の月：手前が今（12月）、奥へ行くほど過去（1月）
        t = text(f"{12 - k}月", (x + .06, .92, .03), .98, GOLD if k == 11 else LT, (0, 0, math.pi / 2), .006); t.data.font = JP
for x in (CX - 7.05, CX + 7.05):
    for y in (-2.45, 2.45): screw((x, y, .03), .06)
SZ = 1.25
laptop((X0, 0, .03), SZ, math.pi / 2)                                # 本体（最先端）
b0 = set(bpy.data.objects); laptop((0, 0, .0), SZ, math.pi / 2); PC = group([o for o in bpy.data.objects if o not in b0], (X0, 0, .03))
FAC = []                                                             # 分身：同じPCを、青白く透ける素材に置きかえる
def ghost(m):
    n = bpy.data.materials.get("gh_" + m.name)
    if n: return n
    n = m.copy(); n.name = "gh_" + m.name; nt = n.node_tree; O = nt.nodes["Material Output"]; B = nt.nodes["Principled BSDF"]
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (.42, .72, 1, 1); em.inputs[1].default_value = .75; tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    a = nt.nodes.new("ShaderNodeMixShader"); a.inputs[0].default_value = .38; c = nt.nodes.new("ShaderNodeMixShader"); L = nt.links.new
    L(B.outputs[0], a.inputs[1]); L(em.outputs[0], a.inputs[2]); L(tr.outputs[0], c.inputs[1]); L(a.outputs[0], c.inputs[2]); L(c.outputs[0], O.inputs[0]); FAC.append((c.inputs[0], a.inputs[0])); return n
for o in [o for o in bpy.data.objects if o not in b0 and hasattr(o.data, "materials")]:
    for i, m in enumerate(o.data.materials): o.data.materials[i] = ghost(m)
    if o.type == "FONT" : pass
cam = camera((12.2, 0, 2.6), (X0, 0, 1.3), 34)
def e3(x): x = min(1, max(0, x)); return x * x * x * (x * (6 * x - 15) + 10)
def state(f):
    t = f / 30; r = e3((t - .02) / .55); u = min(1, max(0, (t - .42) / .95)); v = u * u * (3 - 2 * u) if u < .35 else None    # すうっと浮いて → ぴゅーん
    v = 1 - (1 - u) ** 3 if u > 0 else 0
    z = .03 + 1.25 * r * (1 - e3((t - .85) / .85)); x = X0 - .22 * r + (X1 - X0 + .22) * v
    c = e3((t - .72) / 1.42); az, el, R = math.radians(27 + 6 * c), math.radians(10 + 21 * c), 7.4 + 1.5 * c
    T = Vector((X0 - .1, .1, 1.25)).lerp(Vector((X0 - 2.3, .55, .85)), c); al = (0 if f == 0 else .30 + .30 * min(1, r)) + .28 * c
    return x, z, .10 * r * (1 - e3((t - .8) / .8)), al, T + Vector((R * math.cos(el) * math.cos(az), R * math.cos(el) * math.sin(az), R * math.sin(el))), T, 34 - 7 * c
for f in range(N + 1):
    x, z, tilt, al, cl, tg, ln = state(f); PC.location = (x, 0, z); PC.rotation_euler = (0, tilt, 0); PC.scale = (1 - .16 * (X0 - x) / (X0 - X1),) * 3; PC.keyframe_insert("scale", frame=f); PC.keyframe_insert("location", frame=f); PC.keyframe_insert("rotation_euler", frame=f)
    for a, b in FAC: a.default_value = al; a.keyframe_insert("default_value", frame=f)
    cam.location = cl; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = (tg - cl).to_track_quat("-Z", "Y"); cam.data.lens = ln
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f); cam.data.keyframe_insert("lens", frame=f)
if "POINTS" in os.environ:                                           # 文字・寸法線を重ねるための画面上の位置（0〜1、上が0）
    P = {}
    for f in (0, N):
        sc.frame_set(f); bpy.context.view_layer.update(); x = PC.location.x
        q = lambda *a: (lambda v: [round(v.x, 4), round(1 - v.y, 4)])(proj(sc, cam, Vector(a)))
        P[str(f)] = {"pc_top": q(x - 1.1, 0, 2.0), "ai_top": q(X0 - 1.25, 0, 2.4), "d0": q(X0, 3.05, 0), "d1": q(X1, 3.05, 0)}
    json.dump(P, open(os.environ["POINTS"], "w"))
if "FRAMES" in os.environ:
    a, b = map(int, os.environ["FRAMES"].split("-")); st = int(os.environ.get("STEP", "1")); r = sc.render; r.use_motion_blur = True; r.motion_blur_shutter = .45; r.use_persistent_data = True
    for f in range(a, b + 1, st): sc.frame_set(f); render(out.replace(".png", f"_{f:03d}.png"))
else: sc.frame_set(N); render(out)
