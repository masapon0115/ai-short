"""動く版：ケースの中でチップが回り、表示が1日から14日まで進む。GO=数え終わる割合"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make.py")).read().replace("render(out)", "")
from _anim import *
out, w, h, s, N, a, b, st = aargs(); OUT = out; sys.argv = [sys.argv[0], "--", "x", str(w), str(h), str(s)]
_rb = []; src = src.replace("def rb(", "def _rb0(").replace("cx = -1.75", "cx = -1.75\ndef rb(*z): _rb0(*z); _rb.append(bpy.context.object)"); src = src.replace('text(os.environ.get("DAYS", "14日"), px, 2.12, 1.3, lamp)', "").replace("lamp if i < 5 else mat(\"lampoff\", (.14, .15, .17), 0, .2), 20)", 'lampoff, 20); DOT.append(bpy.context.object)').replace("for i in range(14): ball", "DOT = []; lampoff = mat('lampoff', (.14, .15, .17), 0, .2)\nfor i in range(14): ball")
exec(src)
g = group(_rb, (cx, 0, 2.0)); NUM = []
for i in range(1, 15): text(f"{i}日", px, 2.12, 1.35, lamp); NUM.append(bpy.context.collection.objects[-1])
GO = float(os.environ.get("GO", ".62"))
def fn(t):
    k = min(14, 1 + int(t / GO * 13.999)); q = ease(t / GO) if t > GO else 0
    for i, o in enumerate(NUM): o.hide_render = i != k - 1; o.scale = (1 + (.12 * math.sin(min(1, (t - GO) / .1) * math.pi) if t > GO else 0),) * 3
    for i, o in enumerate(DOT): o.data.materials[0] = lamp if i < k else lampoff
    g.rotation_euler = (0, 0, .75 * math.sin(2 * math.pi * t * 1.5)); g.location = (cx, 0, 2.0 + .07 * math.sin(2 * math.pi * t * 3))
play(OUT, range(a, b, st), fn, N)
