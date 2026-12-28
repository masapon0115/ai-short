"""名前入りの、つやつやの3D風船と矢印。矢印の向きを変えて、物を指せる
blender -b --python make.py -- 出力.png [幅 高さ サンプル数]   環境変数 LABEL=文字、COL=blue/amber、ANG=矢印の向き（度。0=右、-90=下）"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
out, w, h, s = args(1000, 800, 96); reset(w, h, s); studio(1.0, (0, 0, 0)); [bpy.data.objects.remove(l) for l in list(bpy.data.objects) if l.location.y < -7];   # 正面の光は文字に映りこむので消す
if 1: softbox((-2.5, -6, 5), (0, 0, .3), 2.2, 330)
COL = {"blue": (.03, .20, .50), "amber": (.80, .30, .02)}[os.environ.get("COL", "blue")]; A = math.radians(float(os.environ.get("ANG", "-40")))
M = mat("balloon", COL, 0, .12, .12, 1.45, coat=1); M.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = .15
RX, RY, RZ = 2.0, .95, 1.08; n = 2.5                                  # 横長にふくらんだ形
b = ball((0, 0, 0), 1, M, 128)
def f(v, r): return math.copysign(abs(v) ** (2 / n), v) * r
for v in b.data.vertices:
    x, y, z = v.co; k = (abs(x) ** n + abs(z) ** n + abs(y) ** n) ** (-1 / n); v.co = (x * k * RX, y * k * RY, z * k * RZ)
def surf(x, z): return RY * max(0, 1 - abs(x / RX) ** n - abs(z / RZ) ** n) ** (1 / n)
cu = bpy.data.curves.new("t", "FONT"); cu.body = os.environ.get("LABEL", "Opus 5.6"); cu.font = bpy.data.fonts.load("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"); cu.size = .86; cu.align_x = cu.align_y = "CENTER"; cu.extrude = .035; cu.resolution_u = 6
o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target="MESH"); o = bpy.context.object
X = [v.co.x for v in o.data.vertices]; Y = [v.co.y for v in o.data.vertices]; k = 3.3 / (max(X) - min(X)); mx, my = (max(X) + min(X)) / 2, (max(Y) + min(Y)) / 2
for v in o.data.vertices: x, z = (v.co.x - mx) * k, (v.co.y - my) * k - .02; v.co = (x, -surf(x, z) - v.co.z, z)      # 文字を丸みにそわせる
o.data.materials.clear(); o.data.materials.append(mat("wh", (.93, .94, .95), 0, .25, coat=.6, emit=.35))
dx, dz = math.cos(A), math.sin(A); r0 = 1 / (abs(dx / RX) ** n + abs(dz / RZ) ** n) ** (1 / n); rot = (0, math.pi / 2 - A, 0)
P = lambda r: (dx * r, 0, dz * r)
cyl(P(r0 + .02), .17, .16, M, .05, rot); torus(P(r0 + .10), .15, .05, M, rot)                     # 風船の口
cyl(P(r0 + .34), .14, .50, M, .03, rot)                                                          # 矢印
bpy.ops.mesh.primitive_cone_add(radius1=.44, radius2=.0, depth=.74, location=P(r0 + .90), rotation=rot, vertices=96); done(bpy.context.object, M, bevel=.05)
camera((0, -15, 1.0), (0, 0, 0), 74); render(out)
