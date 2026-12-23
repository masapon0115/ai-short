"""リング型の加速器：ガラスの輪の中を光の玉が走る（輪の中は空。まん中の盤に数字を後から重ねる）"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
out, w, h, s = args(1300, 1300, 96); reset(w, h, s); studio(1.0, (0, 0, 0))
# 正面向きの輪（X-Z平面）。カメラは正面やや上
F = (math.pi / 2, 0, 0); R = 2.5
camera((0, -17, 1.8), (0, .1, 0), 74)
torus((0, 0, 0), R, .3, GLASS(), F)                                     # ガラスの管
torus((0, .42, 0), R, .3, DARKMETAL(), F)                               # 後ろの支えの輪
torus((0, .2, 0), R + .47, .1, STEEL(), F); torus((0, .2, 0), R - .47, .08, STEEL(), F)
torus((0, .1, 0), R + .47, .035, COPPER(), F)
for k in range(12):                                                     # 電磁石：管をはさむ金具とコイル
    t = k * math.pi / 6 + math.pi / 12; c, n = math.cos(t), math.sin(t)
    for d, m, wd in ((0, GUN(), .34), (.0, STEEL(), .12)):
        r = .40 if m.name == "gun" else .43
        o = torus((R * c, 0, R * n), r, .09 if m.name == "gun" else .06, m, (0, -t, 0))
        o.rotation_euler = (0, 0, 0); o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = Vector((-n, 0, c)).to_track_quat("Z", "Y")
    for j in (-1, 1):
        a = t + j * .075
        o = torus((R * math.cos(a), 0, R * math.sin(a)), .37, .05, COPPER())
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((-math.sin(a), 0, math.cos(a))).to_track_quat("Z", "Y")
    b = box(((R + .62) * c, .1, (R + .62) * n), (.34, .5, .42), GUN(), .06, (0, -t, 0))
    screw(((R + .62) * c, -.17, (R + .62) * n), .07, F)
# まん中の表示盤
cyl((0, .35, 0), 1.72, .3, GUN(), .08, F); torus((0, .18, 0), 1.62, .06, STEEL(), F); cyl((0, .2, 0), 1.55, .06, BLACK(), .02, F)
for k in range(6):
    t = k * math.pi / 3; tube([(1.7 * math.cos(t), .4, 1.7 * math.sin(t)), (1.95 * math.cos(t + .08), .5, 1.95 * math.sin(t + .08)), (2.3 * math.cos(t), .45, 2.3 * math.sin(t))], .045, RUBBER())
render(out)
