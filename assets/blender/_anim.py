"""アニメーション用の道具。 blender -b --python <名前>/anim.py -- 出力フォルダ 幅 高さ サンプル数 総フレーム数 開始 終了 刻み"""
import sys, os
from _common import *; from _crystal import *


def aargs():
    a = sys.argv[sys.argv.index("--") + 1:]; return a[0], *map(int, a[1:8])


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def group(objs, origin):
    """部品をまとめて動かすための親"""
    e = bpy.data.objects.new("g", None); bpy.context.collection.objects.link(e); e.location = origin; bpy.context.view_layer.update()
    for o in objs: o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted()
    return e


def new_since(before): return [o for o in bpy.data.objects if o not in before]


def play(out, frames, fn, n):
    r = bpy.context.scene.render; r.use_persistent_data = True; bpy.context.scene.cycles.adaptive_threshold = .05; os.makedirs(out, exist_ok=True)
    for f in frames:
        import time; T0 = time.time(); fn(f / n); r.filepath = f"{out}/{f:04d}.png"
        if not os.path.exists(r.filepath): bpy.ops.render.render(write_still=True); print('FR', f, round(time.time() - T0, 1), flush=True)
