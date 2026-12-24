"""ガラスケースの中で待つAIチップと「14日」の表示板。DAYS で文字を変えられる"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *; from _crystal import *
out, w, h, s = args(1500, 1000, 128); reset(w, h, s); crystal_world(); studio(.55, (0, 0, 1.6))
camera((0, -13.5, 3.9), (0, 0, 1.8), 54)
PCB = BLUE(); GOLD = mat("gold", (.95, .66, .26), 1, .08); lamp = mat("lamp", (1, .5, .12), emit=2.4)
gbox((0, 0, .3), (7.6, 3.2, .6), ICE(), .12)
for x in (-3.55, 3.55):
    for y in (-1.35, 1.35): screw((x, y, .61), .08)
cx = -1.75
cyl((cx, 0, .7), 1.5, .2, CHROME(), .05); torus((cx, 0, .82), 1.42, .05, COPPER()); cyl((cx, 0, 1.0), .5, .5, CHROME(), .05)
def rb(loc, size, m, b=.03): 
    o = box((0, 0, 0), size, m, b); bpy.context.view_layer.objects.active = o; R = __import__("mathutils").Euler((math.radians(62), 0, math.radians(14))).to_matrix(); o.rotation_euler = R.to_euler(); o.location = Vector((cx, 0, 2.0)) + R @ Vector(loc)
rb((0, 0, 0), (1.45, 1.45, .13), PCB); rb((0, 0, .13), (.92, .92, .14), CHROME(), .04); rb((0, 0, .27), (.68, .68, .2), HONEY(), .06)
for i in range(9):
    t = (i - 4) * .145
    for q in (-1, 1): rb((t, q * .78, 0), (.06, .16, .05), GOLD, .01); rb((q * .78, t, 0), (.16, .06, .05), GOLD, .01)
for i in (-1, 1):
    for j in (-1, 1): rb((i * .59, j * .59, .1), (.13, .1, .09), ICE(), .015)
cyl((cx, 0, 1.3), .1, .35, CHROME(), .02)
# ガラスのふた
bpy.ops.mesh.primitive_cylinder_add(radius=1.32, depth=2.5, location=(cx, 0, 2.05), vertices=128, end_fill_type="NOTHING"); o = bpy.context.object; sm = o.modifiers.new("s", "SOLIDIFY"); sm.thickness = .05; done(o, GLASS())
cyl((cx, 0, 3.35), 1.38, .12, CHROME(), .04); cyl((cx, 0, 3.5), .2, .22, COPPER(), .05)
# 表示板
px = 1.95
for q in (-1, 1): cyl((px + q * .95, .1, .85), .09, .6, CHROME(), .02)
box((px, 0, 2.05), (2.9, .42, 2.0), BLUE(), .1); box((px, -.215, 2.05), (2.6, .04, 1.7), mat("panel", (.01, .05, .16), 0, .03, coat=1), .05)
for q in (-1, 1):
    for z in (1.17, 2.93): screw((px + q * 1.36, -.22, z), .05, (math.pi / 2, 0, 0))
f = bpy.data.fonts.load("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc")
def text(t, x, z, size, m):
    c = bpy.data.curves.new("t", "FONT"); c.body = t; c.font = f; c.size = size; c.extrude = .03; c.bevel_depth = .008; c.align_x = "CENTER"; c.align_y = "CENTER"
    o = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(o); o.location = (x, -.27, z); o.rotation_euler = (math.pi / 2, 0, 0); c.materials.append(m)
text(os.environ.get("DAYS", "14日"), px, 2.12, 1.3, lamp)
for i in range(14): ball((px + (i - 6.5) * .17, -.25, 1.33), .045, lamp if i < 5 else mat("lampoff", (.14, .15, .17), 0, .2), 20)
tube([(cx + 1.3, .5, .75), (0, 1.0, .75), (px - .4, .5, .8), (px - .4, .2, 1.1)], .06, BLUE())
render(out)
