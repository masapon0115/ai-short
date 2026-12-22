#!/usr/bin/env python3
"""AI最前線 ショート：話題JSON（topic.json）から縦型ショート動画を作る

使い方:
  python3 make_short.py topic.json --out out.mp4 [--voice-dir DIR] [--frames]
    --voice-dir : voice00.mp3, voice01.mp3 ... があれば、声の長さに合わせて尺を調整して音声を合成
    --frames    : 動画を作らず、確認用の静止画（各場面の見せ場）だけ書き出す

実写風：場面に "photo": "photos/p1.jpg" を書くと、イラストの代わりに写真カードを出す
  （写真は photo.py で取得。同名 .json の credit が写真の右下に入る。パスは topic.json からの相対）
"""
import argparse, json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import illus, parts
from background import Background

W, H, FPS = 1080, 1920, 30
FONT_DIR = "/usr/share/fonts/opentype/noto"
FB = f"{FONT_DIR}/NotoSansCJK-Black.ttc"
FM = f"{FONT_DIR}/NotoSansCJK-Medium.ttc"
FR = f"{FONT_DIR}/NotoSansCJK-Regular.ttc"
COLORS = {"white": (245, 246, 250), "acc": (255, 200, 60), "acc2": (120, 210, 255), "muted": (170, 176, 200),
          "red": (255, 90, 110), "green": (120, 230, 160)}
WHITE, ACC, MUTED = COLORS["white"], COLORS["acc"], COLORS["muted"]
VOICE_LEAD = 0.3
# スマホの YouTube ショートで画面に重なる所を避ける（安全な範囲）：
#   2026-12-23 に実際のスマホ（縦長の画面）のスクリーンショットで測った値（動画の座標）：
#   上 y<205 は戻る・検索ボタン、下 y>1415 はアカウント名・タイトル、右 x>905 の y>1000 はいいね等のボタン、
#   左右は約40pxずつ画面の外に切れる
SAFE_L, SAFE_R = 60, 880                 # 見出し・字幕はこの横幅に収める
SAFE_CX = (SAFE_L + SAFE_R) // 2         # 見出し・字幕の中心（右のボタンを避けて少し左寄せ）
SAFE_TOP, SAFE_BOTTOM = 215, 1400         # 文字はこの高さの間に収める
BADGE_Y = SAFE_TOP                       # 番組名と日付の札（写真・イラストの枠の上）
CAP_Y = 1160                             # 字幕の上端（3行＋出典でも SAFE_BOTTOM より上で終わる位置）
HEAD_Y = 880                             # 見出しの1行目の上端（写真・イラストのすぐ下）

def font(path, size): return ImageFont.truetype(path, size, index=0)

def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3

def ease_io(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)

def back(x, k=1.9):
    """行き過ぎてから戻る（アニメの「ぽんっ」）"""
    x = min(max(x, 0.0), 1.0) - 1
    return 1 + (k + 1) * x ** 3 + k * x ** 2

TRANS = 0.42       # 場面の切り替え（秒）
TEXT_DELAY = 0.22  # 切り替え時、前の文字が消えてから次の文字を出すまで（秒）

def mix_rgba(a, b, f):
    """2枚の透明レイヤーを、乗算済みアルファで正しく混ぜる（重なる部分が透けない）"""
    A = np.asarray(a, np.float32) / 255.0
    B = np.asarray(b, np.float32) / 255.0
    pa, pb = A[..., :3] * A[..., 3:], B[..., :3] * B[..., 3:]
    al = A[..., 3:] * (1 - f) + B[..., 3:] * f
    rgb = (pa * (1 - f) + pb * f) / np.maximum(al, 1e-4)
    out = np.concatenate([rgb, al], axis=2)
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")

def with_alpha(im, a):
    if a >= 0.999: return im
    if a <= 0.001: return Image.new("RGBA", im.size, (0, 0, 0, 0))
    r, g, b, al = im.split()
    return Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * a))))

def text_layer(txt, path, size, color, maxw=W - 60):
    f = font(path, size)
    l, t, r, b = f.getbbox(txt)
    im = Image.new("RGBA", (r - l + 20, b - t + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - l, 10 - t), txt, font=f, fill=color + (255,))
    if im.width > maxw:                         # はみ出す見出しは自動で縮める
        k = maxw / im.width
        im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    return im

def badge_layer(name, date):
    """「AIニュース　2026.12.01」の小さな札"""
    f1, f2 = font(FB, 30), font(FM, 28)
    w = int(f1.getlength(name) + (f2.getlength(date) + 18 if date else 0)) + 36
    im = Image.new("RGBA", (w, 50), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 49), 25, fill=(10, 10, 24, 190))
    d.text((18, 6), name, font=f1, fill=ACC + (255,))
    if date:
        d.text((18 + f1.getlength(name) + 18, 9), date, font=f2, fill=(220, 222, 235, 255))
    return im

def wrap(txt, f, maxw):
    if "\n" in txt:                                   # 字幕の中の \n は、そこで必ず改行する
        return [ln for part in txt.split("\n") for ln in wrap(part, f, maxw)]
    lines, cur = [], ""
    for ch in txt:
        if f.getlength(cur + ch) > maxw and ch not in "、。？！」）":
            cut = max(cur.rfind("、"), cur.rfind("。"), cur.rfind("？"))
            if cut >= len(cur) - 9 and cut > 0:
                lines.append(cur[:cut + 1]); cur = cur[cut + 1:] + ch
            else:
                lines.append(cur); cur = ch
        else:
            cur += ch
    if cur: lines.append(cur)
    if len(lines) > 1 and len(lines[-1]) <= 3:
        lines[-1] = lines[-2][-4:] + lines[-1]; lines[-2] = lines[-2][:-4]
    return lines

def caption_layer(txt):
    f = font(FM, 42)
    lines = wrap(txt, f, SAFE_R - SAFE_L - 40)
    lh = 56
    box = Image.new("RGBA", (SAFE_R - SAFE_L, lh * len(lines) + 34), (0, 0, 0, 0))
    d = ImageDraw.Draw(box)
    d.rounded_rectangle((0, 0, box.width - 1, box.height - 1), 28, fill=(8, 8, 20, 205))
    for i, ln in enumerate(lines):
        d.text(((box.width - f.getlength(ln)) / 2, 12 + i * lh), ln, font=f, fill=WHITE + (255,))
    return box

from music import make_music   # シネマティック・アンビエントのBGM（music.py）

def probe(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True, check=True).stdout)

def encode_mail(src, dst, target_mb=2.9):
    """メール添付用の小さい版（720x1280）。2パスで target_mb 以下に収める"""
    dur = probe(src)
    total_k = target_mb * 8 * 1024 * 0.93 / dur          # 余裕を少し残す
    a_k = 64
    v_k = max(150, int(total_k - a_k))
    log = os.path.join(os.path.dirname(os.path.abspath(dst)), "x264pass")
    base = ["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", "scale=720:1280:flags=lanczos",
            "-c:v", "libx264", "-preset", "slow", "-b:v", f"{v_k}k", "-pix_fmt", "yuv420p", "-passlogfile", log]
    subprocess.run(base + ["-pass", "1", "-an", "-f", "mp4", os.devnull], check=True)
    subprocess.run(base + ["-pass", "2", "-c:a", "aac", "-b:a", f"{a_k}k", "-movflags", "+faststart", dst], check=True)
    for ext in ("-0.log", "-0.log.mbtree"):
        try: os.remove(log + ext)
        except OSError: pass
    print("mail", round(os.path.getsize(dst) / 1e6, 2), "MB", dst)

PHOTO_BOX = (60, 275, 1020, 868)      # 写真カードの位置（イラスト枠とほぼ同じ。下の見出しと重ならない）

def load_photo(path, fx=0.5, fy=0.5):
    """写真とクレジットを読み込み、カードより少し大きめ（ズーム用）に切り抜いておく。fx/fy は見せたい所（0〜1）"""
    x0, y0, x1, y1 = PHOTO_BOX
    bw, bh = x1 - x0, y1 - y0
    im = Image.open(path).convert("RGB")
    k = max(bw * 1.16 / im.width, bh * 1.16 / im.height)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    cl = ""
    js = os.path.splitext(path)[0] + ".json"
    if os.path.exists(js):
        cl = json.load(open(js, encoding="utf-8")).get("credit", "")
    return {"im": im, "credit": text_layer(cl, FR, 22, (235, 236, 240)) if cl else None, "fx": fx, "fy": fy}

def photo_card(ph, lt, dur, k, raw=False):
    """写真をゆっくり寄りながら少し横に流す（ケン・バーンズ）。角丸・影・下にクレジット"""
    x0, y0, x1, y1 = PHOTO_BOX
    bw, bh = x1 - x0, y1 - y0
    im = ph["im"]
    u = min(1.0, max(0.0, lt / max(1.0, dur)))
    z = 1.0 + 0.06 * u if k % 2 == 0 else 1.06 - 0.06 * u          # 寄る場面と引く場面を交互に
    cw, ch = bw * 1.12 / z, bh * 1.12 / z
    pan = (u - 0.5) * (1 if k % 2 == 0 else -1)
    fx, fy = ph.get("fx", 0.5), ph.get("fy", 0.5)
    cx = min(im.width - cw / 2, max(cw / 2, im.width * fx + pan * (im.width - cw) * 0.5))
    cy = min(im.height - ch / 2, max(ch / 2, im.height * fy))
    crop = im.resize((bw, bh), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    card = crop.convert("RGBA")
    g = Image.new("L", (1, bh))                                     # 下の方を少し暗くしてクレジットを読みやすく
    for yy in range(bh): g.putpixel((0, yy), int(170 * max(0.0, (yy - bh * 0.78) / (bh * 0.22)) ** 1.5))
    dark = Image.new("RGBA", (bw, bh), (0, 0, 0, 255)); dark.putalpha(g.resize((bw, bh)))
    card.alpha_composite(dark)
    if ph["credit"] is not None:
        c = ph["credit"]
        card.alpha_composite(c, (bw - c.width - 22, bh - c.height - 16))
    mask = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, bw - 1, bh - 1), 34, fill=255)
    card.putalpha(mask)
    if raw:
        ImageDraw.Draw(card).rounded_rectangle((0, 0, bw - 1, bh - 1), 34, outline=(255, 255, 255, 90), width=3)
        return card
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 6, y0 + 14, x1 + 6, y1 + 14), 34, fill=(0, 0, 0, 120))
    from PIL import ImageFilter
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    lay.alpha_composite(card, (x0, y0))
    ImageDraw.Draw(lay).rounded_rectangle((x0, y0, x1 - 1, y1 - 1), 34, outline=(255, 255, 255, 70), width=3)
    return lay

_SHADOW = None
def _card_shadow():
    global _SHADOW
    if _SHADOW is None:
        from PIL import ImageFilter
        x0, y0, x1, y1 = PHOTO_BOX
        bw, bh = x1 - x0, y1 - y0
        sh = Image.new("RGBA", (bw + 80, bh + 80), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((40, 50, bw + 40, bh + 50), 34, fill=(0, 0, 0, 150))
        _SHADOW = sh.filter(ImageFilter.GaussianBlur(16))
    return _SHADOW

def _rgb_split(card, d):
    """切り替えの一瞬だけ色がずれるグリッチ"""
    r, g, b, a = card.split()
    r = r.transform(r.size, Image.AFFINE, (1, 0, -d, 0, 1, 0))
    b = b.transform(b.size, Image.AFFINE, (1, 0, d, 0, 1, 0))
    return Image.merge("RGBA", (r, g, b, a))

def _place(lay, card, cx, cy, ang=0.0, sc=1.0, alpha=1.0, dark=0.0, shadow=True):
    if dark > 0:
        blk = Image.new("RGBA", card.size, (0, 0, 0, int(255 * dark)))
        blk.putalpha(Image.eval(card.getchannel("A"), lambda v: int(v * dark)))
        card = card.copy(); card.alpha_composite(blk)
    if shadow:
        shd = _card_shadow().copy()
        base = Image.new("RGBA", shd.size, (0, 0, 0, 0)); base.alpha_composite(shd); base.alpha_composite(card, (40, 40))
        card = base
    if abs(sc - 1) > 0.002:
        card = card.resize((max(1, int(card.width * sc)), max(1, int(card.height * sc))), Image.BICUBIC)
    if abs(ang) > 0.05:
        card = card.rotate(ang, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        card = with_alpha(card, alpha)
    illus._composite(lay, card, cx - card.width / 2, cy - card.height / 2)

def multi_photo_layer(phs, lt, dur, k):
    """1場面に写真を何枚も：前の写真の上に次の写真が斜めにすべり込んで重なり、フラッシュとグリッチで切り替わる"""
    x0, y0, x1, y1 = PHOTO_BOX
    cx0, cy0 = (x0 + x1) / 2, (y0 + y1) / 2
    n = len(phs)
    seg = dur / n
    j = min(n - 1, int(lt / seg))
    tj = lt - j * seg
    TT = 0.5
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if j > 0 and tj < TT + 0.45:                       # 下に残る前の写真（少し傾いて暗くなり、消える）
        pd = -1 if (j + k) % 2 else 1
        e = ease(tj / TT)
        prev = photo_card(phs[j - 1], seg, seg, k + j - 1, raw=True)
        fade = 1 - ease((tj - TT * 0.6) / 0.45)
        _place(lay, prev, cx0 - pd * 40 * e, cy0 + 10 * e, ang=pd * 5 * e, sc=1 - 0.07 * e, alpha=fade, dark=0.45 * e)
    d = 1 if (j + k) % 2 else -1
    e = 1.0 if j == 0 else ease(tj / TT)
    card = photo_card(phs[j], tj, seg, k + j, raw=True)
    if j > 0 and tj < 0.2:                               # フラッシュ＋色ずれ
        f = 1 - tj / 0.2
        card = _rgb_split(card, int(16 * f))
        wh = Image.new("RGBA", card.size, (255, 255, 255, 0))
        wh.putalpha(Image.eval(card.getchannel("A"), lambda v: int(v * 0.5 * f)))
        card.alpha_composite(wh)
    _place(lay, card, cx0 + d * (1 - e) * 760, cy0 - (1 - e) * 30, ang=d * (1 - e) * -12, sc=1.05 - 0.05 * e)
    return lay

def _label_img(txt, size):
    f = font(FB, size)
    l, t, r, b = f.getbbox(txt)
    im = Image.new("RGBA", (r - l + 24, b - t + 24), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12 - l, 12 - t), txt, font=f, fill=ACC + (255,), stroke_width=max(3, size // 9), stroke_fill=(8, 8, 20, 255))
    return im

def _tile(ph, w, h, u, k, label=None):
    """写真を w×h の角丸カードに（ゆっくりズーム付き）。小さいほど角丸・クレジット・ラベルも小さく"""
    w, h = max(2, int(w)), max(2, int(h))
    im = ph["im"]
    z = 1.0 + 0.07 * u if k % 2 == 0 else 1.07 - 0.07 * u
    a = w / h
    ch = im.height / 1.03 / z
    cw = ch * a
    if cw > im.width / 1.03 / z:
        cw = im.width / 1.03 / z; ch = cw / a
    fx, fy = ph.get("fx", 0.5), ph.get("fy", 0.5)
    pan = (u - 0.5) * (1 if k % 2 == 0 else -1) * 0.3
    cx = min(im.width - cw / 2, max(cw / 2, im.width * fx + pan * (im.width - cw)))
    cy = min(im.height - ch / 2, max(ch / 2, im.height * fy))
    card = im.resize((w, h), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).convert("RGBA")
    sc = min(1.0, w / 1000)
    g = Image.new("L", (1, h))
    for yy in range(h): g.putpixel((0, yy), int(190 * max(0.0, (yy - h * 0.62) / (h * 0.38)) ** 1.4))
    dark = Image.new("RGBA", (w, h), (0, 0, 0, 255)); dark.putalpha(g.resize((w, h)))
    card.alpha_composite(dark)
    if ph["credit"] is not None:
        c = ph["credit"]
        k2 = max(0.55, sc)
        c = c.resize((max(1, int(c.width * k2)), max(1, int(c.height * k2))), Image.LANCZOS) if k2 < 1 else c
        if c.width > w - 20:
            c = c.resize((w - 20, max(1, int(c.height * (w - 20) / c.width))), Image.LANCZOS)
        card.alpha_composite(c, (w - c.width - 10, h - c.height - 8))
    if label:
        lb = ph.setdefault("_lbl", {})
        size = int(40 + 26 * sc)
        if size not in lb: lb[size] = _label_img(label, size)
        L = lb[size]
        if L.width > w - 16:
            L = L.resize((w - 16, max(1, int(L.height * (w - 16) / L.width))), Image.LANCZOS)
        card.alpha_composite(L, (8, h - L.height - int(22 + 14 * sc)))
    r = int(16 + 18 * sc)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    card.putalpha(mask)
    ImageDraw.Draw(card).rounded_rectangle((0, 0, w - 1, h - 1), r, outline=(255, 255, 255, 110), width=3)
    return card

def _slots(n):
    x0, y0, x1, y1 = PHOTO_BOX
    g = 14
    bw, bh = x1 - x0, y1 - y0
    if n == 1: return [(x0, y0, bw, bh)]
    if n == 2:
        w = (bw - g) / 2
        return [(x0, y0, w, bh), (x0 + w + g, y0, w, bh)]
    if n == 3:
        w = (bw - g) / 2; h = (bh - g) / 2
        return [(x0, y0, w, bh), (x0 + w + g, y0, w, h), (x0 + w + g, y0 + h + g, w, h)]
    w = (bw - g) / 2; h = (bh - g) / 2
    return [(x0, y0, w, h), (x0 + w + g, y0, w, h), (x0, y0 + h + g, w, h), (x0 + w + g, y0 + h + g, w, h)][:n]

def collage_layer(phs, labels, lt, dur, k):
    """写真が1枚ずつ大きくフェードで現れ、少し見せてから縮んで自分の枠に収まる。前の写真は残り、最後はコラージュになる"""
    x0, y0, x1, y1 = PHOTO_BOX
    hero = (x0 - 10, y0 - 10, x1 - x0 + 20, y1 - y0 + 20)
    n = len(phs)
    slots = _slots(n)
    seg = dur / n
    FADE, MOVE = 0.4, 0.55
    hold = max(0.7, seg * 0.5)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cur = None
    settled = []
    for i in range(n):
        st = i * seg
        if lt < st: break
        loc = lt - st
        p = ease_io((loc - hold) / MOVE) if n > 1 else 0.0
        if p >= 1: settled.append(i)
        else: cur = (i, loc, p)
    hero_on = 0.0
    if cur is not None:
        hero_on = 1 - cur[2]
    for i in settled:
        x, y, w, h = slots[i]
        t = _tile(phs[i], w, h, min(1.0, (lt - i * seg) / max(1.0, dur)), k + i, labels[i])
        if hero_on > 0:
            blk = Image.new("RGBA", t.size, (0, 0, 0, 0)); blk.putalpha(Image.eval(t.getchannel("A"), lambda v: int(v * 0.5 * hero_on)))
            t.alpha_composite(blk)
        illus._composite(lay, t, x, y)
    if cur is not None:
        i, loc, p = cur
        a = ease(loc / FADE)
        hx, hy, hw, hh = hero
        sx, sy, sw, sh = slots[i]
        zin = 1.06 - 0.06 * a
        cw, chh = hw * zin, hh * zin
        cx, cy = hx + hw / 2, hy + hh / 2
        rw, rh = cw + (sw - cw) * p, chh + (sh - chh) * p
        rx, ry = cx - cw / 2 + ((sx) - (cx - cw / 2)) * p, cy - chh / 2 + (sy - (cy - chh / 2)) * p
        t = _tile(phs[i], rw, rh, min(1.0, loc / max(1.0, dur)), k + i, labels[i] if p > 0.5 else None)
        from PIL import ImageFilter
        sh_ = Image.new("RGBA", (t.width + 60, t.height + 60), (0, 0, 0, 0))
        ImageDraw.Draw(sh_).rounded_rectangle((30, 40, t.width + 30, t.height + 40), 30, fill=(0, 0, 0, int(160 * (1 - p * 0.6))))
        sh_ = sh_.filter(ImageFilter.GaussianBlur(14))
        sh_.alpha_composite(t, (30, 30))
        illus._composite(lay, with_alpha(sh_, a), rx - 30, ry - 30)
    return lay

class Short:
    def __init__(self, topic, voice_dir=None):
        self.T = topic
        self.scenes = []
        self.voices = []
        for i, s in enumerate(topic["scenes"]):
            sc = dict(s)
            dur = float(sc.get("dur", 6.0))
            els = [list(e) for e in sc["els"]]
            if voice_dir:
                p = os.path.join(voice_dir, f"voice{i:02d}.mp3")
                vd = probe(p)
                self.voices.append(p)
                k = (vd * 0.8) / max(0.1, dur - 1.0)
                for e in els: e[5] = round(float(e[5]) * max(1.0, k), 2)
                dur = round(vd + VOICE_LEAD + 0.2, 2)      # 行と行の間を空けすぎない（たどたどしさの原因）
            # 見出しの位置を、イラストの下の文字エリアに詰める
            y0 = els[0][4]
            ims = [text_layer(t, FB if fw == "B" else FM, int(sz * 0.8), COLORS.get(c, WHITE), maxw=SAFE_R - SAFE_L)
                   for (t, fw, sz, c, y, dl) in els]
            # 見出しは上から順に積む（行が重ならないように）。字幕の上に入りきらなければ全体を縮める
            room = CAP_Y - 12 - HEAD_Y
            need = sum(im.height - 10 for im in ims)
            if need > room:
                k = room / need
                ims = [im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS) for im in ims]
            layers, yy = [], HEAD_Y
            for im, e in zip(ims, els):
                layers.append((im, int(yy), float(e[5])))
                yy += im.height - 10
            sc["layers"] = layers
            sc["cap_img"] = caption_layer(sc["cap"])
            if sc.get("photo"):
                sc["photo_img"] = load_photo(os.path.join(topic.get("_dir", "."), sc["photo"]))
            if sc.get("photos"):                       # 1場面に写真を何枚も（文字列か {"src", "fx", "fy"}）
                sc["photo_imgs"] = []
                sc["photo_labels"] = []
                for e in sc["photos"]:
                    e = {"src": e} if isinstance(e, str) else e
                    sc["photo_labels"].append(e.get("label"))
                    sc["photo_imgs"].append(load_photo(os.path.join(topic.get("_dir", "."), e["src"]), e.get("fx", 0.5), e.get("fy", 0.5)))
            sc["dur"] = dur
            self.scenes.append(sc)
        self.total = sum(s["dur"] for s in self.scenes)
        # 背景・キャラ・BGMは日付で毎日切り替わる（topic で指定があればそちらを優先）
        import datetime
        try: self.seed = datetime.date.fromisoformat(topic.get("date", "")).toordinal()
        except ValueError: self.seed = 0
        THEMES = ["neon_city", "circuit", "holo", "grid", "neural", "matrix"]
        PRESETS = ["runner", "robo", "hacker", "neko", "hakase", "mint"]
        self.theme = topic.get("theme") or THEMES[self.seed % len(THEMES)]
        self.char = topic.get("character") or PRESETS[self.seed % len(PRESETS)]
        illus.set_character(self.char)
        self.bg = Background(self.total, topic.get("bg_image"), seed=self.seed, theme=self.theme)
        print("theme:", self.theme, "character:", illus.CUR_SPEC.get("name"), flush=True)
        self.badge = badge_layer(topic.get("header") or "AI最前線", topic.get("date_label", ""))
        self.src = text_layer(topic.get("source_label", ""), FR, 26, MUTED, maxw=SAFE_R - SAFE_L)
        self.src_scenes = set(topic.get("source_scenes", [1, len(self.scenes) - 1]))

    # ---- 1コマの組み立て ------------------------------------------------
    # 背景は全体の時刻で途切れずに動き続ける。場面の中身（イラスト・見出し・字幕）は
    # 次の場面へ TRANS 秒かけて溶けるように切り替わる（暗転しない）。
    def content(self, i, lt):
        """場面 i の中身（背景なし）を (イラスト, 文字) の2枚の 1080x1920 透明レイヤーで返す"""
        s = self.scenes[i]
        st = self.starts()
        gt = st[i] + lt
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        tl = lt - (TEXT_DELAY if i > 0 else 0.0)          # 前の場面の文字が消えてから出す
        illus.CUR_LT = lt if i == 0 else 99.0          # キャラが歩いて登場するのは最初の場面だけ
        illus.ENTER_FROM = -1
        if s.get("photo_imgs"):
            if s.get("photo_mode") == "stack":
                lay = multi_photo_layer(s["photo_imgs"], lt, s["dur"], i)
            else:
                lay = collage_layer(s["photo_imgs"], s["photo_labels"], lt, s["dur"], i)
            if i == 0:
                lay = with_alpha(lay, ease(lt / 0.35))
        elif s.get("photo_img"):                                # 実写風：写真カード（art の小物は使わない）
            lay = photo_card(s["photo_img"], lt, s["dur"], i)
            if i == 0:
                lay = with_alpha(lay, ease(lt / 0.35))
        else:
            il = parts.draw_recipe(s.get("art", {}), lt, gt, s["dur"])   # 寄ったり引いたりのカメラ込み
            if i == 0:
                il = with_alpha(il, ease(lt / 0.35))
            il = il.resize((int(il.width * 0.87), int(il.height * 0.87)), Image.BICUBIC)   # 左右が切れないよう少し小さく
            illus._composite(lay, il, (W - il.width) / 2, PHOTO_BOX[1])
        for (im, y, dl) in s["layers"]:
            u = (tl - dl) / 0.55
            if u <= 0: continue
            e = ease(u)
            sc = 0.82 + 0.18 * back(u)                   # ぽんっと少し大きくなって戻る
            im2 = im.resize((max(1, int(round(im.width * sc))), max(1, int(round(im.height * sc)))), Image.BICUBIC) if abs(sc - 1) > 0.002 else im
            im2 = with_alpha(im2, min(1.0, e * 1.4))
            yy = y + (1 - e) * 46 + (im.height - im2.height) / 2
            illus._composite(txt, im2, SAFE_CX - im2.width / 2, yy)
        c2 = with_alpha(s["cap_img"], ease(tl / 0.25))
        illus._composite(txt, c2, SAFE_L, CAP_Y)
        if i in self.src_scenes and self.src.width > 1:   # 出典は字幕のすぐ下に小さく（下のタイトル欄より上）
            illus._composite(txt, with_alpha(self.src, ease(tl / 0.25)), SAFE_CX - self.src.width / 2, CAP_Y + s["cap_img"].height + 2)
        return lay, txt

    def frame(self, i, lt, t0):
        s = self.scenes[i]
        gt = t0 + lt
        fr = self.bg.frame(gt).convert("RGBA")
        il, tx = self.content(i, lt)
        if i > 0 and lt < TRANS:                         # 前の場面から溶けるように切り替える
            pil, ptx = self.content(i - 1, self.scenes[i - 1]["dur"] + lt)
            il = mix_rgba(pil, il, ease_io(lt / TRANS))
            f = ease_io(lt / TEXT_DELAY)                  # 前の文字は少し上へ流れながら消える
            if f < 1:
                out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                illus._composite(out, with_alpha(ptx, 1 - f), 0, -36 * f)
                out.alpha_composite(tx)
                tx = out
        if i == len(self.scenes) - 1:                    # 最後はふわっと消える
            k = ease((s["dur"] - lt) / 0.5)
            il, tx = with_alpha(il, k), with_alpha(tx, k)
        fr.alpha_composite(il)
        fr.alpha_composite(tx)
        # 番組名と日付は、検索ボタンより下・写真やイラストの枠より上に置く（どちらとも重ならない）
        fr.alpha_composite(self.badge, (PHOTO_BOX[2] - self.badge.width, BADGE_Y))
        return fr.convert("RGB")

    def starts(self):
        return np.cumsum([0] + [s["dur"] for s in self.scenes])

    def preview(self, outdir):
        parts.PREVIEW_WIDE = True          # 確認用：寄らずに全体（はみ出し・重なりを見るため）
        st = self.starts()
        paths = []
        for i, s in enumerate(self.scenes):
            lt = min(s["dur"] - 0.4, max(1.5, s["dur"] * 0.7))
            p = os.path.join(outdir, f"preview{i:02d}.jpg")
            self.frame(i, lt, st[i]).resize((540, 960)).save(p, quality=85)
            paths.append(p)
        ims = [Image.open(p) for p in paths]
        cols = 4; rows = math.ceil(len(ims) / cols)
        sheet = Image.new("RGB", (540 * cols, 960 * rows))
        for k, im in enumerate(ims): sheet.paste(im, ((k % cols) * 540, (k // cols) * 960))
        sheet.save(os.path.join(outdir, "contact.jpg"), quality=80)
        return os.path.join(outdir, "contact.jpg")

    def render(self, out, work):
        os.makedirs(work, exist_ok=True)
        st = self.starts()
        listf = os.path.join(work, "list.txt")
        with open(listf, "w") as lf:
            for i, s in enumerate(self.scenes):
                tmp = os.path.join(work, f"scene{i:02d}.tmp.mp4")
                fin = os.path.join(work, f"scene{i:02d}.mp4")
                p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                      "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "24",
                                      "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
                for k in range(int(round(s["dur"] * FPS))):
                    p.stdin.write(self.frame(i, k / FPS, st[i]).tobytes())
                p.stdin.close()
                if p.wait() != 0: sys.exit("ffmpeg failed")
                os.replace(tmp, fin)
                lf.write(f"file '{fin}'\n")
                print("scene", i, "done", flush=True)
        vid = os.path.join(work, "video_only.mp4")
        bgm = os.path.join(work, "bgm.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", listf, "-c", "copy", vid], check=True)
        make_music(bgm, self.total, self.seed)
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", bgm]
        if self.voices:
            for v in self.voices: cmd += ["-i", v]
            fl, t0 = ["[1:a]volume=0.22[bg]"], 0.0
            for k, s in enumerate(self.scenes):
                ms = int((t0 + VOICE_LEAD) * 1000)
                fl.append(f"[{k + 2}:a]aresample=44100,aformat=channel_layouts=mono,adelay={ms}|{ms}[v{k}]")
                t0 += s["dur"]
            ins = "[bg]" + "".join(f"[v{k}]" for k in range(len(self.scenes)))
            fl.append(f"{ins}amix=inputs={len(self.scenes) + 1}:duration=first:normalize=0,alimiter=limit=0.95[a]")
            cmd += ["-filter_complex", ";".join(fl), "-map", "0:v", "-map", "[a]"]
        else:
            cmd += ["-map", "0:v", "-map", "1:a", "-shortest"]
        cmd += ["-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out + ".tmp.mp4"]
        subprocess.run(cmd, check=True)
        os.replace(out + ".tmp.mp4", out)
        print("done", round(self.total, 2), out)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("topic")
    ap.add_argument("--out", default="short.mp4")
    ap.add_argument("--voice-dir")
    ap.add_argument("--frames", action="store_true")
    ap.add_argument("--work", default=None)
    ap.add_argument("--mail-out", default=None, help="メール添付用の小さい版（720p・約2.9MB以下）も作る")
    a = ap.parse_args()
    topic = json.load(open(a.topic, encoding="utf-8"))
    topic["_dir"] = os.path.dirname(os.path.abspath(a.topic))
    sh = Short(topic, a.voice_dir)
    work = a.work or os.path.join(os.path.dirname(os.path.abspath(a.out)), "work")
    if a.frames:
        os.makedirs(work, exist_ok=True)
        print(sh.preview(work))
    else:
        sh.render(os.path.abspath(a.out), work)
        if a.mail_out:
            encode_mail(os.path.abspath(a.out), os.path.abspath(a.mail_out))
