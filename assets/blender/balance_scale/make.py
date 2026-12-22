"""てんびん：左の皿にハート（安心）、右の皿にこんがらがったコード（不便・めんどう）、まん中の柱にAIチップ"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
out, w, h, s = args(); reset(w, h, s); studio(1.05, (0, 0, 1.8))
X = (math.pi / 2, 0, 0); WHITE = mat("white", (.8, .8, .78), 0, .2, coat=1)
GOLD = mat("goldpin", (.83, .60, .28), 1, .25)
box((0, 0, -.12), (3.4, 1.9, .24), BLACK(), .1); box((0, 0, .01), (3.1, 1.6, .03), DARKMETAL(), .01)
for x in (-1.45, 1.45):
    for y in (-.68, .68): screw((x, y, .04), .05)
cyl((0, 0, .1), .62, .18, STEEL(), .05); cyl((0, 0, .24), .44, .14, GUN(), .04)
cyl((0, 0, 1.75), .13, 3.0, STEEL(), .02); torus((0, 0, .36), .17, .05, COPPER()); torus((0, 0, 2.85), .15, .04, COPPER())
# 梁（はり）と支点
ZB = 3.25
box((0, 0, ZB), (4.7, .12, .15), STEEL(), .05); box((0, -.07, ZB), (4.2, .02, .05), GUN(), .008)
cyl((0, -.02, ZB), .27, .30, GUN(), .04, X); cyl((0, -.19, ZB), .17, .06, STEEL(), .02, X); screw((0, -.23, ZB), .06, X)
ball((0, 0, ZB + .36), .11, STEEL()); cyl((0, 0, ZB + .24), .04, .16, STEEL(), .01)
# 皿とくさり
PX, ZP = 2.25, 1.0
for sx in (-1, 1):
    x = sx * PX
    cyl((x, 0, ZB), .11, .22, GUN(), .03, X); torus((x, 0, ZB - .15), .07, .018, STEEL(), X); ball((x, 0, ZB - .25), .05, STEEL(), 24)
    for k in range(3):
        a = math.radians(90 + 120 * k); p = (x + .84 * math.cos(a), .84 * math.sin(a), ZP + .1); q = (x, 0, ZB - .27)
        for j in range(26):                                    # 輪をつないだくさり
            t = (j + .5) / 26; c = [q[i] + (p[i] - q[i]) * t for i in range(3)]
            o = torus(c, .042, .012, STEEL(), (0, 0, 0)); o.scale = (1, .62, 1)
            o.rotation_mode = "QUATERNION"; d = (Vector(p) - Vector(q)).normalized()
            from mathutils import Quaternion
            o.rotation_quaternion = d.to_track_quat("X", "Z") @ Quaternion((1, 0, 0), math.pi / 2 * (j % 2))
        ball(p, .035, GOLD, 20)
    cyl((x, 0, ZP), .92, .07, STEEL(), .03); torus((x, 0, ZP + .05), .90, .045, STEEL()); cyl((x, 0, ZP + .045), .84, .02, DARKMETAL(), .005)
    cyl((x, 0, ZP - .08), .3, .1, GUN(), .04)
# 左：ハート（安心）
import random
x, z = -PX, ZP + .06
HEART = mat("heart", (.50, .025, .045), 0, .1, coat=1)
def heart_mesh():                                       # ふっくらしたハート（輪郭を奥行き方向に丸くすぼめる）
    N, M = 120, 28; v = []; f = []
    def P(t): return (16 * math.sin(t) ** 3 / 17, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17)
    for i in range(M + 1):
        a = -math.pi / 2 + math.pi * i / M; k = max(.002, math.cos(a)) ** .8
        for j in range(N): px, pz = P(2 * math.pi * j / N); v.append((px * k * .58, .30 * math.sin(a), (pz + .1) * k * .58 - .06))
    for i in range(M):
        for j in range(N): f.append((i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j))
    me = bpy.data.meshes.new("h"); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new("h", me); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); o.select_set(False)
    done(o, HEART); return o
o = heart_mesh(); o.location = (x, 0, z + .80)
cyl((x, 0, z + .03), .34, .07, GUN(), .03); cyl((x, 0, z + .08), .24, .04, STEEL(), .015); cyl((x, 0, z + .19), .04, .24, STEEL(), .005)
# 右：こんがらがったコード（不便・めんどう）
x = PX; rnd = random.Random(7); CORD = mat("cord", (.80, .36, .05), 0, .28, coat=.6)
def tangle(n, r0, rad, m, seed, ends):
    rr = random.Random(seed); pts = []; d = Vector((1, 0, 0))
    for k in range(n):
        d = (d + Vector([rr.gauss(0, 1.0) for _ in range(3)])).normalized(); q = d * r0 * rr.uniform(.72, 1.0)
        pts.append((x + q.x * 1.1, q.y * .8, z + .50 + q.z * .95))
    tube(ends[0] + pts + ends[1], rad, m)
tangle(30, .46, .042, CORD, 3, ([(x + .62, -.42, z + .05), (x + .45, -.45, z + .06)], [(x - .35, -.46, z + .10), (x - .52, -.44, z + .055)]))
tangle(24, .44, .036, BLACK(), 11, ([(x - .1, -.5, z + .04)], [(x + .3, .3, z + .06)]))
R9 = (0, math.radians(90), math.radians(14))                       # 抜けたプラグ
box((x - .60, -.46, z + .07), (.2, .13, .11), BLACK(), .03, (0, 0, math.radians(8)))
for dy in (-.032, .032): box((x - .74, -.48 + dy, z + .07), (.11, .012, .05), GOLD, .004, (0, 0, math.radians(8)))
# まん中：AIチップ
box((0, -.16, 1.72), (.98, .1, .98), mat("pcb", (.03, .13, .11), 0, .3, coat=.6), .03); box((0, -.235, 1.72), (.66, .07, .66), STEEL(), .03); box((0, -.275, 1.72), (.52, .02, .52), BLACK(), .015)
for k in range(9):
    t = -.4 + k * .1
    for a, b in ((t, .515), (t, -.515), (.515, t), (-.515, t)): box((a, -.17, 1.72 + b), (.04, .05, .06) if abs(b) > .5 else (.06, .05, .04), GOLD, .008)
for a in (-.4, .4):
    for b in (-.4, .4): box((a, -.225, 1.72 + b), (.07, .04, .04), COPPER(), .006)
camera((.5, -12.6, 3.1), (0, 0, 1.76), 68)
render(out)
