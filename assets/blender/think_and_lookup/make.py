"""まん中にノートPC、左に回る歯車（考える仕事）、右に地球と虫めがね（ネットで確認）
blender -b --python make.py -- 出力.png [幅 高さ サンプル数]"""
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *; from _laptop import *
out, w, h, s = args(1500, 1000, 96); reset(w, h, s); studio(1.1, (0, 0, 1.5)); softbox((-2, -8, 4), (0, 0, 1.5), 4, 220)
base(8.8, 3.6); BR = mat("brass", (.80, .58, .27), 1, .2)
laptop((0, -.05, .03), 1.0, 0)
def gear(x, y, z, r, n, m, rot0=0, th=.24):
    b = set(bpy.data.objects); torus((0, 0, 0), r * .80, r * .13, m); cyl((0, 0, 0), r * .30, th * 1.25, m, .02)
    o = cyl((0, 0, 0), r * .86, th * .55, m, .02); 
    for k in range(n):
        a = 2 * math.pi * k / n; box((math.cos(a) * r * .97, math.sin(a) * r * .97, 0), (r * .22, 2 * math.pi * r / n * .46, th), m, .02, (0, 0, a))
    for k in range(6):
        a = 2 * math.pi * k / 6 + .3; cyl((math.cos(a) * r * .54, math.sin(a) * r * .54, th * .28), r * .13, .03, DARKMETAL(), .008)
    cyl((0, 0, th * .7), r * .15, .08, COPPER(), .015); screw((0, 0, th * .7 + .06), r * .08)
    return group([o for o in bpy.data.objects if o not in b], (x, y, z), 1, (math.pi / 2, rot0, 0))
box((-3.0, .45, 1.25), (1.9, .10, 2.4), GUN(), .06)
for x in (-3.80, -2.2):
    for z in (.25, 2.28): screw((x, .39, z), .05, X90)
gear(-3.22, .12, 1.02, .66, 16, STEEL()); gear(-2.60, .12, 1.93, .40, 10, BR, .16); gear(-3.55, .12, 2.02, .27, 8, COPPER(), .2)
# 地球（ガラスの海に、金属の緯線・経線）と虫めがね
GX, GZ = 2.95, 1.42; SEA = mat("sea", (.05, .20, .36), 0, .08, .25, 1.45, coat=1)
ball((GX, .35, GZ), .92, SEA, 96); cyl((GX, .35, .09), .55, .12, STEEL(), .04); cyl((GX, .35, .30), .07, .40, STEEL(), .01)
for k in range(6): torus((GX, .35, GZ), .925, .012, STEEL(), (math.pi / 2, 0, k * math.pi / 6))
for a in (-50, -25, 0, 25, 50): torus((GX, .35, GZ + .92 * math.sin(math.radians(a))), .925 * math.cos(math.radians(a)), .012, STEEL())
random.seed(3)
for k in range(26):                                                  # つながる拠点
    a, e = random.uniform(-2.9, -.25), random.uniform(-.9, 1.1); ball((GX + .935 * math.cos(e) * math.cos(a), .35 + .935 * math.cos(e) * math.sin(a), GZ + .935 * math.sin(e)), .032, BR, 20)
MX, MZ, MY = 2.72, 1.22, -1.0
torus((MX, MY, MZ), .52, .06, STEEL(), X90); torus((MX, MY - .02, MZ), .46, .02, BR, X90)
cyl((MX, MY, MZ), .47, .05, GLASS(), .02, X90)
d = Vector((.74, 0, -.68)); a = math.atan2(d.x, d.z)
cyl(Vector((MX, MY, MZ)) + d * .66, .06, .16, BR, .01, (0, a, 0)); cyl(Vector((MX, MY, MZ)) + d * 1.10, .095, .78, BLACK(), .04, (0, a, 0)); cyl(Vector((MX, MY, MZ)) + d * 1.50, .10, .06, STEEL(), .015, (0, a, 0))
camera((0, -14, 4.3), (0, 0, 1.28), 52); render(out)
