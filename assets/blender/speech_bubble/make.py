"""ゴム風船のような、漫画の3D吹き出し（部品は _bubble.py）
blender -b --python make.py -- 出力.png [幅 高さ サンプル数]   環境変数 LABEL=文字、COL=blue/amber、TIP=しっぽの先 x,z"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *; from _bubble import bubble
out, w, h, s = args(1000, 800, 96); reset(w, h, s); studio(.95, (0, 0, 0))
e = bubble(os.environ.get("LABEL", "Opus 5.6"), os.environ.get("COL", "blue"), tuple(map(float, os.environ.get("TIP", "1.95,-1.45").split(","))))
e.rotation_euler = (0, 0, math.radians(-12)); camera((0, -15, 0), (.15, 0, -.2), 84); render(out)
