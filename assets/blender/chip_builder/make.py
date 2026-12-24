"""ロボットアームが、となりのひと回り大きいAIチップを組み立てる。左から右へ3段"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *; from _crystal import *
out, w, h, s = args(1500, 1000, 96); reset(w, h, s); crystal_world(); studio(.55, (0, 0, 1.2))
camera((0, -14, 5.6), (0, 0, 1.35), 50)
WHITE = ICE(); PCB = BLUE()
GOLD = mat("gold", (.95, .66, .26), 1, .08); lamp = mat("lamp", (1, .5, .12), emit=2.2)
gbox((0, 0, .1), (9.6, 3.6, .2), ICE(), .06); box((0, -1.83, .1), (9, .04, .08), COPPER(), .01)
for x in (-4.6, 4.6):
    for y in (-1.6, 1.6): screw((x, y, .21), .07)
def chip(x, k, on):
    z = .2 + .16; a = 1.25 * k
    gcyl((x, 0, z), a * .72, .3, ICE(), .06, 24); b = z + .15
    gbox((x, 0, b + .07), (a, a, .16), PCB, .05); box((x, 0, b + .2), (a * .62, a * .62, .16), CHROME(), .04)
    gbox((x, 0, b + .36), (a * .46, a * .46, .22), HONEY() if on else BLUE(), .07)
    n = int(6 * k)
    for i in range(n):
        t = (i - (n - 1) / 2) * a * .84 / n
        for q in (-1, 1): box((x + t, q * a * .53, b + .05), (.06, a * .12, .05), GOLD, .01); box((x + q * a * .53, t, b + .05), (a * .12, .06, .05), GOLD, .01)
    for i in (-1, 1):
        for j in (-1, 1): box((x + i * a * .4, j * a * .4, b + .18), (.12, .09, .09), ICE(), .02)
    return b + .47
def seg(p, q, r, m):
    p, q = Vector(p), Vector(q); d = q - p
    o = cyl((p + q) / 2, r, d.length, m, .03); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
def arm(x, tip, k):
    y = 1.15; X = (math.pi / 2, 0, 0)
    cyl((x, y, .35), .38 * k, .32, CHROME(), .05); cyl((x, y, .6), .28 * k, .3, WHITE, .06)
    A = (x, y, .85); C = (x + .12, y - .1, 2.3 * k + .3); D = (tip[0], tip[1] + .12, tip[2] + 1.0)
    for P, r in ((A, .27), (C, .25), (D, .19)): cyl(P, r * k, .5 * k, CHROME(), .04, X); cyl((P[0], P[1] - .27 * k, P[2]), r * .55 * k, .05, HONEY() if P is C else BLUE(), .01, X)
    seg(A, C, .17 * k, WHITE); seg(C, D, .13 * k, WHITE)
    tube([(A[0] - .2, y, .8), (x - .32, y + .1, 1.6 * k), (C[0] - .1, C[1], C[2] + .28), ((C[0] + D[0]) / 2, C[1] - .1, (C[2] + D[2]) / 2 + .34), (D[0], D[1], D[2] + .2)], .035, BLUE())
    seg(D, (tip[0], tip[1], tip[2] + .42), .09 * k, CHROME()); cyl((tip[0], tip[1], tip[2] + .4), .16 * k, .12, CHROME(), .02)
    for q in (-1, 1): box((tip[0] + q * .13 * k, tip[1], tip[2] + .2), (.05, .14, .34), CHROME(), .015)
xs = (-3.55, -.75, 2.85); ks = (.85, 1.3, 1.85); tops = [chip(x, k, i < 2) for i, (x, k) in enumerate(zip(xs, ks))]
arm(-2.45, (xs[1] - .1, -.05, tops[1] + .05), .85)
arm(.75, (xs[2] - .25, -.05, tops[2] + .35), 1.1)
gbox((xs[2] - .25, -.05, tops[2] + .42), (.8, .8, .24), HONEY(), .08)
render(out)
