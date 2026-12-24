"""手前に人の駒6つ、後ろにAIロボットの駒60体（10倍）"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *; from _crystal import *
out, w, h, s = args(1500, 1000, 96); reset(w, h, s); crystal_world(); studio(.55, (0, 0, .8))
camera((0, -13.5, 7.6), (0, .15, .45), 46)
WHITE = BLUE(); eye = mat("eye", (1, 1, 1), emit=2.0); HUM = HONEY()
gbox((0, 1.0, -.12), (10.4, 6.0, .24), ICE(), .07); gbox((0, -2.6, -.12), (6.6, 1.15, .24), ICE(), .07)
for x in (-5, 5):
    for y in (-1.8, 3.8): screw((x, y, .01), .08)
def bot(x, y):
    cyl((x, y, .05), .27, .1, CHROME(), .03, v=32); box((x, y, .33), (.42, .32, .42), WHITE, .08)
    cyl((x, y, .57), .07, .1, CHROME(), 0, v=20); box((x, y, .80), (.52, .40, .38), WHITE, .12)
    box((x, y - .19, .80), (.40, .05, .22), mat("visor", (.01, .05, .16), 0, .03, coat=1), .02)
    for q in (-1, 1): ball((x + q * .095, y - .218, .81), .036, eye, 14); cyl((x + q * .28, y, .8), .07, .07, CHROME(), .01, (0, math.pi / 2, 0), 20); cyl((x + q * .27, y, .33), .055, .34, CHROME(), .02, v=16)
    cyl((x, y, 1.05), .014, .16, CHROME(), 0, v=10); ball((x, y, 1.14), .04, COPPER(), 14)
def man(x, y):
    cyl((x, y, .06), .32, .12, CHROME(), .03, v=48)
    bpy.ops.mesh.primitive_cone_add(radius1=.29, radius2=.13, depth=.72, location=(x, y, .48), vertices=64); done(bpy.context.object, HUM, bevel=.05)
    torus((x, y, .84), .14, .04, HUM); ball((x, y, 1.06), .235, HUM)
for r in range(5):
    for c in range(12): bot((c - 5.5) * .83, -1.25 + r * 1.12)
for i in range(6): man((i - 2.5) * 1.0, -2.6)
render(out)
