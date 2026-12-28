"""知識の量くらべ。左＝本でぎっしりの大きな棚、右＝すき間だらけの小さな棚とノートPC
blender -b --python make.py -- 出力.png [幅 高さ サンプル数]   環境変数 FILL=右の棚の埋まり具合(0〜1・既定.3)"""
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *; from _laptop import *
out, w, h, s = args(1500, 1000, 96); reset(w, h, s); studio(1.15, (0, 0, 1.8)); softbox((-2, -8, 4), (0, 0, 1.8), 4, 260); random.seed(5)
base(8.4, 3.0); GO = mat("gilt", (.80, .60, .30), 1, .25); PG = mat("page", (.83, .80, .71), 0, .6)
COL = [(.10, .20, .34), (.30, .09, .08), (.09, .24, .20), (.55, .50, .40), (.16, .17, .21), (.38, .24, .12), (.24, .34, .44)]
def book(x, y, z, t, hh, d, lean=0):
    c = random.randrange(len(COL)); b = set(bpy.data.objects); m = mat(f"bk{c}", COL[c], 0, .42, coat=.25)
    box((0, 0, hh / 2), (t, d, hh), m, min(.018, t * .2)); box((0, .015, hh / 2), (t * .72, d + .002, hh + .008), PG, .003)
    for q in (.16, .84): box((0, -d / 2 - .002, hh * q), (t * 1.01, .008, .018), GO, .002)
    if random.random() < .5: box((0, -d / 2 - .003, hh * .58), (t * .62, .008, hh * .22), GO if c != 3 else COLD, .002)
    return group([o for o in bpy.data.objects if o not in b], (x, y, z), 1, (0, lean, 0))
COLD = mat("cold", (.12, .16, .22), 0, .3)
def shelf(cx, wd, rows, rh, fill, d=.85, y=.25):
    H = rows * rh + .1
    for q in (-1, 1): box((cx + q * (wd / 2 + .05), y, H / 2 + .02), (.10, d + .1, H + .1), STEEL(), .025)
    box((cx, y + d / 2, H / 2), (wd, .04, H), GUN(), .01); box((cx, y, H + .07), (wd + .28, d + .18, .09), STEEL(), .03)
    for r in range(rows):
        z = .06 + r * rh; box((cx, y, z), (wd, d, .07), STEEL(), .015); x = cx - wd / 2 + .03; end = cx + wd / 2 - .03
        if fill < 1: end = x + (wd - .06) * fill * random.uniform(.6, 1.35)
        while True:
            t = random.uniform(.075, .165)
            if x + t > end: break
            book(x + t / 2, y - .08, z + .036, t, rh * random.uniform(.68, .86), d * .74); x += t + .004
        if fill < 1: book(x + .17, y - .08, z + .045, .11, rh * .72, d * .74, -.30)   # 倒れかけの1冊
shelf(-1.75, 3.9, 6, .66, 1)
shelf(3.0, 1.75, 3, .66, float(os.environ.get("FILL", ".3")), y=.45)
laptop((1.18, -.55, .03), .56, .06)
camera((.3, -14, 3.9), (.05, 0, 1.93), 54); render(out)
