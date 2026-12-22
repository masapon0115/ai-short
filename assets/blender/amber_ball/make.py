"""琥珀色のつやつやの玉1個。管の中を動かす「質問の玉」などに重ねて使う"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import *
out, w, h, s = args(240, 240, 200); reset(w, h, s); studio(1.1, (0, 0, 0))
ball((0, 0, 0), 1, AMBER(), 64)
camera((0, -9, 1.5), (0, 0, 0), 148)
render(out)
