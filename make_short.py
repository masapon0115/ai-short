#!/usr/bin/env python3
"""AI朝刊ショート：話題JSON（topic.json）から縦型ショート動画を作る

使い方:
  python3 make_short.py topic.json --out out.mp4 [--voice-dir DIR] [--frames]
    --voice-dir : voice00.mp3, voice01.mp3 ... があれば、声の長さに合わせて尺を調整して音声を合成
    --frames    : 動画を作らず、確認用の静止画（各場面の見せ場）だけ書き出す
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

def font(path, size): return ImageFont.truetype(path, size, index=0)

def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3

def with_alpha(im, a):
    if a >= 0.999: return im
    r, g, b, al = im.split()
    return Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * a))))

def text_layer(txt, path, size, color):
    f = font(path, size)
    l, t, r, b = f.getbbox(txt)
    im = Image.new("RGBA", (r - l + 20, b - t + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - l, 10 - t), txt, font=f, fill=color + (255,))
    if im.width > W - 60:                       # はみ出す見出しは自動で縮める
        k = (W - 60) / im.width
        im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    return im

def wrap(txt, f, maxw):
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
    f = font(FM, 46)
    lines = wrap(txt, f, W - 200)
    lh = 66
    box = Image.new("RGBA", (W - 120, lh * len(lines) + 56), (0, 0, 0, 0))
    d = ImageDraw.Draw(box)
    d.rounded_rectangle((0, 0, box.width - 1, box.height - 1), 28, fill=(8, 8, 20, 205))
    for i, ln in enumerate(lines):
        d.text(((box.width - f.getlength(ln)) / 2, 26 + i * lh), ln, font=f, fill=WHITE + (255,))
    return box

def make_music(path, dur, seed=0):
    """明るいメジャー調のBGM。日付(seed)でキーとコード進行が変わる"""
    sr = 44100
    t = np.arange(int(sr * dur)) / sr
    hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
    MAJ, MIN = (0, 4, 7), (0, 3, 7)
    progs = [[(0, MAJ), (7, MAJ), (9, MIN), (5, MAJ)],     # I-V-vi-IV
             [(0, MAJ), (5, MAJ), (7, MAJ), (5, MAJ)],     # I-IV-V-IV
             [(5, MAJ), (7, MAJ), (0, MAJ), (9, MIN)],     # IV-V-I-vi
             [(0, MAJ), (9, MIN), (5, MAJ), (7, MAJ)]]     # I-vi-IV-V
    prog = progs[seed % len(progs)]
    key = 60 + [0, 2, 5, 7, -3][(seed // 4) % 5]          # C, D, F, G, A
    beat = 60 / 116
    bar = beat * 4
    y = np.zeros_like(t)
    nbars = int(math.ceil(dur / bar)) + 1
    for bi in range(nbars):
        root, q = prog[bi % 4]
        st = bi * bar
        env = np.clip((t - st) / 0.25, 0, 1) * np.clip((st + bar + 0.3 - t) / 0.3, 0, 1)
        for iv in q:                                         # やわらかいパッド
            f = hz(key + root + iv - 12)
            y += env * (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)) * 0.045
        f = hz(key + root - 24)                              # ベース
        y += env * np.sin(2 * np.pi * f * t) * 0.07
        notes = [q[0], q[1], q[2], q[1] + 12 if False else q[2], q[0] + 12, q[2], q[1], q[2]]
        for k, iv in enumerate(notes):                       # 8分のアルペジオ
            ns = st + k * beat / 2
            idx = (t >= ns) & (t < ns + 0.45)
            tt = t[idx] - ns
            f = hz(key + root + iv + 12)
            y[idx] += 0.10 * np.exp(-tt * 7) * (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(4 * np.pi * f * tt))
    for b in np.arange(0, dur, beat):                        # キック
        idx = (t >= b) & (t < b + 0.15); tt = t[idx] - b
        y[idx] += 0.16 * np.sin(2 * np.pi * (95 - 220 * tt) * tt) * np.exp(-tt * 28)
    rng = np.random.default_rng(seed)
    for b in np.arange(beat / 2, dur, beat):                 # 裏拍のハイハット
        idx = (t >= b) & (t < b + 0.05); tt = t[idx] - b
        y[idx] += 0.035 * rng.standard_normal(idx.sum()) * np.exp(-tt * 90)
    y *= np.clip(t / 0.6, 0, 1) * np.clip((dur - t) / 1.5, 0, 1)
    y = (y / max(1e-6, np.abs(y).max()) * 0.5 * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes())

def probe(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True, check=True).stdout)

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
                dur = round(vd + VOICE_LEAD + 0.45, 2)
            # 見出しの位置を、イラストの下の文字エリアに詰める
            y0 = els[0][4]
            sc["layers"] = [(text_layer(t, FB if fw == "B" else FM, int(sz * 0.8), COLORS.get(c, WHITE)),
                             int(930 + (y - y0) * 0.74), float(dl)) for (t, fw, sz, c, y, dl) in els]
            sc["cap_img"] = caption_layer(sc["cap"])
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
        self.header = text_layer(topic.get("header", "AI朝刊 ショート"), FM, 40, MUTED)
        self.date = text_layer(topic.get("date_label", ""), FM, 40, MUTED)
        self.src = text_layer(topic.get("source_label", ""), FR, 30, MUTED)
        self.src_scenes = set(topic.get("source_scenes", [1, len(self.scenes) - 1]))

    def frame(self, i, lt, t0):
        s = self.scenes[i]
        gt = t0 + lt
        fr = self.bg.frame(gt)
        d = ImageDraw.Draw(fr, "RGBA")
        illus.CUR_LT = lt
        illus.ENTER_FROM = -1 if i % 2 == 0 else 1
        il = parts.draw_recipe(s.get("art", {}), lt, gt)
        il = with_alpha(il, ease(lt / 0.3) * ease((s["dur"] - lt) / 0.25))
        fr.paste(il, (0, 200), il)
        fr.paste(self.header, (60, 90), self.header)
        fr.paste(self.date, (W - 60 - self.date.width, 90), self.date)
        d.rounded_rectangle((60, 170, W - 60, 180), 5, fill=(255, 255, 255, 40))
        d.rounded_rectangle((60, 170, 60 + (W - 120) * gt / self.total, 180), 5, fill=ACC + (255,))
        out_fade = ease((s["dur"] - lt) / 0.25)
        for (im, y, dl) in s["layers"]:
            e = ease((lt - dl) / 0.45)
            if e <= 0: continue
            sc = 0.85 + 0.15 * e
            im2 = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC) if sc < 0.999 else im
            im2 = with_alpha(im2, e * out_fade)
            fr.paste(im2, ((W - im2.width) // 2, int(y + (1 - e) * 40)), im2)
        c2 = with_alpha(s["cap_img"], ease(lt / 0.3) * out_fade)
        fr.paste(c2, (60, 1530), c2)
        if i in self.src_scenes and self.src.width > 1:
            fr.paste(self.src, ((W - self.src.width) // 2, 1780), self.src)
        return fr

    def starts(self):
        return np.cumsum([0] + [s["dur"] for s in self.scenes])

    def preview(self, outdir):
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
    a = ap.parse_args()
    topic = json.load(open(a.topic, encoding="utf-8"))
    sh = Short(topic, a.voice_dir)
    work = a.work or os.path.join(os.path.dirname(os.path.abspath(a.out)), "work")
    if a.frames:
        os.makedirs(work, exist_ok=True)
        print(sh.preview(work))
    else:
        sh.render(os.path.abspath(a.out), work)
