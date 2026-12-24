"""クリスタル風の素材と明るい映り込み。_common のあとに読み込む"""
from _common import *


def crystal_world():
    """帯状の白い光と青い影の環境：透明な面にくっきりした映り込みを作る"""
    sc = bpy.context.scene; sc.cycles.film_transparent_glass = False; sc.cycles.max_bounces = 18; sc.cycles.transmission_bounces = 16
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    nt = sc.world.node_tree; N = nt.nodes; L = nt.links.new; bg = N["Background"]; bg.inputs[1].default_value = .85
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (.5, .4, .3)
    w = N.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = .9; w.inputs["Distortion"].default_value = 1.6; w.inputs["Detail"].default_value = 0
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position = .12; e[0].color = (.10, .22, .42, 1); e[1].position = .8; e[1].color = (1, 1, 1, 1); m = e.new(.45); m.color = (.55, .74, .92, 1)
    L(tc.outputs["Generated"], mp.inputs[0]); L(mp.outputs[0], w.inputs["Vector"]); L(w.outputs["Fac"], r.inputs[0]); L(r.outputs[0], bg.inputs[0])


def crystal(name, col, ior=1.5):
    m = mat(name, col, 0, .0, 1, ior, coat=1); return m


ICE = lambda: crystal("ice", (.80, .93, 1)); BLUE = lambda: crystal("blue", (.22, .58, .98)); HONEY = lambda: crystal("honey", (1, .56, .12))
CHROME = lambda: mat("chrome", (.88, .90, .93), 1, .04)


def gem(o, m, bevel=.06):
    """面をなめらかにせず、角を1段だけ落としてカットガラスに見せる"""
    o.modifiers.clear(); done(o, m, smooth=False, bevel=bevel, seg=1); return o


def gbox(loc, size, m, bevel=.06, rot=(0, 0, 0)): return gem(box(loc, size, m, 0, rot), m, bevel)
def gcyl(loc, r, h, m, bevel=.05, v=12, rot=(0, 0, 0)): return gem(cyl(loc, r, h, m, 0, rot, v), m, bevel)
