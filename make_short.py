#!/usr/bin/env python3
"""AIニュース ショート：話題JSON（topic.json）から縦型ショート動画を作る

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
#   下の約2割（y>1530）はタイトル・チャンネル名、右端（x>890 の y 1000〜1700）はいいね・コメント等のボタン
SAFE_L, SAFE_R = 60, 880                 # 見出し・字幕はこの横幅に収める
SAFE_CX = (SAFE_L + SAFE_R) // 2         # 見出し・字幕の中心（右のボタンを避けて少し左寄せ）
CAP_Y = 1215                             # 字幕の上端（下の約2割より上で終わる位置）
HEAD_Y = 912                             # 見出しの1行目の上端（写真・イラストのすぐ下）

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
    lh = 62
    box = Image.new("RGBA", (SAFE_R - SAFE_L, lh * len(lines) + 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(box)
    d.rounded_rectangle((0, 0, box.width - 1, box.height - 1), 28, fill=(8, 8, 20, 205))
    for i, ln in enumerate(lines):
        d.text(((box.width - f.getlength(ln)) / 2, 22 + i * lh), ln, font=f, fill=WHITE + (255,))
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

PHOTO_BOX = (40, 232, 1040, 900)      # 写真カードの位置（イラスト枠とほぼ同じ。下の見出しと重ならない）

def load_photo(path):
    """写真とクレジットを読み込み、カードより少し大きめ（ズーム用）に切り抜いておく"""
    x0, y0, x1, y1 = PHOTO_BOX
    bw, bh = x1 - x0, y1 - y0
    im = Image.open(path).convert("RGB")
    k = max(bw * 1.16 / im.width, bh * 1.16 / im.height)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    cl = ""
    js = os.path.splitext(path)[0] + ".json"
    if os.path.exists(js):
        cl = json.load(open(js, encoding="utf-8")).get("credit", "")
    return {"im": im, "credit": text_layer(cl, FR, 22, (235, 236, 240)) if cl else None}

def photo_card(ph, lt, dur, k):
    """写真をゆっくり寄りながら少し横に流す（ケン・バーンズ）。角丸・影・下にクレジット"""
    x0, y0, x1, y1 = PHOTO_BOX
    bw, bh = x1 - x0, y1 - y0
    im = ph["im"]
    u = min(1.0, max(0.0, lt / max(1.0, dur)))
    z = 1.0 + 0.06 * u if k % 2 == 0 else 1.06 - 0.06 * u          # 寄る場面と引く場面を交互に
    cw, ch = bw * 1.12 / z, bh * 1.12 / z
    pan = (u - 0.5) * (1 if k % 2 == 0 else -1)
    cx = im.width / 2 + pan * (im.width - cw) * 0.8
    cy = im.height / 2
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
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 6, y0 + 14, x1 + 6, y1 + 14), 34, fill=(0, 0, 0, 120))
    from PIL import ImageFilter
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    lay.alpha_composite(card, (x0, y0))
    ImageDraw.Draw(lay).rounded_rectangle((x0, y0, x1 - 1, y1 - 1), 34, outline=(255, 255, 255, 70), width=3)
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
        self.badge = badge_layer(topic.get("header") or "AIニュース", topic.get("date_label", ""))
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
        if s.get("photo_img"):                                # 実写風：写真カード（art の小物は使わない）
            lay = photo_card(s["photo_img"], lt, s["dur"], i)
            if i == 0:
                lay = with_alpha(lay, ease(lt / 0.35))
        else:
            il = parts.draw_recipe(s.get("art", {}), lt, gt, s["dur"])   # 寄ったり引いたりのカメラ込み
            if i == 0:
                il = with_alpha(il, ease(lt / 0.35))
            il = il.resize((int(il.width * 0.9), int(il.height * 0.9)), Image.BICUBIC)   # 左右が切れないよう少し小さく
            illus._composite(lay, il, (W - il.width) / 2, 250)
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
        # 番組名と日付は、写真・イラストの左上に小さな札で（画面の一番上は時計や戻るボタンで隠れるため）
        fr.alpha_composite(self.badge, (W - 50 - self.badge.width, 246))   # 左上は案内役が出るので右上に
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
