"""1〜4の目盛りが付いた金属の切りかえダイヤル。針は4。env DIAL=1 で針を1にできる"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
out, w, h, s = args(1500, 1000, 96); reset(w, h, s); studio(1.0, (0, 0, .4))
N = int(os.environ.get("DIAL", "4")); camera((0, -5.4, 11.8), (0, .15, .1), 52)
box((0, 0, -.2), (7.4, 5.0, .4), GUN(), .16); box((0, 0, .02), (7.0, 4.6, .06), DARKMETAL(), .03)
for x in (-3.25, 3.25):
    for y in (-2.05, 2.05): screw((x, y, .08), .1)
cyl((0, -.2, .1), 1.75, .16, BLACK(), .05); torus((0, -.2, .18), 1.72, .06, STEEL())
cyl((0, -.2, .42), 1.15, .56, STEEL(), .1)
for k in range(48):
    t = k * math.pi / 24; box((1.16 * math.cos(t), -.2 + 1.16 * math.sin(t), .40), (.09, .07, .42), STEEL(), .02, (0, 0, t))
cyl((0, -.2, .71), .92, .05, mat("spun", (.7, .71, .73), 1, .22, aniso=.8), .02)
fnt = bpy.data.fonts.load("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc")
A = [math.radians(a) for a in (160, 113, 67, 20)]
lamp = mat("lamp", (1, .55, .14), emit=2.4); off = mat("lampoff", (.12, .13, .15), 0, .2)
for k, a in enumerate(A):
    c, n = math.cos(a), math.sin(a); on = k < N
    cyl((2.0 * c, -.2 + 2.0 * n, .1), .13, .1, STEEL(), .02); ball((2.0 * c, -.2 + 2.0 * n, .15), .09, lamp if on else off, 32)
    t = bpy.data.curves.new("n", "FONT"); t.body = str(k + 1); t.font = fnt; t.size = 1.0; t.extrude = .03; t.bevel_depth = 0; t.align_x = t.align_y = "CENTER"
    o = bpy.data.objects.new("n", t); bpy.context.collection.objects.link(o); o.location = (2.72 * c, -.2 + 2.52 * n, .09)
    t.materials.append(mat("ivory", (.9, .89, .85), 0, .25, coat=.6))
a = A[N - 1]; box((.52 * math.cos(a), -.2 + .52 * math.sin(a), .76), (.72, .12, .07), lamp, .03, (0, 0, a))
render(out)
