"""ノートPCの共通部品（ロゴなし）。 laptop((x,y,z), 大きさ, 向き) で置ける。_common のあとに読み込む"""
from _common import *
X90 = (math.pi / 2, 0, 0)


def text(body, loc, size, m, rot=X90, extrude=.01):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = body; cu.size = size; cu.extrude = extrude; cu.align_x = cu.align_y = "CENTER"; cu.materials.append(m)
    o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o


def group(objs, loc, sc=1, rot=(0, 0, 0)):
    """原点で作った部品をまとめて、置き場所・大きさ・向きを決める"""
    e = bpy.data.objects.new("g", None); bpy.context.collection.objects.link(e)
    for o in objs:
        if o.parent is None: o.parent = e
    e.location = loc; e.scale = (sc,) * 3; e.rotation_euler = rot; return e


def laptop(loc=(0, 0, 0), sc=1, rz=0, label="AI", tilt=16, depth=1.0):
    """depth：キーボード側の奥行き（1.0が標準。寄った絵では遠近で長く見えるので .7 くらいにする）"""
    Y = lambda y: .93 - (.93 - y) * depth
    before = set(bpy.data.objects)
    AL = mat("alu", (.56, .58, .61), 1, .27, bump=.03, scale=(6, 6, 6)); KEY = mat("key", (.02, .021, .025), 0, .38, coat=.3); WELL = mat("well", (.05, .052, .058), .6, .45)
    SCR = mat("scr", (.010, .026, .060), 0, .55, emit=1.0); LET = mat("scrlet", (.62, .85, 1), emit=1.7); LN = mat("scrln", (.22, .40, .58), emit=1.1)
    box((0, Y(0), .06), (2.7, 1.86 * depth, .10), AL, .045); box((0, Y(.22), .108), (2.36, .92 * depth, .012), WELL, .004)
    for r in range(6):                                              # キーボード（最下段はスペースキー）
        y = Y(.60 - r * .148); n = 14
        if r < 5:
            for k in range(n): box((-1.09 + k * .1677, y, .122), (.145, (.125 if r else .07) * depth, .026), KEY, .012)
        else:
            for x, w in ((-1.09, .145), (-.92, .145), (-.75, .145), (-.555, .19), (.09, 1.04), (.72, .16), (.89, .145), (1.06, .16)): box((x, y, .122), (w, .125 * depth, .026), KEY, .012)
    box((0, Y(-.60), .109), (1.02, .52 * depth, .008), mat("pad", (.50, .52, .55), 1, .2), .003); box((0, Y(-.925), .10), (.36, .03, .02), GUN(), .008)
    cyl((0, .90, .115), .05, 2.2, GUN(), .01, (0, math.pi / 2, 0))
    L = [box((0, 0, .90), (2.7, .06, 1.74), AL, .04), box((0, -.032, .90), (2.62, .012, 1.66), BLACK(), .02), box((0, -.040, .905), (2.48, .006, 1.52), SCR, .004)]
    L += [cyl((0, -.041, 1.695), .014, .01, GUN(), 0, X90, 24)]
    L += [text(label, (0, -.05, 1.06), .56, LET)]
    for k, w in enumerate((1.5, 1.15, 1.32)): L.append(box((-(1.5 - w) / 2, -.046, .62 - k * .14), (w, .006, .05), LN, .002))
    lid = bpy.data.objects.new("lid", None); bpy.context.collection.objects.link(lid)
    for o in L: o.parent = lid
    lid.location = (0, .90, .115); lid.rotation_euler = (-math.radians(tilt), 0, 0)
    return group([o for o in bpy.data.objects if o not in before], loc, sc, (0, 0, rz))


def base(w, d, m=None):
    box((0, 0, -.12), (w, d, .24), m or BLACK(), .1); box((0, 0, .005), (w - .3, d - .3, .03), DARKMETAL(), .01)
    for x in (-1, 1):
        for y in (-1, 1): screw((x * (w / 2 - .22), y * (d / 2 - .22), .03), .055)
