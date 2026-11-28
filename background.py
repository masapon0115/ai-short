"""背景レイヤー（差し替え式）
- 画像ファイルを渡すと：ゆっくりズームする写真背景（本番でAI画像・フリー素材を入れる口）
- 渡さないと：話題「夢・記憶」に合わせたコード描画の背景（夜の街並み＋記憶のネットワーク）
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

W, H = 1080, 1920

def _gradient(c1, c2):
    y = np.linspace(0, 1, H)[:, None, None]
    arr = np.array(c1) * (1 - y) + np.array(c2) * y
    return Image.fromarray(np.broadcast_to(arr, (H, W, 3)).astype(np.uint8), "RGB")

CP_THEMES = ("neon_city", "circuit", "holo", "neural")
NEON = [((255, 60, 200), (60, 230, 255)), ((170, 90, 255), (120, 255, 170)), ((255, 120, 60), (60, 220, 230)), ((255, 70, 120), (90, 140, 255))]

def _add_glow(base, layer, radius):
    g = layer.filter(ImageFilter.GaussianBlur(radius))
    return Image.fromarray(np.clip(np.asarray(base, np.int16) + np.asarray(g, np.int16), 0, 255).astype(np.uint8))

class _D2:
    """2倍の大きさの透明レイヤーに描く ImageDraw の代わり。縮小すると線がなめらかになり、
    ゆっくり動く点や線が1ピクセル単位でガタガタ跳ねなくなる"""
    def __init__(self, base_size):
        self.im = Image.new("RGBA", (base_size[0] * 2, base_size[1] * 2), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im, "RGBA")
    @staticmethod
    def _s(xy):
        if isinstance(xy, (list, tuple)) and xy and isinstance(xy[0], (list, tuple)):
            return [(p[0] * 2, p[1] * 2) for p in xy]
        return [v * 2 for v in xy]
    def _kw(self, kw):
        if "width" in kw: kw["width"] = max(1, int(round(kw["width"] * 2)))
        return kw
    def ellipse(self, xy, **kw): self.d.ellipse(self._s(xy), **self._kw(kw))
    def rectangle(self, xy, **kw): self.d.rectangle(self._s(xy), **self._kw(kw))
    def rounded_rectangle(self, xy, r=0, **kw): self.d.rounded_rectangle(self._s(xy), r * 2, **self._kw(kw))
    def line(self, xy, **kw): self.d.line(self._s(xy), **self._kw(kw))
    def polygon(self, xy, **kw): self.d.polygon(self._s(xy), **self._kw(kw))
    def arc(self, xy, start, end, **kw): self.d.arc(self._s(xy), start, end, **self._kw(kw))
    def apply(self, fr):
        ov = self.im.reduce(2)
        base = fr.convert("RGBA"); base.alpha_composite(ov)
        return base.convert("RGB")

class Background:
    def __init__(self, total, image_path=None, seed=4, theme="night"):
        self.total = total
        self.theme = theme
        self.photo = None
        self.video = None
        if image_path and image_path.lower().endswith((".mp4", ".mov", ".webm")):
            # 動画素材: 縦1080x1920に切り抜き・暗くしてループ、全体尺ぶんの映像を作っておく
            import subprocess, os
            self.video = os.path.splitext(image_path)[0] + "_bg.mp4"
            vf = ("scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,"
                  "eq=brightness=-0.12:saturation=0.8,"
                  "gblur=sigma=3,colorchannelmixer=rr=0.42:gg=0.42:bb=0.52,format=yuv420p")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", image_path,
                            "-t", f"{total + 1:.2f}", "-an", "-vf", vf, "-c:v", "libx264", "-crf", "20",
                            "-preset", "veryfast", self.video], check=True)
            self._proc, self._next = None, 0
            return
        if image_path:
            im = Image.open(image_path).convert("RGB")
            r = max(W * 1.12 / im.width, H * 1.12 / im.height)
            im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
            im = ImageEnhance.Brightness(im).enhance(0.45)   # 文字が読めるよう暗く
            self.photo = im
            return
        rnd = random.Random(seed)
        if theme in ("cyber", "matrix"):
            self._init_cyber(rnd)
            return
        if theme in ("sunset", "ocean", "bokeh", "grid"):
            self._init_extra(theme, rnd, seed)
            return
        if theme in CP_THEMES:
            self._init_cp(theme, rnd, seed)
            return
        sky = _gradient((8, 10, 30), (40, 26, 80))
        glow = Image.new("RGB", (W, H), (0, 0, 0))
        g = ImageDraw.Draw(glow)
        g.ellipse((W * 0.1, H * 0.15, W * 0.9, H * 0.5), fill=(55, 45, 120))
        g.ellipse((-200, H * 0.62, W + 200, H * 0.95), fill=(70, 30, 90))   # 街明かりの照り返し
        glow = glow.filter(ImageFilter.GaussianBlur(170))
        self.sky = Image.fromarray(np.clip(np.asarray(sky, np.int16) + np.asarray(glow, np.int16), 0, 255).astype(np.uint8))
        self.stars = [(rnd.uniform(0, W), rnd.uniform(0, H * 0.7), rnd.uniform(1, 3.2), rnd.uniform(0, 6.28)) for _ in range(90)]
        # 街並み（奥・手前の2層、横に少し長くしてゆっくり流す）
        self.layers = []
        for depth, (col, top, win_a, speed) in enumerate([((30, 26, 66), 1500, 60, 6), ((16, 14, 40), 1620, 120, 14)]):
            lw = W + 400
            lay = Image.new("RGBA", (lw, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            x = 0
            wins = []
            while x < lw:
                bw = rnd.randint(70, 160)
                bt = top + rnd.randint(-40, 160)
                d.rectangle((x, bt, x + bw, H), fill=col + (255,))
                if rnd.random() < 0.25:
                    d.rectangle((x + bw * 0.4, bt - 40, x + bw * 0.45, bt), fill=col + (255,))
                for wy in range(bt + 24, H - 20, 34):
                    for wx in range(x + 12, x + bw - 18, 26):
                        if rnd.random() < 0.32:
                            c = rnd.choice([(255, 210, 120), (150, 200, 255), (255, 180, 200)])
                            d.rectangle((wx, wy, wx + 10, wy + 14), fill=c + (win_a,))
                            if rnd.random() < 0.08:
                                wins.append((wx, wy, c, rnd.uniform(0, 6.28)))
                x += bw + rnd.randint(0, 12)
            self.layers.append((lay, speed, wins))
        # 記憶のネットワーク（ゆっくり漂う点と線）
        self.nodes = [(rnd.uniform(60, W - 60), rnd.uniform(240, 1250), rnd.uniform(20, 50), rnd.uniform(0.2, 0.5), rnd.uniform(0, 6.28))
                      for _ in range(22)]

    def _init_cyber(self, rnd):
        from PIL import ImageFont
        base = _gradient((4, 12, 22), (22, 8, 26))
        glow = Image.new("RGB", (W, H), (0, 0, 0))
        g = ImageDraw.Draw(glow)
        g.ellipse((W * 0.1, H * 0.15, W * 0.9, H * 0.5), fill=(10, 60, 80))
        glow = glow.filter(ImageFilter.GaussianBlur(170))
        base = Image.fromarray(np.clip(np.asarray(base, np.int16) + np.asarray(glow, np.int16), 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(base, "RGBA")
        for x in range(0, W, 60):                      # うっすら方眼
            d.line((x, 0, x, H), fill=(60, 200, 220, 14))
        for y in range(0, H, 60):
            d.line((0, y, W, y), fill=(60, 200, 220, 14))
        self.sky = base
        f = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc", 26, index=0)
        self.cols = []
        for x in range(20, W, 54):                     # 流れる数字の列
            strip = Image.new("RGBA", (40, H * 2), (0, 0, 0, 0))
            sd = ImageDraw.Draw(strip)
            for y in range(0, H * 2, 34):
                if rnd.random() < 0.55:
                    a = rnd.randint(18, 60)
                    sd.text((6, y), rnd.choice("01"), font=f, fill=(80, 230, 200, a))
            # 速さは「1コマあたり整数ピクセル」にする（30fpsで 1〜2px/コマ）。半端だとカクつく
            self.cols.append((x, strip, 30 * rnd.choice([1, 1, 2]), rnd.randrange(0, H)))

    def _cyber_frame(self, gt):
        fr = self.sky.copy()
        for (x, strip, sp, ph) in self.cols:
            off = int((ph + gt * sp) % H)
            crop = strip.crop((0, H - off, 40, 2 * H - off))
            fr.paste(crop, (x, 0), crop)
        d = ImageDraw.Draw(fr, "RGBA")
        if self.theme != "cyber":
            return fr
        pulse = 0.5 + 0.5 * math.sin(gt * 3.0)        # 警報っぽい赤い明滅（控えめ）
        d.rectangle((0, 0, W, 14), fill=(255, 60, 80, int(40 + 60 * pulse)))
        d.rectangle((0, H - 14, W, H), fill=(255, 60, 80, int(40 + 60 * pulse)))
        return fr

    def _init_extra(self, theme, rnd, seed):
        import colorsys
        if theme == "sunset":
            base = _gradient((52, 28, 96), (196, 84, 78))
            d = ImageDraw.Draw(base, "RGBA")
            glow = Image.new("RGB", (W, H), (0, 0, 0))
            ImageDraw.Draw(glow).ellipse((W/2 - 420, 1250, W/2 + 420, 2000), fill=(100, 55, 20))
            glow = glow.filter(ImageFilter.GaussianBlur(120))
            base = Image.fromarray(np.clip(np.asarray(base, np.int16) + np.asarray(glow, np.int16), 0, 255).astype(np.uint8))
            d = ImageDraw.Draw(base, "RGBA")
            d.ellipse((W/2 - 230, 1400, W/2 + 230, 1860), fill=(255, 196, 120))
            for k, (col, top) in enumerate([((92, 44, 96), 1560), ((44, 22, 60), 1700)]):
                pts = [(0, H)] + [(x, top + 60 * math.sin(x / (170 + 60 * k) + seed + k * 2) + 30 * math.sin(x / 60 + k)) for x in range(0, W + 20, 20)] + [(W, H)]
                d.polygon(pts, fill=col)
            self.sky = base
            self.items = [(rnd.uniform(0, W), rnd.uniform(260, 1150), rnd.uniform(160, 300), rnd.uniform(6, 16)) for _ in range(6)]
        elif theme == "ocean":
            self.sky = _gradient((8, 58, 104), (4, 26, 58))
            self.items = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(5, 16), rnd.uniform(30, 80), rnd.uniform(0, 6.28)) for _ in range(34)]
        elif theme == "bokeh":
            h = (seed * 0.137) % 1.0
            c1 = tuple(int(v * 255) for v in colorsys.hsv_to_rgb(h, 0.62, 0.30))
            c2 = tuple(int(v * 255) for v in colorsys.hsv_to_rgb((h + 0.09) % 1, 0.70, 0.52))
            self.sky = _gradient(c1, c2)
            self.sprites = []
            for k in range(4):
                r = 70 + k * 45
                col = tuple(int(v * 255) for v in colorsys.hsv_to_rgb((h + 0.05 + 0.1 * k) % 1, 0.45, 1.0))
                sp = Image.new("RGBA", (r * 4, r * 4), (0, 0, 0, 0))
                ImageDraw.Draw(sp).ellipse((r, r, r * 3, r * 3), fill=col + (60,))
                self.sprites.append(sp.filter(ImageFilter.GaussianBlur(r * 0.22)))
            self.items = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.randrange(4), rnd.uniform(8, 30), rnd.uniform(0, 6.28)) for _ in range(22)]
        elif theme == "grid":
            base = _gradient((16, 10, 48), (74, 20, 96))
            d = ImageDraw.Draw(base, "RGBA")
            for _ in range(70):
                x, y, r = rnd.uniform(0, W), rnd.uniform(0, 1150), rnd.uniform(1, 3)
                d.ellipse((x - r, y - r, x + r, y + r), fill=(230, 220, 255, 170))
            d.ellipse((W/2 - 250, 950, W/2 + 250, 1450), fill=(120, 44, 110))
            for k in range(6):
                y = 1230 + k * 34
                d.rectangle((W/2 - 260, y, W/2 + 260, y + 8 + k * 2), fill=(74, 20, 96))
            d.rectangle((0, 1300, W, H), fill=(22, 10, 50))
            self.sky = base

    def _extra_frame(self, gt):
        fr = self.sky.copy()
        d = _D2(fr.size)
        th = self.theme
        if th == "sunset":
            for (x, y, w, sp) in self.items:
                xx = (x + gt * sp) % (W + 2 * w) - w
                for k in range(3):
                    d.ellipse((xx - w/2 + k * w * 0.3, y - 34 + (k % 2) * 16, xx + w/2 + k * w * 0.3, y + 34 + (k % 2) * 16), fill=(255, 214, 200, 42))
        elif th == "ocean":
            for k in range(5):                                   # 差し込む光
                x0 = 120 + k * 210 + 40 * math.sin(gt * 0.3 + k)
                d.polygon([(x0, 0), (x0 + 90, 0), (x0 + 330, H), (x0 + 120, H)], fill=(120, 220, 255, 13))
            for (x, y, r, sp, ph) in self.items:
                yy = (y - gt * sp) % H
                xx = x + 18 * math.sin(gt * 1.4 + ph)
                d.ellipse((xx - r, yy - r, xx + r, yy + r), outline=(190, 240, 255, 130), width=3)
            for k, (col, top) in enumerate([((10, 74, 120, 150), 1640), ((6, 44, 86, 235), 1740)]):
                pts = [(0, H)] + [(x, top + 26 * math.sin(x / 110 + gt * (1.0 + 0.5 * k) + k * 2)) for x in range(0, W + 20, 20)] + [(W, H)]
                d.polygon(pts, fill=col)
        elif th == "bokeh":
            for (x, y, k, sp, ph) in self.items:
                sprite = self.sprites[k]
                yy = (y - gt * sp) % (H + sprite.height) - sprite.height / 2
                xx = x + 40 * math.sin(gt * 0.5 + ph)
                fr.paste(sprite, (int(xx - sprite.width / 2), int(yy - sprite.height / 2)), sprite)
        elif th == "grid":
            hz = 1300
            for k in range(-12, 13):                             # 奥へ伸びる線
                d.line((W/2 + k * 40, hz, W/2 + k * 330, H), fill=(255, 110, 220, 120), width=3)
            off = (gt * 0.35) % 1
            for k in range(12):                                  # 手前へ流れる横線
                f = ((k + off) / 12) ** 2.2
                y = hz + f * (H - hz)
                d.line((0, y, W, y), fill=(120, 220, 255, int(60 + 120 * f)), width=3)
        return d.apply(fr)

    # ---- サイバーパンク系 -------------------------------------------------
    def _init_cp(self, theme, rnd, seed):
        A, B = NEON[seed % len(NEON)]
        self.A, self.B = A, B
        if theme == "neon_city":
            base = _gradient((8, 6, 26), (36, 10, 58))
            gl = Image.new("RGB", (W, H), (0, 0, 0))
            ImageDraw.Draw(gl).ellipse((-200, 1150, W + 200, 1800), fill=tuple(int(v * 0.32) for v in A))
            base = _add_glow(base, gl, 150)
            d = ImageDraw.Draw(base, "RGBA")
            neon = Image.new("RGB", (W, H), (0, 0, 0)); nd = ImageDraw.Draw(neon)
            self.signs = []
            for li, (col, top, wa) in enumerate([((22, 16, 50), 1180, 60), ((10, 8, 28), 1450, 120)]):
                x = -20
                while x < W:
                    bw = rnd.randint(90, 200)
                    bt = top + rnd.randint(-120, 160)
                    if (x < 150 or x > W - 300) and rnd.random() < 0.6: bt -= rnd.randint(200, 420)
                    d.rectangle((x, bt, x + bw, H), fill=col + (255,))
                    for wy in range(bt + 26, H - 10, 30):
                        if rnd.random() < 0.55:
                            c = rnd.choice([A, B, (255, 230, 170)])
                            x0 = x + 12 + rnd.randint(0, 20)
                            d.rectangle((x0, wy, min(x + bw - 12, x0 + rnd.randint(20, bw)), wy + 8), fill=c + (wa,))
                    if li == 1 and rnd.random() < 0.55:
                        c = rnd.choice([A, B]); sx = x + rnd.randint(10, max(11, bw - 40)); sy = bt + rnd.randint(30, 120); sh = rnd.randint(110, 240)
                        nd.rounded_rectangle((sx, sy, sx + 30, sy + sh), 8, fill=c)
                        self.signs.append((sx, sy, sh, c, rnd.uniform(0, 6.28)))
                    x += bw + rnd.randint(0, 10)
            base = _add_glow(base, neon, 18)
            d = ImageDraw.Draw(base, "RGBA")
            for (sx, sy, sh, c, ph) in self.signs:
                d.rounded_rectangle((sx, sy, sx + 30, sy + sh), 8, fill=c + (255,))
                for k in range(sy + 18, sy + sh - 10, 34):
                    d.rectangle((sx + 7, k, sx + 23, k + 14), fill=(255, 255, 255, 200))
            self.sky = base
            self.rain = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(900, 1500)) for _ in range(70)]
        elif theme == "circuit":
            base = _gradient((4, 20, 30), (8, 8, 26))
            neon = Image.new("RGB", (W, H), (0, 0, 0)); nd = ImageDraw.Draw(neon)
            G = 60
            self.traces = []
            dirs = [(1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)]
            for _ in range(30):
                x, y = rnd.randrange(0, W // G + 1) * G, rnd.randrange(0, H // G + 1) * G
                pts = [(x, y)]
                dprev = None
                for _k in range(rnd.randint(4, 8)):
                    dx, dy = rnd.choice([q for q in dirs if q != dprev and (dprev is None or (q[0] != -dprev[0] or q[1] != -dprev[1]))])
                    n = rnd.randint(2, 6)
                    x2, y2 = min(max(x + dx * n * G, -G), W + G), min(max(y + dy * n * G, -G), H + G)
                    if abs(x2 - x) != abs(y2 - y) and dx and dy: continue
                    x, y = x2, y2; pts.append((x, y)); dprev = (dx, dy)
                if len(pts) < 3: continue
                col = tuple(int(v * 0.35) for v in (A if rnd.random() < 0.5 else B))
                nd.line(pts, fill=col, width=5, joint="curve")
                for (px, py) in (pts[0], pts[-1]):
                    nd.ellipse((px - 11, py - 11, px + 11, py + 11), outline=col, width=5)
                segs = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
                self.traces.append((pts, segs, sum(segs), rnd.uniform(140, 320), rnd.uniform(0, 3000), A if rnd.random() < 0.5 else B))
            base = Image.fromarray(np.clip(np.asarray(base, np.int16) + np.asarray(neon, np.int16), 0, 255).astype(np.uint8))
            self.sky = _add_glow(base, neon, 10)
        elif theme == "holo":
            base = _gradient((6, 14, 44), (12, 6, 34))
            gl = Image.new("RGB", (W, H), (0, 0, 0))
            ImageDraw.Draw(gl).ellipse((W/2 - 460, 120, W/2 + 460, 1040), fill=tuple(int(v * 0.22) for v in B))
            base = _add_glow(base, gl, 130)
            d = ImageDraw.Draw(base, "RGBA")
            r = 46
            for row in range(-1, int(H / (r * 1.5)) + 2):
                for colm in range(-1, int(W / (r * 1.732)) + 2):
                    hx = colm * r * 1.732 + (row % 2) * r * 0.866; hy = row * r * 1.5
                    d.polygon([(hx + r * math.cos(math.radians(60 * k + 30)), hy + r * math.sin(math.radians(60 * k + 30))) for k in range(6)], outline=B + (16,))
            self.sky = base
            self.bits = [(rnd.uniform(40, W - 200), rnd.uniform(200, H - 300), rnd.randint(3, 7), rnd.uniform(0, 6.28)) for _ in range(9)]
        elif theme == "neural":
            base = _gradient((10, 8, 36), (30, 10, 62))
            gl = Image.new("RGB", (W, H), (0, 0, 0))
            ImageDraw.Draw(gl).ellipse((W * 0.05, H * 0.1, W * 0.95, H * 0.55), fill=tuple(int(v * 0.25) for v in A))
            self.sky = _add_glow(base, gl, 170)
            self.nodes = [(rnd.uniform(40, W - 40), rnd.uniform(200, H - 100), rnd.uniform(20, 60), rnd.uniform(0.2, 0.5), rnd.uniform(0, 6.28)) for _ in range(34)]

    def _cp_frame(self, gt):
        fr = self.sky.copy()
        d = _D2(fr.size)
        A, B, th = self.A, self.B, self.theme
        if th == "neon_city":
            for (sx, sy, sh, c, ph) in self.signs:
                if math.sin(gt * 9 + ph) > 0.93 or math.sin(gt * 1.3 + ph) > 0.97:
                    d.rounded_rectangle((sx - 2, sy - 2, sx + 32, sy + sh + 2), 8, fill=(8, 6, 24, 190))
            for (x, y, sp) in self.rain:
                yy = (y + gt * sp) % H; xx = (x - gt * sp * 0.12) % W
                d.line((xx, yy, xx - 5, yy + 40), fill=(170, 200, 255, 50), width=2)
        elif th == "circuit":
            for (pts, segs, total, sp, ph, col) in self.traces:
                pos = (gt * sp + ph) % (total + 600)
                if pos > total: continue
                for (p0, p1, L) in zip(pts, pts[1:], segs):
                    if pos <= L:
                        f = pos / max(L, 1); x = p0[0] + (p1[0] - p0[0]) * f; y = p0[1] + (p1[1] - p0[1]) * f
                        d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=col + (50,))
                        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=col + (130,))
                        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 255, 255, 255))
                        break
                    pos -= L
        elif th == "holo":
            cx, cy = W / 2, 560
            for k in range(5):
                r = 300 + k * 75
                st = (gt * (16 + 7 * k) * (1 if k % 2 else -1)) % 360
                d.arc((cx - r, cy - r, cx + r, cy + r), st, st + 110 - 12 * k, fill=(A if k % 2 else B) + (110,), width=6)
                d.arc((cx - r, cy - r, cx + r, cy + r), st + 180, st + 215, fill=(B if k % 2 else A) + (70,), width=3)
            y = (gt * 260) % (H + 200) - 100
            for k in range(8):
                d.rectangle((0, y - k * 10, W, y - k * 10 + 4), fill=B + (max(0, 46 - k * 6),))
            for (x, yb, n, ph) in self.bits:
                for k in range(n):
                    w = 40 + 90 * abs(math.sin(gt * 0.8 + ph + k))
                    d.rectangle((x, yb + k * 14, x + w, yb + k * 14 + 5), fill=A + (46,))
        elif th == "neural":
            pts = [(x + math.sin(gt * sp + ph) * amp, y + math.cos(gt * sp * 0.8 + ph) * amp) for (x, y, amp, sp, ph) in self.nodes]
            for i in range(len(pts)):
                for j in range(i + 1, len(pts)):
                    dist = math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
                    if dist < 330:
                        d.line((pts[i], pts[j]), fill=(A if (i + j) % 2 else B) + (int(90 * (1 - dist / 330)),), width=2)
            for k, (x, y) in enumerate(pts):
                p = 0.5 + 0.5 * math.sin(gt * 2.4 + k); r = 5 + 4 * p
                d.ellipse((x - r * 3, y - r * 3, x + r * 3, y + r * 3), fill=(B if k % 2 else A) + (int(34 * p),))
                d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 240, 255, 190))
        return d.apply(fr)

    def _video_frame(self, gt):
        import subprocess
        k = int(round(gt * 30))
        if self._proc is None or k != self._next:          # 順番どおりでない時(プレビュー)はシーク
            if self._proc: self._proc.kill()
            self._proc = subprocess.Popen(["ffmpeg", "-loglevel", "quiet", "-ss", f"{k / 30:.3f}", "-i", self.video,
                                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
            self._next = k
        buf = self._proc.stdout.read(W * H * 3)
        self._next += 1
        if len(buf) < W * H * 3:
            return Image.new("RGB", (W, H), (10, 10, 30))
        return Image.frombuffer("RGB", (W, H), buf)

    def frame(self, gt):
        if self.video is not None:
            return self._video_frame(gt).copy()
        if self.photo is not None:
            z = 1.0 + 0.08 * gt / self.total
            pw, ph = self.photo.width, self.photo.height
            cw, ch = pw / (1.12 * z), ph / (1.12 * z)
            x0, y0 = (pw - cw) / 2, (ph - ch) / 2
            return self.photo.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
        if self.theme in ("cyber", "matrix"):
            return self._cyber_frame(gt)
        if self.theme in ("sunset", "ocean", "bokeh", "grid"):
            return self._extra_frame(gt)
        if self.theme in CP_THEMES:
            return self._cp_frame(gt)
        fr = self.sky.copy()
        d = ImageDraw.Draw(fr, "RGBA")
        for (x, y, r, ph) in self.stars:
            a = int(110 + 100 * math.sin(gt * 1.7 + ph))
            d.ellipse((x - r, y - r, x + r, y + r), fill=(220, 225, 255, a))
        # ネットワーク
        pts = []
        for (x, y, amp, sp, ph) in self.nodes:
            pts.append((x + math.sin(gt * sp + ph) * amp, y + math.cos(gt * sp * 0.8 + ph) * amp))
        for a in range(len(pts)):
            for b in range(a + 1, len(pts)):
                dx, dy = pts[a][0] - pts[b][0], pts[a][1] - pts[b][1]
                dist = math.hypot(dx, dy)
                if dist < 300:
                    al = int(70 * (1 - dist / 300))
                    d.line((pts[a], pts[b]), fill=(140, 180, 255, al), width=2)
        for k, (x, y) in enumerate(pts):
            pulse = 0.5 + 0.5 * math.sin(gt * 2.4 + k)
            r = 4 + 3 * pulse
            d.ellipse((x - r * 3, y - r * 3, x + r * 3, y + r * 3), fill=(140, 180, 255, int(25 * pulse)))
            d.ellipse((x - r, y - r, x + r, y + r), fill=(190, 215, 255, 150))
        # 街並み
        for (lay, speed, wins) in self.layers:
            offf = (gt * speed) % 400
            off = int(offf)
            crop = lay.resize((W, H), Image.BILINEAR, box=(offf, 0, offf + W, H))   # 小数点の位置までなめらかに
            fr.paste(crop, (0, 0), crop)
            for (wx, wy, c, ph) in wins:
                x = wx - off
                if 0 <= x < W and math.sin(gt * 3 + ph) > 0.3:
                    d.rectangle((x - 2, wy - 2, x + 12, wy + 16), fill=c + (230,))
        return fr
