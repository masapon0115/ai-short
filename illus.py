"""場面ごとのオリジナルイラスト（コード描画・2倍解像度で描いて縮小）"""
import math
from PIL import Image, ImageDraw, ImageFont

S2 = 2
IW, IH = 1080 * S2, 680 * S2   # イラスト領域（画面上 y=200〜880）
ROBO = (232, 236, 250)
SCREEN = (28, 32, 62)
CYAN = (120, 220, 255)
ACC = (255, 200, 60)
PINK = (255, 130, 170)
PAPER = (250, 248, 240)
LINE = (190, 196, 215)
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"

def F(sz): return ImageFont.truetype(FONT, sz, index=0)

def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3

def rot(pts, cx, cy, a):
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]

CUR_LT = 0.0          # 場面内の時刻（make_shortが毎フレーム設定）。登場アニメに使う
ENTER_FROM = -1       # 登場方向（-1=左から）

# 気分ごとの動き: (歩く周期, 歩く時間, 歩く範囲)  ※跳ねずに「歩く→止まる→しぐさ」
MOTION = {
    "open":     (3.6, 1.3, 70),
    "think":    (6.0, 1.2, 35),
    "happy":    (4.0, 1.2, 50),
    "confused": (3.0, 0.9, 40),
    "rogue":    (2.6, 1.0, 120),
    "sleep":    (None, 0, 0),
}
WAYS = [0, 1, 0, -1]


# ---- キャラクター（記事に合わせて毎回デザイン。topic.json の "character"） ----
DEFAULT_CHAR = dict(name="ロボ", head=(232, 236, 250), body=(200, 206, 230), limb=(160, 168, 210), joint=(110, 116, 160),
                    face="screen", screen=(28, 32, 62), eye=(120, 220, 255), cheek=(255, 130, 170), accent=(255, 200, 60),
                    hair=(40, 40, 60), round=False, antenna=True, ears=None, extras=[])
CHARS = {
    "robo":   dict(),
    "neko":   dict(name="ニャボ", head=(255, 196, 130), body=(255, 222, 180), limb=(236, 160, 100), joint=(196, 118, 70),
                   screen=(64, 42, 40), eye=(255, 236, 160), cheek=(255, 120, 120), round=True, antenna=False, ears="cat", extras=["whiskers"]),
    "runner": dict(name="ネオン", face="skin", head=(255, 214, 186), body=(36, 36, 60), limb=(60, 60, 96), joint=(255, 60, 200),
                   eye=(40, 40, 60), accent=(255, 60, 200), round=True, antenna=False, extras=["mohawk", "visor", "neon"]),
    "hacker": dict(name="ゼロ", face="skin", head=(240, 200, 170), body=(40, 48, 70), limb=(54, 64, 92), joint=(60, 230, 255),
                   eye=(40, 40, 60), accent=(60, 230, 255), round=True, antenna=False, extras=["hood", "mask", "neon"]),
    "hakase": dict(name="ハカセ", face="skin", head=(250, 214, 186), body=(240, 244, 250), limb=(200, 206, 224), joint=(150, 160, 190),
                   eye=(40, 40, 60), accent=(120, 230, 160), hair=(120, 120, 140), round=True, antenna=False, extras=["hair", "glasses", "coat"]),
    "mint":   dict(name="ミント", head=(160, 232, 214), body=(198, 246, 232), limb=(92, 190, 170), joint=(60, 150, 140),
                   screen=(20, 48, 60), eye=(255, 255, 255), cheek=(255, 150, 170), round=True, antenna=False, extras=["headphones"]),
}
CUR_SPEC = dict(DEFAULT_CHAR)

def set_character(spec):
    """spec: プリセット名(str) か、デザイン指定(dict)。色は [r,g,b]"""
    global CUR_SPEC
    c = dict(DEFAULT_CHAR)
    if isinstance(spec, str):
        c.update(CHARS.get(spec, {}))
    elif isinstance(spec, dict):
        if spec.get("base") in CHARS: c.update(CHARS[spec["base"]])
        for k, v in spec.items():
            c[k] = tuple(int(x) for x in v[:3]) if isinstance(v, list) and len(v) >= 3 and all(isinstance(x, (int, float)) for x in v) and k != "extras" else v
    if c.get("face") == "skin" and "screen" not in (spec if isinstance(spec, dict) else {}):
        c["screen"] = None
    c["extras"] = list(c.get("extras") or [])
    CUR_SPEC = c

def _dark(c, f=0.75): return tuple(int(v * f) for v in c[:3])

def _ears(d, cx, cy, s, t, C):
    e = C.get("ears")
    col, inner = C["head"], C["cheek"]
    if e == "cat":
        for side in (-1, 1):
            bx = cx + side * 110*s
            d.polygon([(bx - 70*s, cy - 110*s), (bx + side * 20*s, cy - 260*s), (bx + 70*s, cy - 110*s)], fill=col)
            d.polygon([(bx - 38*s, cy - 125*s), (bx + side * 14*s, cy - 215*s), (bx + 38*s, cy - 125*s)], fill=inner + (160,))
    elif e == "bunny":
        for side in (-1, 1):
            bx = cx + side * 70*s
            tilt = side * (14 + 6 * math.sin(t * 1.8 + side)) * s
            d.rounded_rectangle((bx - 42*s + tilt, cy - 400*s, bx + 42*s + tilt, cy - 100*s), 42*s, fill=col)
            d.rounded_rectangle((bx - 20*s + tilt, cy - 370*s, bx + 20*s + tilt, cy - 140*s), 20*s, fill=inner + (150,))
    elif e == "bear":
        for side in (-1, 1):
            bx, by = cx + side * 140*s, cy - 140*s
            d.ellipse((bx - 70*s, by - 70*s, bx + 70*s, by + 70*s), fill=col)
            d.ellipse((bx - 38*s, by - 38*s, bx + 38*s, by + 38*s), fill=inner + (150,))

def _back_extras(d, cx, cy, s, t, C):
    """頭の後ろに描くもの"""
    xs = C["extras"]
    if "hood" in xs:
        d.rounded_rectangle((cx - 205*s, cy - 205*s, cx + 205*s, cy + 140*s), 150*s, fill=_dark(C["body"], 0.8))
    if "mohawk" in xs:
        for k in range(-2, 3):
            bx = cx + k * 52*s
            h = (150 - abs(k) * 28) * s
            d.polygon([(bx - 34*s, cy - 140*s), (bx + 8*s * k, cy - 150*s - h), (bx + 34*s, cy - 140*s)], fill=C["accent"])

def _body_extras(d, cx, cy, s, t, C, stage):
    xs = C["extras"]
    if stage == "back" and "cape" in xs:
        sway = math.sin(t * 2) * 20*s
        d.polygon([(cx - 110*s, cy + 120*s), (cx + 110*s, cy + 120*s), (cx + 200*s + sway, cy + 400*s), (cx - 200*s + sway, cy + 400*s)], fill=_dark(C["accent"], 0.8))
    if stage == "front":
        if "coat" in xs:
            d.polygon([(cx - 60*s, cy + 112*s), (cx, cy + 200*s), (cx - 110*s, cy + 290*s), (cx - 118*s, cy + 130*s)], fill=_dark(C["body"], 0.86))
            d.polygon([(cx + 60*s, cy + 112*s), (cx, cy + 200*s), (cx + 110*s, cy + 290*s), (cx + 118*s, cy + 130*s)], fill=_dark(C["body"], 0.86))
        if "tie" in xs:
            d.polygon([(cx - 22*s, cy + 112*s), (cx + 22*s, cy + 112*s), (cx + 14*s, cy + 150*s), (cx + 26*s, cy + 230*s), (cx, cy + 262*s), (cx - 26*s, cy + 230*s), (cx - 14*s, cy + 150*s)], fill=C["accent"])
        if "neon" in xs:
            g = int(170 + 80 * math.sin(t * 4))
            for side in (-1, 1):
                d.line((cx + side * 96*s, cy + 135*s, cx + side * 96*s, cy + 280*s), fill=C["accent"] + (g,), width=int(10*s))
            d.line((cx - 70*s, cy + 282*s, cx + 70*s, cy + 282*s), fill=C["accent"] + (g,), width=int(10*s))

def _extras(d, cx, cy, s, t, C, mode):
    xs = C["extras"]
    ey = cy - 30*s
    acc = (255, 70, 90) if mode == "rogue" else C["accent"]
    if "hair" in xs:
        d.pieslice((cx - 178*s, cy - 200*s, cx + 178*s, cy + 60*s), 180, 360, fill=C["hair"])
        d.polygon([(cx - 170*s, cy - 75*s), (cx - 60*s, cy - 75*s), (cx - 150*s, cy - 10*s)], fill=C["hair"])
    if "cap" in xs:
        d.pieslice((cx - 176*s, cy - 215*s, cx + 176*s, cy + 20*s), 180, 360, fill=acc)
        d.rounded_rectangle((cx - 40*s, cy - 110*s, cx + 250*s, cy - 78*s), 16*s, fill=_dark(acc, 0.8))
    if "crown" in xs:
        pts = [(cx - 120*s, cy - 150*s)]
        for k in range(5):
            pts += [(cx - 120*s + k * 60*s, cy - 260*s if k % 2 == 0 else cy - 200*s)]
        pts += [(cx + 120*s, cy - 150*s)]
        d.polygon(pts, fill=(255, 210, 80))
    if "whiskers" in xs:
        for side in (-1, 1):
            for k in (-1, 0, 1):
                d.line((cx + side * 150*s, cy + 30*s + k * 18*s, cx + side * 215*s, cy + 22*s + k * 30*s), fill=(90, 60, 50), width=int(6*s))
    if "bow" in xs:
        bx, by = cx + 120*s, cy - 150*s
        d.polygon([(bx, by), (bx - 70*s, by - 45*s), (bx - 70*s, by + 45*s)], fill=acc)
        d.polygon([(bx, by), (bx + 70*s, by - 45*s), (bx + 70*s, by + 45*s)], fill=acc)
        d.ellipse((bx - 20*s, by - 20*s, bx + 20*s, by + 20*s), fill=_dark(acc, 0.8))
    if "mask" in xs:
        d.rounded_rectangle((cx - 120*s, cy + 0*s, cx + 120*s, cy + 92*s), 36*s, fill=(40, 44, 62))
        d.line((cx - 60*s, cy + 46*s, cx + 60*s, cy + 46*s), fill=acc, width=int(6*s))
    if "visor" in xs:
        g = 0.5 + 0.5 * math.sin(t * 3)
        d.rounded_rectangle((cx - 158*s, ey - 46*s, cx + 158*s, ey + 46*s), 40*s, fill=acc + (60,))
        d.rounded_rectangle((cx - 146*s, ey - 32*s, cx + 146*s, ey + 32*s), 30*s, fill=(20, 22, 40))
        d.rounded_rectangle((cx - 130*s, ey - 12*s, cx + 130*s, ey + 12*s), 12*s, fill=acc)
        sx = cx - 110*s + 220*s * g
        d.ellipse((sx - 16*s, ey - 16*s, sx + 16*s, ey + 16*s), fill=(255, 255, 255))
    if "glasses" in xs:
        for side in (-1, 1):
            ex = cx + side * 62*s
            d.ellipse((ex - 46*s, ey - 46*s, ex + 46*s, ey + 46*s), outline=(250, 250, 255), width=int(8*s))
        d.line((cx - 16*s, ey, cx + 16*s, ey), fill=(250, 250, 255), width=int(8*s))
    if "headphones" in xs:
        d.arc((cx - 200*s, cy - 250*s, cx + 200*s, cy + 120*s), 190, 350, fill=(70, 80, 110), width=int(26*s))
        for side in (-1, 1):
            hx = cx + side * 185*s
            d.rounded_rectangle((hx - 36*s, cy - 70*s, hx + 36*s, cy + 60*s), 30*s, fill=acc)

# ---- 立体感（ふくらみの陰影・ハイライト・落ち影）-----------------------
import numpy as np
from PIL import ImageFilter

def shade3d(im, r_fine=5, r_broad=22, shadow=True):
    """平らな絵に、左上からの光で粘土・3DCG風のふくらみを付ける"""
    a8 = im.getchannel("A")
    arr = np.asarray(im).astype(np.float32)
    def lit(r, k, div=1):
        src = a8 if div == 1 else a8.resize((im.width // div, im.height // div), Image.BILINEAR)
        h = np.asarray(src.filter(ImageFilter.GaussianBlur(r / div)), np.float32) / 255.0
        gy, gx = np.gradient(h)
        g = (gx * 0.55 + gy * 0.83) * (k / div)
        if div > 1:
            g = np.asarray(Image.fromarray(g).resize(im.size, Image.BILINEAR), np.float32)
        return g
    fine, broad = lit(r_fine, 5.5), lit(r_broad, 20.0, 4)
    sh = np.clip(fine + broad, -0.5, 0.55)[..., None]
    rgb = arr[..., :3] * (1 + sh)
    rgb += np.clip(fine - 0.22, 0, 1)[..., None] * 230           # ツヤ（ハイライト）
    arr[..., :3] = np.clip(rgb, 0, 255)
    out = Image.fromarray(arr.astype(np.uint8), "RGBA")
    if not shadow: return out
    sm = a8.resize((im.width // 4, im.height // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3)).resize(im.size, Image.BILINEAR).point(lambda v: int(v * 0.5))
    base = Image.new("RGBA", im.size, (0, 0, 0, 0))
    base.paste(Image.new("RGBA", im.size, (4, 4, 16, 255)), (14, 18), sm)
    base.alpha_composite(out)
    return base

def _composite(dst, src, x, y):
    x, y = int(x), int(y)
    sx0, sy0 = max(0, -x), max(0, -y)
    sx1, sy1 = min(src.width, dst.width - x), min(src.height, dst.height - y)
    if sx1 <= sx0 or sy1 <= sy0: return
    dst.alpha_composite(src.crop((sx0, sy0, sx1, sy1)), (x + sx0, y + sy0))

def _smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)

def robot(d, cx, cy, s, t, mode="open", tilt=0.0):
    """ロボットを動き付きで描く。mode: open / sleep / happy / confused / think / rogue"""
    C, M, R = MOTION.get(mode, MOTION["open"])
    ss = s * 0.8
    dx, walking, phase, direction = 0.0, 0.0, 0.0, 0
    tt = t + (cx % 997) * 0.003                  # 同じ場面の複数ロボットで動きをずらす
    if C:
        k = int(tt // C); u = tt - k * C
        w0, w1 = WAYS[k % 4] * R * s, WAYS[(k + 1) % 4] * R * s
        f = _smooth(u / M)
        dx = w0 + (w1 - w0) * f
        walking = math.sin(math.pi * min(u / M, 1.0)) ** 0.5 if u < M else 0.0
        phase = (u / M) * 4 * math.pi           # 2歩ぶん
        direction = 1 if w1 > w0 else -1
    if CUR_LT < 1.0:                             # 画面外から歩いて登場
        e = _smooth(CUR_LT / 1.0)
        dx += (1 - e) * 650 * s * ENTER_FROM
        walking = max(walking, 1 - e)
        phase = CUR_LT * 14
        direction = -ENTER_FROM
    dy = -abs(math.sin(phase)) * 9 * ss * walking          # 歩く時の小さな上下
    breath = 1 + 0.012 * math.sin(t * 2.4)                 # 呼吸
    ang = 2.0 * math.sin(t * 0.7) * (1 - walking) + 2.0 * math.sin(phase) * walking   # 重心移動
    if mode == "rogue":
        ang += 6 * direction                    # 前のめりで進む
    if mode == "sleep":
        ang = 3 * math.sin(t * 0.8)
    pose = dict(walking=walking, phase=phase, t=t)
    lw, lh = int(800 * ss) + 60, int(1000 * ss) + 60
    foot = lh - 40
    layer = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer, "RGBA")
    _robot_body(ld, lw / 2, foot - 310 * ss, s, t, mode, pose)
    if abs(breath - 1) > 0.004:
        nw, nh = lw, int(lh * breath)
        layer = layer.resize((nw, nh), Image.BILINEAR)
        foot = foot * breath; lh = nh
    if abs(ang) > 0.3:
        layer = layer.rotate(ang, resample=Image.BILINEAR, center=(lw / 2, foot))
    gx, gy = cx + dx, cy + 310 * ss + 14 * ss
    d.ellipse((gx - 170 * ss, gy - 26 * ss, gx + 170 * ss, gy + 26 * ss), fill=(6, 6, 20, 110))
    _composite(d._image, layer, cx + dx - lw / 2, cy + 310 * ss + dy - foot)
    return cy

def _head_angle(mode, t, walking):
    if mode == "think":    return 12 + 4 * math.sin(t * 0.6)
    if mode == "confused": return 16 * math.sin(t * 1.1)
    if mode == "happy":    return 8 * math.sin(t * 2.0)
    if mode == "sleep":    return 14 + 3 * math.sin(t * 0.8)          # こっくり
    if mode == "rogue":    return -4 + 3 * math.sin(t * 1.5)
    nod = 4 * max(0.0, math.sin(t * 1.3)) ** 6                          # ときどき軽くうなずく
    return 5 * math.sin(t * 0.9) * (1 - walking) + nod

def _robot_body(d, cx, cy, s, t, mode="open", pose=None):
    pose = pose or dict(walking=0.0, phase=0.0, t=t)
    walking, phase = pose["walking"], pose["phase"]
    s = s * 0.8                      # 手足が枠に収まるよう全体を少し小さく
    cy = cy - 110 * s
    C = CUR_SPEC
    ROBO, LIMB, JOINT, SCREEN, CYAN, PINK = C["head"], C["limb"], C["joint"], C["screen"], C["eye"], C["cheek"]
    ACC = C["accent"]
    _body_extras(d, cx, cy, s, t, C, "back")
    # 脚（歩く時は左右交互に持ち上げる）
    for side in (-1, 1):
        lx = cx + side * 60*s
        lift = max(0.0, math.sin(phase) * side) * 26 * s * walking
        d.rounded_rectangle((lx - 24*s, cy + 280*s - lift, lx + 24*s, cy + 390*s - lift), 20*s, fill=LIMB)
        d.ellipse((lx - 22*s, cy + 315*s - lift, lx + 22*s, cy + 345*s - lift), fill=JOINT)
        d.rounded_rectangle((lx - 50*s + side*14*s, cy + 375*s - lift, lx + 50*s + side*14*s, cy + 420*s - lift), 22*s, fill=ROBO)
    # 体
    d.rounded_rectangle((cx - 120*s, cy + 110*s, cx + 120*s, cy + 300*s), 50*s, fill=C["body"])
    core = (120, 110, 160) if mode == "sleep" else ((255, 70, 90) if mode == "rogue" else ACC)
    if not ({"coat", "tie"} & set(C["extras"])):
        d.ellipse((cx - 40*s, cy + 170*s, cx + 40*s, cy + 250*s), fill=core)
    _body_extras(d, cx, cy, s, t, C, "front")
    # 腕（歩く時は脚と反対の腕を振る）
    swing = math.sin(phase) * 0.5 * walking
    for side in (-1, 1):
        sx, sy = cx + side * 128*s, cy + 145*s
        base = side * -0.28 + 0.04 * math.sin(t * 1.2 + side)
        if mode == "happy" and side == 1:
            ang = -2.6 + math.sin(t * 7) * 0.35 * (1 - walking) + walking * 2.3   # 立ち止まって手を振る
        elif mode in ("confused", "think") and side == 1 and walking < 0.5:
            continue                                                             # 頭に手を当てる腕は頭の後で描く
        elif mode in ("confused", "think") and side == 1:
            ang = base - swing
        elif mode == "think" and side == -1:
            ang = 0.55 * (1 - walking) + (base + swing) * walking               # 腕を組むように
        elif mode == "sleep":
            ang = side * -0.1
        elif mode == "rogue":
            ang = side * -0.7 - swing * side * 0.6                               # 身構えて進む
        else:
            ang = base - swing * side * side + (swing if side == -1 else -swing)
        L = 130 * s
        ex, ey = sx - math.sin(ang) * L, sy + math.cos(ang) * L
        d.line((sx, sy, ex, ey), fill=LIMB, width=int(40*s))
        d.ellipse((sx - 26*s, sy - 26*s, sx + 26*s, sy + 26*s), fill=JOINT)
        d.ellipse((ex - 32*s, ey - 32*s, ex + 32*s, ey + 32*s), fill=ROBO)
    # 頭は別レイヤーに描いて首を軸に傾ける
    body_d = d
    hl = Image.new("RGBA", d._image.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(hl, "RGBA")
    # 頭（耳・アンテナ → 頭 → 顔の画面）
    _back_extras(d, cx, cy, s, t, C)
    _ears(d, cx, cy, s, t, C)
    if C.get("antenna"):
        d.line((cx, cy - 150*s, cx, cy - 210*s), fill=ROBO, width=int(14*s))
        g = 0.0 if mode == "sleep" else (0.5 + 0.5 * math.sin(t * 3.2)) ** 2      # ふわっと点滅
        lamp = (255, 70, 90) if mode == "rogue" else ACC
        off = (150, 140, 190)
        d.ellipse((cx - 26*s, cy - 250*s, cx + 26*s, cy - 198*s), fill=tuple(int(off[j] + (lamp[j] - off[j]) * g) for j in range(3)))
    rr = 150*s if C.get("round") else 70*s
    d.rounded_rectangle((cx - 170*s, cy - 160*s, cx + 170*s, cy + 110*s), rr, fill=ROBO)
    if SCREEN:
        d.rounded_rectangle((cx - 135*s, cy - 120*s, cx + 135*s, cy + 75*s), rr * 0.72, fill=SCREEN)
    ey = cy - 30*s
    for side in (-1, 1):
        ex = cx + side * 62*s
        if mode == "rogue":
            tl, tr = (ey - 24*s, ey - 2*s) if side == -1 else (ey - 2*s, ey - 24*s)
            d.ellipse((ex - 55*s, ey - 45*s, ex + 55*s, ey + 50*s), fill=(255, 60, 80, 45))
            d.polygon([(ex - 30*s, tl), (ex + 30*s, tr), (ex + 26*s, ey + 22*s), (ex - 26*s, ey + 22*s)], fill=(255, 70, 90))
        elif mode == "sleep":
            d.arc((ex - 34*s, ey - 20*s, ex + 34*s, ey + 30*s), 20, 160, fill=CYAN, width=int(10*s))
        elif mode == "happy":
            d.arc((ex - 34*s, ey - 10*s, ex + 34*s, ey + 50*s), 200, 340, fill=CYAN, width=int(12*s))
        else:
            h = 46*s if (t * 1.0) % 3.2 > 0.12 else 6*s
            d.rounded_rectangle((ex - 22*s, ey - h/2, ex + 22*s, ey + h/2), 20*s, fill=CYAN)
    # 口・ほっぺ
    if mode == "rogue":
        d.line((cx - 34*s, cy + 44*s, cx + 34*s, cy + 30*s), fill=(255, 70, 90), width=int(8*s))
    elif mode == "happy":
        d.chord((cx - 40*s, cy + 10*s, cx + 40*s, cy + 60*s), 0, 180, fill=CYAN)
    elif mode == "confused":
        d.line((cx - 30*s, cy + 40*s, cx - 10*s, cy + 30*s, cx + 10*s, cy + 40*s, cx + 30*s, cy + 30*s), fill=CYAN, width=int(8*s))
    elif mode == "sleep":
        d.ellipse((cx - 14*s, cy + 28*s, cx + 14*s, cy + 52*s), outline=CYAN, width=int(6*s))
    elif mode == "think":
        d.line((cx - 26*s, cy + 38*s, cx + 26*s, cy + 38*s), fill=CYAN, width=int(8*s))
    else:
        d.arc((cx - 30*s, cy + 10*s, cx + 30*s, cy + 50*s), 20, 160, fill=CYAN, width=int(8*s))
    if mode != "rogue":
        for side in (-1, 1):
            d.ellipse((cx + side*105*s - 18*s, cy + 20*s, cx + side*105*s + 18*s, cy + 44*s), fill=PINK + (140,))
    _extras(d, cx, cy, s, t, C, mode)
    hang = _head_angle(mode, t, walking)
    if mode in ("think", "confused"):
        hang = -abs(hang)                       # 手を当てている側へ首をかしげる
    bb = hl.getbbox()
    if bb:
        head = hl.crop(bb)
        if abs(hang) > 0.3:
            pad = int(max(head.size) * 0.25)
            big = Image.new("RGBA", (head.width + 2 * pad, head.height + 2 * pad), (0, 0, 0, 0))
            big.paste(head, (pad, pad))
            pivot = (cx - bb[0] + pad, cy + 110*s - bb[1] + pad)
            head = big.rotate(hang, resample=Image.BILINEAR, center=pivot)
            _composite(body_d._image, head, bb[0] - pad, bb[1] - pad)
        else:
            _composite(body_d._image, head, bb[0], bb[1])
    if mode in ("confused", "think") and walking < 0.5:
        # ひじを曲げて頭に手を当てる（困った時は頭をかく）
        sx, sy = cx + 128*s, cy + 145*s
        wob = (10 * math.sin(t * 9) if mode == "confused" else 3 * math.sin(t * 1.5)) * s
        mx, my = cx + 220*s, cy + 40*s                     # ひじ
        hx, hy = cx + 172*s + wob * 0.5, cy - 100*s + wob   # 手（頭の右上あたり）
        body_d.line((sx, sy, mx, my), fill=LIMB, width=int(40*s))
        body_d.line((mx, my, hx, hy), fill=LIMB, width=int(36*s))
        body_d.ellipse((sx - 26*s, sy - 26*s, sx + 26*s, sy + 26*s), fill=JOINT)
        body_d.ellipse((mx - 22*s, my - 22*s, mx + 22*s, my + 22*s), fill=JOINT)
        body_d.ellipse((hx - 32*s, hy - 32*s, hx + 32*s, hy + 32*s), fill=ROBO)
    return cy

def paper(d, cx, cy, s, a, alpha=255):
    w, h = 130*s, 165*s
    pts = rot([(cx - w/2, cy - h/2), (cx + w/2, cy - h/2), (cx + w/2, cy + h/2), (cx - w/2, cy + h/2)], cx, cy, a)
    d.polygon(pts, fill=PAPER + (alpha,))
    for k in range(4):
        y = cy - h/2 + 40*s + k * 30*s
        l = rot([(cx - w/2 + 22*s, y), (cx + w/2 - 22*s - (30*s if k == 3 else 0), y)], cx, cy, a)
        d.line(l, fill=LINE + (alpha,), width=int(8*s))

def zzz(d, x, y, t, s=1.0):
    f = F(int(70 * s))
    for k in range(3):
        ph = (t * 0.6 + k / 3) % 1
        a = int(255 * math.sin(ph * math.pi))
        d.text((x + ph * 120 + k * 10, y - ph * 220), "Z", font=F(int((50 + 30 * ph) * s)), fill=CYAN + (a,))

def moon(d, x, y, r, t):
    lay = Image.new("RGBA", (int(r*2+4), int(r*2+4)), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.ellipse((2, 2, 2 + r*2, 2 + r*2), fill=(255, 230, 150, 255))
    ld.ellipse((2 + r*0.45, 2 - r*0.15, 2 + r*2.45, 2 + r*1.85), fill=(0, 0, 0, 0))
    d._image.alpha_composite(lay, (int(x - r), int(y - r)))

def stars(d, t, n=14, seed=3):
    import random
    rnd = random.Random(seed)
    for k in range(n):
        x, y = rnd.uniform(80, IW - 80), rnd.uniform(60, IH * 0.55)
        a = int(140 + 110 * math.sin(t * 2 + k))
        r = rnd.uniform(6, 12)
        d.polygon([(x, y - r*2.2), (x + r*0.6, y - r*0.6), (x + r*2.2, y), (x + r*0.6, y + r*0.6),
                   (x, y + r*2.2), (x - r*0.6, y + r*0.6), (x - r*2.2, y), (x - r*0.6, y - r*0.6)], fill=(255, 240, 180, a))

def bubble(d, x0, y0, x1, y1, alpha=255):
    d.rounded_rectangle((x0, y0, x1, y1), 50, fill=(255, 255, 255, alpha))
    d.polygon([(x0 + 80, y1 - 2), (x0 + 150, y1 - 2), (x0 + 60, y1 + 70)], fill=(255, 255, 255, alpha))

def bulb(d, cx, cy, s, t):
    g = 0.5 + 0.5 * math.sin(t * 4)
    d.ellipse((cx - 90*s, cy - 90*s, cx + 90*s, cy + 90*s), fill=(255, 220, 100, int(60 + 60 * g)))
    d.ellipse((cx - 55*s, cy - 60*s, cx + 55*s, cy + 50*s), fill=ACC)
    d.rectangle((cx - 28*s, cy + 45*s, cx + 28*s, cy + 85*s), fill=(200, 206, 230))

def brain(d, cx, cy, s, t):
    col = (255, 160, 200)
    for (dx, dy, r) in [(-70, -30, 80), (0, -60, 85), (70, -30, 80), (-50, 40, 75), (50, 40, 75), (0, 20, 80)]:
        d.ellipse((cx + dx*s - r*s, cy + dy*s - r*s, cx + dx*s + r*s, cy + dy*s + r*s), fill=col)
    d.line((cx, cy - 130*s, cx, cy + 100*s), fill=(220, 110, 160), width=int(8*s))
    for k in range(5):
        a = t * 1.5 + k * 1.256
        x, y = cx + math.cos(a) * 220*s, cy + math.sin(a) * 160*s
        r = 14*s * (0.7 + 0.3 * math.sin(t * 5 + k))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 240, 180))

def draw(idx, lt, gt):
    """場面 idx, 場面内時刻 lt, 全体時刻 gt → 1080x680 RGBA"""
    im = Image.new("RGBA", (IW, IH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    cx, cy = IW / 2, IH * 0.52
    if idx == 0:   # 眠るロボット＋ひらめき
        stars(d, gt); moon(d, IW - 330, 230, 110, gt)
        robot(d, cx, cy + 40, 1.6, gt, "sleep")
        zzz(d, cx + 230, cy - 250, gt, 1.4)
        e = ease((lt - 0.6) / 0.5)
        if e > 0:
            bubble(d, cx - 640, 90, cx - 300, 380, int(255 * e))
            bulb(d, cx - 470, 225, 1.1 * e, gt)
    elif idx == 1:  # ロボットとノート
        robot(d, cx - 250, cy + 40, 1.5, gt, "open")
        for k in range(3):
            paper(d, cx + 330 + k * 30, cy + 40 - k * 20, 1.8, -0.15 + k * 0.12)
        e = ease((lt - 0.9) / 0.5)
        if e > 0:
            brain(d, cx + 360, cy - 330, 0.9 * e, gt)
    elif idx == 2:  # 忘れる→メモ
        robot(d, cx - 300, cy + 40, 1.5, gt, "confused" if lt < 1.4 else "open")
        a = max(0.0, 1 - lt / 1.2)
        if a > 0:
            bubble(d, cx - 100, 80, cx + 500, 360, int(255 * a))
            d.text((cx + 20, 140), "会話の内容…", font=F(90), fill=(40, 40, 70, int(255 * a)))
        e = ease((lt - 1.5) / 0.6)
        if e > 0:
            paper(d, cx + 330, cy + 60 - (1 - e) * 200, 2.6, 0.08 * math.sin(gt * 2), int(255 * e))
            d.line((cx + 440, cy - 60, cx + 560, cy - 230), fill=(255, 200, 60, int(255 * e)), width=26)
    elif idx == 3:  # 散らかるメモ
        robot(d, cx, cy + 90, 1.3, gt, "confused")
        import random
        rnd = random.Random(11)
        for k in range(11):
            ang0 = rnd.uniform(0, 6.28)
            rad = rnd.uniform(420, 820)
            e = ease((lt - k * 0.12) / 0.6)
            if e <= 0: continue
            a = ang0 + gt * 0.25 * (1 if k % 2 else -1)
            x, y = cx + math.cos(a) * rad * e * 1.1, cy - 80 + math.sin(a) * rad * 0.55 * e
            paper(d, x, y, 1.3, gt * (0.8 if k % 2 else -0.7) + k)
        f = F(140)
        for k, (qx, qy) in enumerate([(cx - 330, cy - 420), (cx + 250, cy - 470)]):
            d.text((qx, qy + math.sin(gt * 3 + k) * 20), "?", font=f, fill=ACC)
    elif idx == 4:  # dreaming：寝ながら整理
        stars(d, gt, 18, 5); moon(d, 300, 220, 100, gt)
        robot(d, cx - 260, cy + 60, 1.4, gt, "sleep")
        zzz(d, cx - 50, cy - 220, gt, 1.2)
        import random
        rnd = random.Random(21)
        for k in range(8):
            sx, sy = rnd.uniform(cx - 300, IW - 150), rnd.uniform(150, IH - 150)
            sa = rnd.uniform(-1.5, 1.5)
            e = ease((lt - 1.0 - k * 0.25) / 0.9)
            tx, ty = cx + 470, cy + 260 - k * 26
            x, y = sx + (tx - sx) * e, sy + (ty - sy) * e
            paper(d, x, y, 1.5, sa * (1 - e))
        if lt > 3.2:
            g = ease((lt - 3.2) / 0.4)
            d.text((cx + 600, cy - 60), "✓", font=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", int(200 * g) + 1, index=0), fill=(120, 230, 160))
    elif idx == 5:  # 人間も寝ている間に記憶整理
        stars(d, gt, 16, 8); moon(d, IW - 300, 200, 100, gt)
        # ベッドと布団
        d.rounded_rectangle((cx - 620, cy + 150, cx + 620, cy + 330), 40, fill=(90, 80, 150))
        d.rounded_rectangle((cx - 560, cy + 60, cx - 300, cy + 170), 50, fill=(240, 240, 250))
        d.ellipse((cx - 520, cy - 40, cx - 340, cy + 120), fill=(255, 220, 190))
        d.arc((cx - 490, cy + 10, cx - 450, cy + 40), 20, 160, fill=(80, 60, 60), width=8)
        d.arc((cx - 410, cy + 10, cx - 370, cy + 40), 20, 160, fill=(80, 60, 60), width=8)
        d.rounded_rectangle((cx - 330, cy + 70, cx + 600, cy + 200), 60, fill=(150, 170, 255))
        zzz(d, cx - 350, cy - 120, gt, 1.2)
        e = ease((lt - 0.5) / 0.6)
        if e > 0:
            brain(d, cx + 250, cy - 260, 1.0 * e, gt)
    elif idx == 6:  # 成績アップ
        robot(d, cx - 420, cy + 60, 1.3, gt, "happy")
        base = cy + 330
        for k, hgt in enumerate([0.35, 0.5, 0.95]):
            e = ease((lt - 0.3 - k * 0.3) / 0.6)
            x = cx + 20 + k * 260
            col = ACC if k == 2 else (150, 170, 230)
            d.rounded_rectangle((x, base - 700 * hgt * e, x + 190, base), 24, fill=col)
        e = ease((lt - 1.4) / 0.6)
        if e > 0:
            d.line((cx + 60, base - 320, cx + 360, base - 420, cx + 640, base - 720 * e), fill=(255, 255, 255, int(255 * e)), width=22)
            tx, ty = cx + 640, base - 720 * e
            d.polygon([(tx, ty - 60), (tx - 50, ty + 20), (tx + 50, ty + 20)], fill=(255, 255, 255, int(255 * e)))
    elif idx == 7:  # 呼びかけ
        robot(d, cx - 250, cy + 60, 1.5, gt, "happy")
        for k in range(3):
            e = ease((lt - 0.6 - k * 0.35) / 0.5)
            if e <= 0: continue
            y = 120 + k * 230 + math.sin(gt * 2 + k) * 12
            x0 = cx + 120 + (k % 2) * 80
            bubble(d, x0, y, x0 + 520, y + 150, int(235 * e))
            for j in range(3):
                d.ellipse((x0 + 140 + j * 110, y + 55, x0 + 180 + j * 110, y + 95), fill=(120, 130, 170, int(255 * e)))
    return im.resize((1080, 680), Image.LANCZOS)
