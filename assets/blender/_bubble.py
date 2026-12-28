"""風船の質感をした漫画の吹き出し。bubble("Opus 5.6", "blue") で原点に作り、親のEmptyを返す（正面は -Y、しっぽの先は tip）"""
from _common import *
from _laptop import group


def bubble(label, col="blue", tip=(1.95, -1.45), up=0.0):
    before = set(bpy.data.objects); TX, TZ = tip; RX, RY, RZ = 1.78, .95, 1.16
    C = {"blue": (.008, .10, .48), "amber": (.80, .17, .002)}[col]; M = mat("rubber_" + col, C, 0, .07, .25, 1.4, coat=1); I = M.node_tree.nodes["Principled BSDF"].inputs
    I["Subsurface Weight"].default_value = .25; I["Subsurface Radius"].default_value = (.5, .5, .5); I["Emission Color"].default_value = (*C, 1); I["Emission Strength"].default_value = .38
    bpy.ops.object.select_all(action="DESELECT"); bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64); b = bpy.context.object; b.scale = (RX, RY, RZ); bpy.ops.object.transform_apply(scale=True); L = [b]
    a0 = math.atan2(TZ / RZ, TX / RX); P0 = Vector((RX * math.cos(a0), 0, RZ * math.sin(a0))) * .66; T = Vector((TX, 0, TZ)); d = T - P0; c = P0 + d * .55 + Vector((-d.z, 0, d.x)).normalized() * d.length * .06
    for k in range(80):                                             # しっぽ：細くなる玉を並べて、本体にとけこませる
        t = k / 79; p = P0 * (1 - t) ** 2 + c * 2 * t * (1 - t) + T * t * t
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=.46 * (1 - t) ** .95 + .02, location=p); L.append(bpy.context.object)
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active = b; bpy.ops.object.join(); b = bpy.context.object
    m = b.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .024; m.use_smooth_shade = True
    m = b.modifiers.new("s", "SMOOTH"); m.iterations = 16; m.factor = .5; b.data.materials.clear(); b.data.materials.append(M)
    f = bpy.data.curves.new("t", "FONT"); f.body = label; f.font = bpy.data.fonts.load("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"); f.size = 1; f.extrude = .03; f.resolution_u = 8
    o = bpy.data.objects.new("t", f); bpy.context.collection.objects.link(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.convert(target="MESH"); o = bpy.context.object
    X = [v.co.x for v in o.data.vertices]; Y = [v.co.y for v in o.data.vertices]; k = 2.4 / (max(X) - min(X)); mx, my = (max(X) + min(X)) / 2, (max(Y) + min(Y)) / 2
    for v in o.data.vertices:                                       # 文字を丸みにそわせる
        x, z = (v.co.x - mx) * k, (v.co.y - my) * k * 1.12 + up; v.co = (x, -RY * math.sqrt(max(0, 1 - (x / RX) ** 2 - (z / RZ) ** 2)) - v.co.z - .02, z)
    o.data.materials.clear(); o.data.materials.append(mat("wh_ink", (.95, .95, .95), 0, .5, emit=.9))
    return group([o for o in bpy.data.objects if o not in before], (0, 0, 0))
