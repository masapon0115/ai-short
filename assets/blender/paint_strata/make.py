"""塗膜の地層：波形の鋼板（シャッター）の上に、緑・白・青灰・黄の塗膜が重なり、手前へ向かって破れてはがれている"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
from mathutils import noise
out, w, h, s = args(1500, 1100, 72); reset(w, h, s); studio(.62, (0, 0, .4))
camera((-4.4, -10.4, 7.2), (.12, -.1, .2), 53)
LX, LY = 6.4, 4.2
def slat(y):                                             # シャッターの羽根の段差
    u = (y / 1.4) % 1.0
    return .16 * (1 - min(1, abs(u - .5) / .13)) if abs(u - .5) < .13 else 0
def sheet(name, z, edge, m, seed, thick, curl, holes=0.0):
    """edge: 右端の位置。破れた輪郭・ふちのめくれ・小さな穴を付けた薄い膜"""
    nx, ny = 640, 420; vs, fs, idx = [], [], {}
    def e(y): return edge + .42 * noise.noise((y * .9, seed, 0)) + .2 * noise.noise((y * 3.1, seed, 5)) + .035 * noise.noise((y * 9, seed, 9))
    def keep(x, y):
        if x > e(y): return False
        if holes and x > edge - 2.6 and noise.noise((x * 1.5, y * 2.2, seed + 3)) + .3 * noise.noise((x * 6, y * 7, seed)) > .62 - holes: return False
        return True
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = -LX / 2 + LX * i / nx, -LY / 2 + LY * j / ny
            if not keep(x, y): continue
            d = max(0, 1 - (e(y) - x) / .55)
            up = curl * d * d * (.55 + .9 * max(0, noise.noise((y * 1.7, seed, 2)) + .3))
            idx[i, j] = len(vs); vs.append((x - .25 * up, y, z + slat(y) + up + .008 * noise.noise((x * 3, y * 3, seed))))
    for j in range(ny):
        for i in range(nx):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if all(k in idx for k in q): fs.append([idx[k] for k in q])
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = thick; so.offset = 1
    return done(o, m)
P = lambda n, c, r=.42: mat(n, c, 0, r, coat=.22, bump=.10, scale=(.5, 2, 1))
sheet("steel", 0, 9, STEEL(), 1, .10, 0)
sheet("green", .12, 2.35, P("green", (.015, .13, .085)), 11, .09, .22, .10)
sheet("white", .23, 1.15, P("white", (.62, .65, .58)), 23, .09, .30, .08)
sheet("blue", .34, .05, P("blue", (.13, .19, .29)), 37, .09, .34, .06)
sheet("yellow", .45, -1.05, P("yellow", (.72, .43, .03)), 41, .09, .36, .08)
for y in (-1.75, 1.75): screw((2.95, y, .14), .10)
box((0, 0, -.09), (LX + .1, LY + .1, .16), GUN(), .03)
render(out)
