"""漫画の吹き出しを、ぷっくりした3Dにした物。丸の途中から、三角のしっぽがピュッと出る
blender -b --python make.py -- 出力.png [幅 高さ サンプル数]   環境変数 LABEL=文字、COL=blue/amber（文字の色）、TIP=しっぽの先 x,z"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
out, w, h, s = args(1000, 800, 96); reset(w, h, s); studio(.95, (0, 0, 0))
C = {"blue": (.008, .10, .40), "amber": (.68, .15, .0)}[os.environ.get("COL", "blue")]; TX, TZ = map(float, os.environ.get("TIP", "2.5,-1.75").split(","))
RX, RY, RZ = 2.0, .55, 1.06; M = mat("bubble", (.90, .91, .92), 0, .18, coat=1); I = M.node_tree.nodes["Principled BSDF"].inputs; I["Emission Color"].default_value = (1, 1, 1, 1); I["Emission Strength"].default_value = .22
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64); b = bpy.context.object; b.scale = (RX, RY, RZ); bpy.ops.object.transform_apply(scale=True); L = [b]
a0 = math.atan2(TZ / RZ, TX / RX); P0 = Vector((RX * math.cos(a0), 0, RZ * math.sin(a0))) * .74; T = Vector((TX, 0, TZ)); d = T - P0; c = P0 + d * .55 + Vector((-d.z, 0, d.x)).normalized() * d.length * .07
for k in range(90):                                                 # しっぽ：だんだん細くなる玉を並べて、1つの形にとけこませる
    t = k / 89; p = P0 * (1 - t) ** 2 + c * 2 * t * (1 - t) + T * t * t; r = .40 * (1 - t) ** .92 + .018
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=r, location=p); L.append(bpy.context.object); L[-1].scale.y = .75
for o in L: o.select_set(True)
bpy.context.view_layer.objects.active = b; bpy.ops.object.join(); b = bpy.context.object
m = b.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .022; m.use_smooth_shade = True
m = b.modifiers.new("s", "SMOOTH"); m.iterations = 14; m.factor = .5; b.data.materials.clear(); b.data.materials.append(M)
def surf(x, z): return RY * math.sqrt(max(0, 1 - (x / RX) ** 2 - (z / RZ) ** 2))
f = bpy.data.curves.new("t", "FONT"); f.body = os.environ.get("LABEL", "Opus 5.6"); f.font = bpy.data.fonts.load("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"); f.size = 1; f.extrude = .03; f.resolution_u = 8
o = bpy.data.objects.new("t", f); bpy.context.collection.objects.link(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.convert(target="MESH"); o = bpy.context.object
X = [v.co.x for v in o.data.vertices]; Y = [v.co.y for v in o.data.vertices]; k = 3.25 / (max(X) - min(X)); mx, my = (max(X) + min(X)) / 2, (max(Y) + min(Y)) / 2
for v in o.data.vertices: x, z = (v.co.x - mx) * k, (v.co.y - my) * k; v.co = (x, -surf(x, z) - v.co.z - .015, z)      # 文字を丸みにそわせる
o.data.materials.clear(); o.data.materials.append(mat("ink", C, 0, .55))
e = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(e); b.parent = o.parent = e; e.rotation_euler = (math.radians(-5), 0, math.radians(10))
camera((0, -15, 0), (.25, 0, -.25), 76); render(out)
