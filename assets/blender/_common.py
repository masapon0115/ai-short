"""Blender絵の共通部品（スタジオ照明・素材・角丸の箱・ガラス管など）。各フォルダの make.py から読み込む。
使い方: blender -b --python assets/blender/<名前>/make.py -- 出力.png [幅 高さ サンプル数]"""
import bpy, math, sys
from mathutils import Vector


def args(w=1500, h=1000, s=96):
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return (a[0] if a else "/tmp/out.png", *(int(v) for v in (a[1:4] + [w, h, s][len(a[1:4]):])))


def reset(w, h, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device = "CPU"; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02
    c.max_bounces = 14; c.transmission_bounces = 12; c.transparent_max_bounces = 16; c.caustics_refractive = False; c.caustics_reflective = False
    c.sample_clamp_indirect = 4
    try: c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
    except TypeError: c.use_denoising = False; print("denoise: なし")
    sc.render.film_transparent = True; c.film_transparent_glass = True; c.film_transparent_roughness = 0.1
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
    wd.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.6, 0.7, 1)
    wd.node_tree.nodes["Background"].inputs[1].default_value = 0.35
    return sc


def look(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def camera(loc, target, lens=60):
    cd = bpy.data.cameras.new("c"); cd.lens = lens
    o = bpy.data.objects.new("c", cd); bpy.context.collection.objects.link(o)
    o.location = loc; look(o, target); bpy.context.scene.camera = o
    return o


def softbox(loc, target, size, power, col=(1, 1, 1), size_y=None):
    l = bpy.data.lights.new("a", "AREA"); l.energy = power; l.color = col; l.size = size
    if size_y: l.shape = "RECTANGLE"; l.size_y = size_y
    o = bpy.data.objects.new("a", l); bpy.context.collection.objects.link(o); o.location = loc; look(o, target)
    return o


def studio(k=1.0, t=(0, 0, 1)):
    softbox((-6, -5, 7), t, 3.5, 700 * k, (1, .97, .92), 5)
    softbox((7, -3, 5), t, 1.6, 420 * k, (.88, .94, 1), 6)
    softbox((0, 6, 6), t, 7, 520 * k, (.95, .97, 1), 1.5)
    softbox((0, -8, 2), t, 6, 110 * k, (1, 1, 1), 2)


def mat(name, col=(.8, .8, .8), metal=0.0, rough=.3, trans=0.0, ior=1.45, coat=0.0, emit=0.0, aniso=0.0, bump=0.0, scale=(1, 1, 1)):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; I = b.inputs
    I["Base Color"].default_value = (*col, 1); I["Metallic"].default_value = metal; I["Roughness"].default_value = rough
    I["Transmission Weight"].default_value = trans; I["IOR"].default_value = ior; I["Coat Weight"].default_value = coat; I["Coat Roughness"].default_value = .05
    I["Anisotropic"].default_value = aniso
    if emit: I["Emission Color"].default_value = (*col, 1); I["Emission Strength"].default_value = emit
    if bump:                                         # ヘアライン・細かな傷：のっぺりさせない
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); no = nt.nodes.new("ShaderNodeTexNoise")
        mp.inputs["Scale"].default_value = scale; no.inputs["Scale"].default_value = 30; no.inputs["Detail"].default_value = 6
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .01
        r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = max(.03, rough - .08); r.inputs["To Max"].default_value = rough + .12
        L = nt.links.new
        L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], no.inputs["Vector"]); L(no.outputs["Fac"], bp.inputs["Height"])
        L(bp.outputs[0], I["Normal"]); L(no.outputs["Fac"], r.inputs[0]); L(r.outputs[0], I["Roughness"])
    return m


STEEL = lambda: mat("steel", (.62, .64, .67), 1, .24, bump=.12, scale=(1, 1, 14))
DARKMETAL = lambda: mat("dark", (.07, .08, .10), 1, .3, bump=.1, scale=(14, 1, 1))
GUN = lambda: mat("gun", (.20, .22, .26), 1, .28, bump=.1, scale=(12, 1, 1))
COPPER = lambda: mat("copper", (.75, .42, .26), 1, .22)
BLACK = lambda: mat("black", (.015, .016, .02), 0, .22, coat=.8)
RUBBER = lambda: mat("rubber", (.03, .03, .035), 0, .6)
GLASS = lambda: mat("glass", (.97, .99, 1), 0, .02, 1, 1.45)
AMBER = lambda: mat("amber", (.78, .22, .015), 0, .1, .15, 1.45, coat=1)


def done(o, m=None, smooth=True, bevel=0, seg=4):
    if m:
        o.data.materials.clear(); o.data.materials.append(m)
        if m.name == "glass": o.visible_shadow = False      # 管の中の物が影で黒く沈まないように
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = seg; b.limit_method = "ANGLE"
    if smooth and o.type == "MESH":
        for p in o.data.polygons: p.use_smooth = True
        o.data.use_auto_smooth = True; o.data.auto_smooth_angle = math.radians(40)
    return o


def box(loc, size, m, bevel=.04, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object
    o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return done(o, m, bevel=bevel)


def cyl(loc, r, h, m, bevel=.02, rot=(0, 0, 0), v=96):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=v)
    return done(bpy.context.object, m, bevel=bevel)


def torus(loc, R, r, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=96, minor_segments=20)
    return done(bpy.context.object, m)


def ball(loc, r, m, seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    return done(bpy.context.object, m)


def tube(pts, r, m, wall=0.0, cyclic=False):
    """点を通るなめらかな管・配線。wall を付けると中が空の管（ガラス管）"""
    cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 10; cu.resolution_u = 24
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for b, p in zip(sp.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = "AUTO"
    o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o)
    cu.materials.append(m); o.visible_shadow = m.name != "glass"
    if wall:
        s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = wall; s.offset = -1
    for x in [o]: x.select_set(False)
    return o


def screw(loc, r=.05, rot=(0, 0, 0), m=None):
    """六角穴つきボルト"""
    cyl(loc, r, r * .7, m or STEEL(), .01, rot, 32)
    n = Vector((0, 0, 1)); n.rotate(__import__("mathutils").Euler(rot))
    cyl(Vector(loc) + n * r * .3, r * .5, r * .2, BLACK(), 0, rot, 6)


def render(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
