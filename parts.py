"""イラストの小物（部品）と、話題JSONの "art" から場面を組み立てるレシピ描画"""
import math
from PIL import Image, ImageDraw
from illus import robot, bubble, F, ease, IW, IH, ACC, CYAN, paper, bulb, brain, zzz, moon, stars

WHITE, ACC2, MUTED, RED, GREEN = (245, 246, 250), (120, 210, 255), (170, 176, 200), (255, 90, 110), (120, 230, 160)

def server(d, x, y, s, t, alert=False, n=4):
    w, h = 300*s, 110*s
    for k in range(n):
        top = y - n*h/2 + k*h
        d.rounded_rectangle((x - w/2, top + 6*s, x + w/2, top + h - 6*s), 16*s, fill=(52, 62, 96))
        for j in range(3):
            lx = x + w/2 - 40*s - j*34*s
            on = (math.sin(t * (5 + j) + k * 1.7) > 0)
            col = (255, 80, 100) if alert and on else ((120, 240, 170) if on else (40, 60, 70))
            d.ellipse((lx - 10*s, top + h/2 - 10*s, lx + 10*s, top + h/2 + 10*s), fill=col)
        for j in range(4):
            d.line((x - w/2 + 30*s, top + 30*s + j*14*s, x - 30*s, top + 30*s + j*14*s), fill=(90, 105, 150), width=int(5*s))

def glassbox(d, x, y, w, h, crack=0.0, alpha=255):
    d.rounded_rectangle((x - w/2, y - h/2, x + w/2, y + h/2), 30, fill=(120, 210, 255, int(40 * alpha / 255)),
                        outline=(150, 225, 255, alpha), width=10)
    d.line((x - w/2 + 40, y - h/2 + 40, x - w/2 + 140, y - h/2 + 40), fill=(255, 255, 255, int(150 * alpha / 255)), width=10)
    if crack > 0:
        cx, cy = x + w/2, y - 40
        pts = [(cx, cy), (cx - 70, cy + 50), (cx - 30, cy + 110), (cx - 110, cy + 190)]
        n = max(2, int(len(pts) * crack + 0.5))
        d.line(pts[:n], fill=(255, 255, 255, alpha), width=12)
        if crack > 0.5:
            d.line([(cx - 70, cy + 50), (cx - 150, cy + 20)], fill=(255, 255, 255, alpha), width=10)

def globe(d, x, y, r, t):
    d.ellipse((x - r, y - r, x + r, y + r), fill=(40, 110, 170), outline=(140, 220, 255), width=10)
    for k in range(-2, 3):
        yy = y + k * r * 0.38
        hw = math.sqrt(max(0, r*r - (yy - y)**2))
        d.line((x - hw, yy, x + hw, yy), fill=(140, 220, 255, 150), width=6)
    off = (t * 0.5) % 1
    for k in range(3):
        f = ((k / 3 + off) % 1) * 2 - 1
        d.ellipse((x - r * abs(f), y - r, x + r * abs(f), y + r), outline=(140, 220, 255, 150), width=6)

def key(d, x, y, s, a=0.0, col=ACC):
    from illus import rot
    d.ellipse((x - 50*s, y - 50*s, x + 50*s, y + 50*s), outline=col, width=int(22*s))
    shaft = rot([(x + 45*s, y - 12*s), (x + 210*s, y - 12*s), (x + 210*s, y + 12*s), (x + 45*s, y + 12*s)], x, y, a)
    d.polygon(shaft, fill=col)
    for bx in (150, 190):
        tooth = rot([(x + bx*s, y + 10*s), (x + (bx + 20)*s, y + 10*s), (x + (bx + 20)*s, y + 50*s), (x + bx*s, y + 50*s)], x, y, a)
        d.polygon(tooth, fill=col)

def warning(d, x, y, s, t):
    p = 0.6 + 0.4 * math.sin(t * 6)
    d.ellipse((x - 150*s, y - 150*s, x + 150*s, y + 150*s), fill=(255, 60, 80, int(50 * p)))
    d.polygon([(x, y - 110*s), (x + 120*s, y + 90*s), (x - 120*s, y + 90*s)], fill=(255, 200, 60))
    d.text((x - 22*s, y - 60*s), "!", font=F(int(130*s)), fill=(30, 30, 40))

def answer_sheet(d, x, y, s, t):
    d.rounded_rectangle((x - 120*s, y - 150*s, x + 120*s, y + 150*s), 18*s, fill=(250, 248, 240))
    d.text((x - 80*s, y - 125*s), "答え", font=F(int(70*s)), fill=(220, 60, 80))
    for k in range(4):
        d.line((x - 80*s, y + 0*s + k*34*s, x + 80*s, y + 0*s + k*34*s), fill=(190, 196, 215), width=int(8*s))
    g = 0.5 + 0.5 * math.sin(t * 4)
    d.ellipse((x - 170*s, y - 200*s, x + 170*s, y + 200*s), outline=(255, 220, 100, int(80 + 100 * g)), width=int(8*s))

def shield(d, x, y, s, col=(120, 230, 160)):
    d.polygon([(x, y - 140*s), (x + 120*s, y - 90*s), (x + 105*s, y + 50*s), (x, y + 150*s), (x - 105*s, y + 50*s), (x - 120*s, y - 90*s)], fill=col)
    d.line((x - 50*s, y, x - 10*s, y + 45*s, x + 60*s, y - 50*s), fill=(255, 255, 255), width=int(20*s))

def no_sign(d, x, y, r):
    d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 70, 90), width=22)
    d.line((x - r * 0.7, y + r * 0.7, x + r * 0.7, y - r * 0.7), fill=(255, 70, 90), width=22)

def dash_arrow(d, x0, y0, x1, y1, t, col=(255, 90, 110), alpha=255):
    n = 9
    for k in range(n):
        f0 = (k + (t * 2) % 1) / n
        f1 = f0 + 0.5 / n
        if f1 > 1: continue
        d.line((x0 + (x1 - x0) * f0, y0 + (y1 - y0) * f0, x0 + (x1 - x0) * f1, y0 + (y1 - y0) * f1), fill=col + (alpha,), width=18)
    ang = math.atan2(y1 - y0, x1 - x0)
    d.polygon([(x1 + math.cos(ang) * 40, y1 + math.sin(ang) * 40),
               (x1 + math.cos(ang + 2.5) * 40, y1 + math.sin(ang + 2.5) * 40),
               (x1 + math.cos(ang - 2.5) * 40, y1 + math.sin(ang - 2.5) * 40)], fill=col + (alpha,))

def label(d, x, y, txt, size=60, col=(220, 230, 255), alpha=1.0):
    f = F(size)
    w = f.getlength(txt)
    d.rounded_rectangle((x - w/2 - 22, y - size*0.75, x + w/2 + 22, y + size*0.75), 20, fill=(10, 14, 30, int(200 * alpha)))
    d.text((x - w/2, y - size*0.68), txt, font=f, fill=tuple(col[:3]) + (int(255 * alpha),))

def _back(u, k=1.9):
    """行き過ぎてから戻る（アニメの「ぽんっ」）"""
    u = min(max(u, 0.0), 1.0) - 1
    return 1 + (k + 1) * u ** 3 + k * u ** 2

def phone(d, x, y, s, screen=(30, 36, 70)):
    d.rounded_rectangle((x - 150*s, y - 280*s, x + 150*s, y + 280*s), 46*s, fill=(235, 238, 250))
    d.rounded_rectangle((x - 128*s, y - 250*s, x + 128*s, y + 250*s), 30*s, fill=screen)
    d.rounded_rectangle((x - 40*s, y - 238*s, x + 40*s, y - 222*s), 8*s, fill=(235, 238, 250))

def cart(d, x, y, s, t, items=3):
    col = (230, 236, 255)
    d.line((x - 200*s, y - 140*s, x - 150*s, y - 140*s, x - 100*s, y + 60*s, x + 150*s, y + 60*s, x + 190*s, y - 90*s, x - 130*s, y - 90*s),
           fill=col, width=int(20*s), joint="curve")
    for k in range(items):
        bx = x - 80*s + k * 85*s
        h = (80 + 30 * (k % 2)) * s
        c = [(255, 200, 60), (120, 210, 255), (255, 130, 170)][k % 3]
        d.rounded_rectangle((bx - 35*s, y - 90*s - h, bx + 35*s, y - 90*s), 12*s, fill=c)
    for wx in (x - 70*s, x + 120*s):
        d.ellipse((wx - 28*s, y + 85*s, wx + 28*s, y + 141*s), fill=col)

def card(d, x, y, s, digits="•••• •••• •••• 4242", col=(60, 90, 200), alpha=255):
    d.rounded_rectangle((x - 230*s, y - 145*s, x + 230*s, y + 145*s), 30*s, fill=col + (alpha,))
    d.rounded_rectangle((x - 180*s, y - 80*s, x - 100*s, y - 20*s), 10*s, fill=(240, 200, 90, alpha))
    d.text((x - 190*s, y + 30*s), digits, font=F(int(46*s)), fill=(255, 255, 255, alpha))

def wallet(d, x, y, s):
    d.rounded_rectangle((x - 220*s, y - 150*s, x + 220*s, y + 150*s), 40*s, fill=(120, 80, 60))
    d.rounded_rectangle((x - 220*s, y - 150*s, x + 220*s, y - 60*s), 40*s, fill=(150, 100, 75))
    d.rounded_rectangle((x + 60*s, y - 40*s, x + 240*s, y + 50*s), 30*s, fill=(170, 115, 85))
    d.ellipse((x + 160*s, y - 15*s, x + 200*s, y + 25*s), fill=(255, 210, 120))

def fingerprint(d, x, y, s, t, ok=0.0):
    col = GREEN if ok > 0.5 else (150, 200, 255)
    for k in range(6):
        r = (30 + k * 22) * s
        d.arc((x - r, y - r * 1.2, x + r, y + r * 1.2), 200 + k * 6, 520 - k * 6, fill=col, width=int(9*s))
    if ok > 0:
        d.ellipse((x + 80*s, y + 90*s, x + 200*s, y + 210*s), fill=(40, 170, 110, int(255 * ok)))
        d.line((x + 110*s, y + 150*s, x + 135*s, y + 178*s, x + 175*s, y + 120*s), fill=(255, 255, 255, int(255 * ok)), width=int(14*s))

def faceid(d, x, y, s, t):
    c = (150, 200, 255)
    L = 60*s
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        cx, cy = x + sx * 110*s, y + sy * 110*s
        d.line((cx, cy, cx - sx * L, cy), fill=c, width=int(12*s))
        d.line((cx, cy, cx, cy - sy * L), fill=c, width=int(12*s))
    d.ellipse((x - 40*s, y - 40*s, x - 20*s, y - 20*s), fill=c)
    d.ellipse((x + 20*s, y - 40*s, x + 40*s, y - 20*s), fill=c)
    d.arc((x - 50*s, y - 10*s, x + 50*s, y + 50*s), 20, 160, fill=c, width=int(10*s))

def store(d, x, y, s, t):
    d.rectangle((x - 260*s, y - 120*s, x + 260*s, y + 220*s), fill=(60, 70, 120))
    for k in range(6):
        c = (255, 120, 120) if k % 2 == 0 else (255, 245, 240)
        d.polygon([(x - 280*s + k * 93*s, y - 120*s), (x - 187*s + k * 93*s, y - 120*s),
                   (x - 187*s + k * 93*s + 10*s, y - 40*s), (x - 280*s + k * 93*s - 10*s, y - 40*s)], fill=c)
    d.rounded_rectangle((x - 200*s, y + 40*s, x + 200*s, y + 220*s), 12*s, fill=(90, 100, 160))
    d.text((x - 95*s, y + 70*s), "レジ", font=F(int(90*s)), fill=(255, 230, 150))

def flag_us(d, x, y, s):
    w, h = 300*s, 180*s
    for k in range(7):
        d.rectangle((x - w/2, y - h/2 + k * h/7, x + w/2, y - h/2 + (k + 0.5) * h/7), fill=(220, 60, 70))
    d.rectangle((x - w/2, y - h/2 + 0.5 * h/7, x + w/2, y - h/2 + 1 * h/7), fill=(250, 250, 250))
    d.rectangle((x - w/2, y - h/2, x - w/2 + w*0.42, y - h/2 + h*0.54), fill=(50, 70, 150))
    d.rectangle((x - w/2, y - h/2, x + w/2, y + h/2), outline=(240, 240, 250), width=int(6*s))

def flag_jp(d, x, y, s):
    w, h = 300*s, 200*s
    d.rectangle((x - w/2, y - h/2, x + w/2, y + h/2), fill=(250, 250, 250))
    d.ellipse((x - 60*s, y - 60*s, x + 60*s, y + 60*s), fill=(220, 40, 60))

def slider(d, x, y, s, f):
    d.rounded_rectangle((x - 300*s, y - 18*s, x + 300*s, y + 18*s), 18*s, fill=(70, 80, 130))
    d.rounded_rectangle((x - 300*s, y - 18*s, x - 300*s + 600*s * f, y + 18*s), 18*s, fill=ACC)
    kx = x - 300*s + 600*s * f
    d.ellipse((kx - 40*s, y - 40*s, kx + 40*s, y + 40*s), fill=(250, 250, 255))
    d.text((x - 300*s, y - 120*s), "上限", font=F(int(64*s)), fill=(230, 235, 255))


# ---- 追加の小物 -----------------------------------------------------------
def chip(d, x, y, s, t):
    """半導体チップ（GPU・AI計算資源）"""
    for k in range(6):
        o = -150*s + k * 60*s
        for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if sx: d.rectangle((x + sx*170*s - 25*s, y + o - 8*s, x + sx*170*s + 25*s, y + o + 8*s), fill=(200, 205, 220))
            else:  d.rectangle((x + o - 8*s, y + sy*170*s - 25*s, x + o + 8*s, y + sy*170*s + 25*s), fill=(200, 205, 220))
    d.rounded_rectangle((x - 160*s, y - 160*s, x + 160*s, y + 160*s), 24*s, fill=(40, 50, 80))
    g = 0.5 + 0.5 * math.sin(t * 3)
    d.rounded_rectangle((x - 90*s, y - 90*s, x + 90*s, y + 90*s), 16*s, fill=(60, 200, 160) if g > 0.2 else (50, 160, 130))
    d.text((x - 60*s, y - 50*s), "AI", font=F(int(90*s)), fill=(20, 30, 50))

def laptop(d, x, y, s, t):
    d.rounded_rectangle((x - 230*s, y - 200*s, x + 230*s, y + 90*s), 20*s, fill=(220, 225, 240))
    d.rounded_rectangle((x - 205*s, y - 178*s, x + 205*s, y + 70*s), 12*s, fill=(28, 34, 66))
    for k in range(5):
        w = (150 + 120 * ((k * 37) % 3)) * s
        d.rounded_rectangle((x - 180*s, y - 150*s + k * 42*s, x - 180*s + w, y - 130*s + k * 42*s), 8*s,
                            fill=[(120, 210, 255), (255, 200, 60), (170, 180, 210)][k % 3])
    if int(t * 2) % 2: d.rectangle((x - 180*s + 20*s, y + 30*s, x - 180*s + 40*s, y + 55*s), fill=(250, 250, 255))
    d.polygon([(x - 280*s, y + 90*s), (x + 280*s, y + 90*s), (x + 250*s, y + 130*s), (x - 250*s, y + 130*s)], fill=(190, 196, 215))

def coins(d, x, y, s, t, label_txt="$"):
    for k in range(5):
        cy = y + 120*s - k * 45*s
        d.ellipse((x - 130*s, cy - 40*s, x + 130*s, cy + 40*s), fill=(220, 170, 40))
        d.ellipse((x - 130*s, cy - 52*s, x + 130*s, cy + 28*s), fill=(255, 210, 80))
    d.text((x - 30*s, y - 150*s), label_txt, font=F(int(110*s)), fill=(150, 100, 20))

def building(d, x, y, s, t, name=""):
    d.rectangle((x - 170*s, y - 260*s, x + 170*s, y + 220*s), fill=(70, 85, 140))
    d.polygon([(x - 190*s, y - 260*s), (x, y - 330*s), (x + 190*s, y - 260*s)], fill=(90, 105, 170))
    for r in range(5):
        for c in range(3):
            on = (math.sin(t * 2 + r * 1.3 + c) > -0.3)
            d.rectangle((x - 130*s + c * 95*s, y - 220*s + r * 80*s, x - 75*s + c * 95*s, y - 170*s + r * 80*s),
                        fill=(255, 220, 140) if on else (50, 60, 100))
    d.rectangle((x - 40*s, y + 140*s, x + 40*s, y + 220*s), fill=(40, 50, 90))
    if name:
        f = F(int(56*s)); w = f.getlength(name)
        d.rounded_rectangle((x - w/2 - 20*s, y - 420*s, x + w/2 + 20*s, y - 340*s), 18*s, fill=(250, 250, 255))
        d.text((x - w/2, y - 418*s), name, font=f, fill=(30, 40, 80))

def chart(d, x, y, s, t, up=True, f=1.0):
    base = y + 200*s
    hs = [0.3, 0.45, 0.6, 0.95] if up else [0.95, 0.7, 0.5, 0.25]
    for k, h in enumerate(hs):
        bx = x - 230*s + k * 125*s
        col = (ACC if up else RED) if k == (3 if up else 3) else (150, 170, 230)
        d.rounded_rectangle((bx, base - 380*s * h * f, bx + 90*s, base), 14*s, fill=col)
    pts = [(x - 185*s + k * 125*s, base - 380*s * h * f - 40*s) for k, h in enumerate(hs)]
    d.line(pts, fill=(255, 255, 255), width=int(14*s))
    tx, ty = pts[-1]
    a = -0.6 if up else 0.6
    d.polygon([(tx + 40*s, ty + a * 40*s), (tx - 10*s, ty - 30*s), (tx - 10*s, ty + 30*s)] if False else
              [(tx + 30*s, ty + (-30*s if up else 30*s)), (tx - 30*s, ty), (tx + 10*s, ty + (25*s if up else -25*s))], fill=(255, 255, 255))

def lock(d, x, y, s, t, opened=False):
    sh = -60*s if opened else 0
    d.arc((x - 110*s, y - 260*s + sh, x + 110*s, y - 20*s + sh), 180, 360, fill=(200, 205, 220), width=int(36*s))
    d.line((x - 92*s, y - 140*s + sh, x - 92*s, y - 40*s), fill=(200, 205, 220), width=int(36*s))
    d.line((x + 92*s, y - 140*s + sh, x + 92*s, y - 40*s + sh), fill=(200, 205, 220), width=int(36*s))
    d.rounded_rectangle((x - 170*s, y - 60*s, x + 170*s, y + 200*s), 30*s, fill=(255, 200, 60))
    d.ellipse((x - 30*s, y + 30*s, x + 30*s, y + 90*s), fill=(90, 70, 20))
    d.rectangle((x - 12*s, y + 70*s, x + 12*s, y + 140*s), fill=(90, 70, 20))

def chat(d, x, y, s, t, txt=""):
    d.rounded_rectangle((x - 230*s, y - 160*s, x + 230*s, y + 110*s), 60*s, fill=(250, 250, 255))
    d.polygon([(x - 120*s, y + 100*s), (x - 40*s, y + 100*s), (x - 150*s, y + 190*s)], fill=(250, 250, 255))
    if txt:
        f = F(int(80*s)); w = f.getlength(txt)
        d.text((x - w/2, y - 100*s), txt, font=f, fill=(40, 50, 90))
    else:
        for k in range(3):
            ph = math.sin(t * 5 - k * 0.8)
            d.ellipse((x - 120*s + k * 120*s - 28*s, y - 50*s - 28*s - ph * 10*s, x - 120*s + k * 120*s + 28*s, y - 50*s + 28*s - ph * 10*s),
                      fill=(120, 130, 170))

def scale_law(d, x, y, s, t):
    """天秤（法律・規制・裁判）"""
    tilt = math.sin(t * 1.2) * 0.12
    d.rectangle((x - 14*s, y - 200*s, x + 14*s, y + 170*s), fill=(220, 190, 110))
    d.rounded_rectangle((x - 130*s, y + 160*s, x + 130*s, y + 200*s), 14*s, fill=(220, 190, 110))
    lx, ly = x - 220*s, y - 170*s + tilt * 220*s
    rx, ry = x + 220*s, y - 170*s - tilt * 220*s
    d.line((lx, ly, rx, ry), fill=(240, 210, 130), width=int(16*s))
    d.ellipse((x - 30*s, y - 230*s, x + 30*s, y - 170*s), fill=(240, 210, 130))
    for px, py in ((lx, ly), (rx, ry)):
        d.line((px, py, px - 70*s, py + 140*s), fill=(240, 210, 130), width=int(6*s))
        d.line((px, py, px + 70*s, py + 140*s), fill=(240, 210, 130), width=int(6*s))
        d.chord((px - 100*s, py + 100*s, px + 100*s, py + 190*s), 0, 180, fill=(240, 210, 130))

def people(d, x, y, s, t, n=3, worried=False):
    for k in range(n):
        px = x + (k - (n - 1) / 2) * 150*s
        bob = math.sin(t * 2 + k) * 6*s
        col = [(255, 170, 120), (140, 190, 255), (180, 230, 160), (255, 200, 90)][k % 4]
        d.ellipse((px - 55*s, y - 170*s + bob, px + 55*s, y - 60*s + bob), fill=(255, 220, 190))
        d.rounded_rectangle((px - 75*s, y - 50*s + bob, px + 75*s, y + 150*s), 50*s, fill=col)
        ey = y - 120*s + bob
        d.ellipse((px - 25*s, ey - 7*s, px - 11*s, ey + 7*s), fill=(60, 50, 50))
        d.ellipse((px + 11*s, ey - 7*s, px + 25*s, ey + 7*s), fill=(60, 50, 50))
        if worried:
            d.arc((px - 20*s, ey + 25*s, px + 20*s, ey + 50*s), 200, 340, fill=(60, 50, 50), width=int(5*s))
        else:
            d.arc((px - 20*s, ey + 10*s, px + 20*s, ey + 40*s), 20, 160, fill=(60, 50, 50), width=int(5*s))

def doc(d, x, y, s, t, title=""):
    for k in range(3):
        o = (2 - k) * 22*s
        d.rounded_rectangle((x - 150*s + o, y - 200*s - o, x + 150*s + o, y + 200*s - o), 18*s,
                            fill=(250, 248, 240) if k == 2 else (215, 215, 225))
    if title:
        f = F(int(60*s)); w = f.getlength(title)
        d.text((x - w/2, y - 170*s), title, font=f, fill=(220, 60, 80))
    for k in range(5):
        d.line((x - 110*s, y - 60*s + k * 50*s, x + 110*s - (60*s if k == 4 else 0), y - 60*s + k * 50*s), fill=(190, 196, 215), width=int(10*s))

def big_text(d, x, y, s, t, txt="?", col=ACC):
    f = F(int(220*s)); w = f.getlength(txt)
    d.text((x - w/2, y - 160*s + math.sin(t * 2) * 10*s), txt, font=f, fill=col)

def clock(d, x, y, s, t):
    d.ellipse((x - 180*s, y - 180*s, x + 180*s, y + 180*s), fill=(250, 250, 255), outline=(150, 170, 230), width=int(16*s))
    for k in range(12):
        a = k * math.pi / 6
        d.line((x + math.sin(a) * 140*s, y - math.cos(a) * 140*s, x + math.sin(a) * 160*s, y - math.cos(a) * 160*s), fill=(90, 100, 140), width=int(8*s))
    a1, a2 = t * 0.4, t * 3
    d.line((x, y, x + math.sin(a1) * 80*s, y - math.cos(a1) * 80*s), fill=(40, 50, 80), width=int(16*s))
    d.line((x, y, x + math.sin(a2) * 130*s, y - math.cos(a2) * 130*s), fill=(220, 60, 80), width=int(8*s))

# ---- 小物の一覧（名前 → 描き方）。sc=1で縦横およそ450px（2倍解像度の画面上） ----
def _P(fn, base, **fixed):
    return lambda d, x, y, sc, t, lt, o: fn(d, x, y, base * sc, t, **{**fixed, **o})

PROPS = {
    "server":      lambda d, x, y, sc, t, lt, o: server(d, x, y, 1.0 * sc, t, alert=o.get("alert", False)),
    "globe":       lambda d, x, y, sc, t, lt, o: globe(d, x, y, 200 * sc + 1, t),
    "key":         lambda d, x, y, sc, t, lt, o: key(d, x - 100 * sc, y, 1.3 * sc, -0.2),
    "warning":     lambda d, x, y, sc, t, lt, o: warning(d, x, y, 1.6 * sc, t),
    "answer_sheet":lambda d, x, y, sc, t, lt, o: answer_sheet(d, x, y, 1.1 * sc, t),
    "shield":      lambda d, x, y, sc, t, lt, o: shield(d, x, y, 1.4 * sc),
    "no_sign":     lambda d, x, y, sc, t, lt, o: no_sign(d, x, y, 200 * sc + 1),
    "phone":       lambda d, x, y, sc, t, lt, o: phone(d, x, y, 0.85 * sc),
    "cart":        lambda d, x, y, sc, t, lt, o: cart(d, x, y + 60 * sc, 1.1 * sc, t),
    "card":        lambda d, x, y, sc, t, lt, o: card(d, x, y, 0.95 * sc, digits=o.get("text", "•••• •••• •••• 4242")),
    "wallet":      lambda d, x, y, sc, t, lt, o: wallet(d, x, y, 1.0 * sc),
    "fingerprint": lambda d, x, y, sc, t, lt, o: fingerprint(d, x, y, 1.3 * sc, t, ok=o.get("ok", 0.0)),
    "faceid":      lambda d, x, y, sc, t, lt, o: faceid(d, x, y, 1.6 * sc, t),
    "store":       lambda d, x, y, sc, t, lt, o: store(d, x, y - 50 * sc, 0.85 * sc, t),
    "flag_us":     lambda d, x, y, sc, t, lt, o: flag_us(d, x, y, 1.4 * sc),
    "flag_jp":     lambda d, x, y, sc, t, lt, o: flag_jp(d, x, y, 1.4 * sc),
    "slider":      lambda d, x, y, sc, t, lt, o: slider(d, x, y + 40 * sc, 0.7 * sc, 0.3 + 0.5 * ease(lt / 2.0)),
    "bulb":        lambda d, x, y, sc, t, lt, o: bulb(d, x, y, 2.0 * sc, t),
    "brain":       lambda d, x, y, sc, t, lt, o: brain(d, x, y, 1.2 * sc, t),
    "paper":       lambda d, x, y, sc, t, lt, o: paper(d, x, y, 2.4 * sc, 0.08 * math.sin(t * 2)),
    "chip":        _P(chip, 1.25),
    "laptop":      _P(laptop, 1.0),
    "coins":       lambda d, x, y, sc, t, lt, o: coins(d, x, y, 1.3 * sc, t, label_txt=o.get("text", "$")),
    "building":    lambda d, x, y, sc, t, lt, o: building(d, x, y + 40 * sc, 0.9 * sc, t, name=o.get("text", "")),
    "chart_up":    lambda d, x, y, sc, t, lt, o: chart(d, x, y, 1.0 * sc, t, True, ease(lt / 1.5)),
    "chart_down":  lambda d, x, y, sc, t, lt, o: chart(d, x, y, 1.0 * sc, t, False, ease(lt / 1.5)),
    "lock":        lambda d, x, y, sc, t, lt, o: lock(d, x, y, 1.1 * sc, t, opened=o.get("opened", False)),
    "chat":        lambda d, x, y, sc, t, lt, o: chat(d, x, y, 1.0 * sc, t, txt=o.get("text", "")),
    "scale":       _P(scale_law, 1.1),
    "people":      lambda d, x, y, sc, t, lt, o: people(d, x, y + 40 * sc, 1.1 * sc, t, n=o.get("n", 3), worried=o.get("worried", False)),
    "doc":         lambda d, x, y, sc, t, lt, o: doc(d, x, y, 1.1 * sc, t, title=o.get("text", "")),
    "big_text":    lambda d, x, y, sc, t, lt, o: big_text(d, x, y, 1.0 * sc, t, txt=o.get("text", "?"), col=tuple(o.get("color", ACC))),
    "clock":       _P(clock, 1.1),
    "robot":       lambda d, x, y, sc, t, lt, o: robot(d, x, y + 60 * sc, 1.05 * sc, t, o.get("mode", "open")),
}

# ---- 追加の小物（ニュースでよく出るもの） -----------------------------------
def browser(d, x, y, s, t, url=""):
    """ブラウザの画面（ウェブサービス・サイト）"""
    d.rounded_rectangle((x - 240*s, y - 180*s, x + 240*s, y + 180*s), 26*s, fill=(236, 240, 252))
    d.rounded_rectangle((x - 240*s, y - 180*s, x + 240*s, y - 110*s), 26*s, fill=(200, 208, 232))
    d.rectangle((x - 240*s, y - 135*s, x + 240*s, y - 110*s), fill=(200, 208, 232))
    for k, c in enumerate([(255, 110, 110), (255, 200, 80), (110, 220, 140)]):
        d.ellipse((x - 215*s + k * 38*s, y - 158*s, x - 191*s + k * 38*s, y - 134*s), fill=c)
    d.rounded_rectangle((x - 90*s, y - 162*s, x + 220*s, y - 128*s), 17*s, fill=(250, 251, 255))
    if url:
        f = F(int(26*s)); d.text((x - 75*s, y - 160*s), url[:18], font=f, fill=(90, 100, 140))
    d.rounded_rectangle((x - 205*s, y - 85*s, x + 205*s, y - 5*s), 14*s, fill=(140, 180, 255))
    for k in range(3):
        w = (360 - 90 * (k % 2)) * s
        d.rounded_rectangle((x - 205*s, y + 20*s + k * 46*s, x - 205*s + w, y + 46*s + k * 46*s), 10*s, fill=(205, 212, 232))
    g = (t * 0.6) % 1                                   # 読み込み中のバー
    d.rounded_rectangle((x - 205*s, y + 158*s, x - 205*s + 410*s * g, y + 168*s), 5*s, fill=(120, 210, 255))

def code(d, x, y, s, t, title=""):
    """コードの編集画面（プログラム・開発）"""
    d.rounded_rectangle((x - 240*s, y - 190*s, x + 240*s, y + 190*s), 24*s, fill=(26, 30, 54))
    d.rounded_rectangle((x - 240*s, y - 190*s, x + 240*s, y - 130*s), 24*s, fill=(44, 50, 84))
    d.rectangle((x - 240*s, y - 150*s, x + 240*s, y - 130*s), fill=(44, 50, 84))
    if title:
        f = F(int(34*s)); d.text((x - 210*s, y - 182*s), title[:14], font=f, fill=(255, 200, 90))
    cols = [(120, 210, 255), (255, 200, 60), (190, 150, 255), (120, 230, 160), (255, 130, 170)]
    shown = 1 + int((t * 2.2) % 9)                      # 1行ずつ打ち込まれていく
    for k in range(min(shown, 7)):
        ind = (k % 3) * 34*s
        w = (140 + (k * 53) % 170) * s
        yy = y - 105*s + k * 40*s
        d.rounded_rectangle((x - 205*s + ind, yy, x - 205*s + ind + w, yy + 18*s), 9*s, fill=cols[k % 5])
        if k == min(shown, 7) - 1 and int(t * 3) % 2:
            d.rectangle((x - 195*s + ind + w, yy - 4*s, x - 185*s + ind + w, yy + 22*s), fill=(250, 250, 255))

def magnifier(d, x, y, s, t):
    """虫めがね（調査・分析・発見）"""
    d.line((x + 85*s, y + 85*s, x + 215*s, y + 215*s), fill=(120, 90, 70), width=int(52*s))
    d.ellipse((x - 175*s, y - 175*s, x + 135*s, y + 135*s), fill=(210, 215, 235))
    d.ellipse((x - 145*s, y - 145*s, x + 105*s, y + 105*s), fill=(150, 215, 255, 200))
    d.chord((x - 120*s, y - 125*s, x + 20*s, y + 15*s), 140, 250, fill=(255, 255, 255, 170))

def cloud(d, x, y, s, t):
    """クラウド"""
    c = (240, 244, 255)
    for (ox, oy, r) in ((-130, 30, 95), (-40, -45, 130), (90, -10, 110), (165, 50, 80)):
        d.ellipse((x + (ox - r)*s, y + (oy - r)*s, x + (ox + r)*s, y + (oy + r)*s), fill=c)
    d.rounded_rectangle((x - 210*s, y + 20*s, x + 240*s, y + 130*s), 55*s, fill=c)

def mail(d, x, y, s, t):
    """メール"""
    d.rounded_rectangle((x - 230*s, y - 150*s, x + 230*s, y + 150*s), 26*s, fill=(245, 247, 255))
    d.line((x - 220*s, y - 135*s, x, y + 20*s, x + 220*s, y - 135*s), fill=(160, 170, 210), width=int(18*s), joint="curve")
    d.ellipse((x + 150*s, y - 200*s, x + 250*s, y - 100*s), fill=(255, 90, 110))

def calendar(d, x, y, s, t, txt=""):
    """カレンダー（日付・期限）"""
    d.rounded_rectangle((x - 200*s, y - 200*s, x + 200*s, y + 200*s), 30*s, fill=(250, 250, 255))
    d.rounded_rectangle((x - 200*s, y - 200*s, x + 200*s, y - 90*s), 30*s, fill=(235, 80, 100))
    d.rectangle((x - 200*s, y - 120*s, x + 200*s, y - 90*s), fill=(235, 80, 100))
    for k in (-1, 1):
        d.rounded_rectangle((x + k * 110*s - 14*s, y - 235*s, x + k * 110*s + 14*s, y - 165*s), 12*s, fill=(120, 130, 170))
    if txt:
        f = F(int((150 if len(txt) <= 3 else 100 if len(txt) <= 5 else 70) * s)); w = f.getlength(txt)
        bb = f.getbbox(txt)
        d.text((x - w/2, y + 50*s - (bb[1] + bb[3]) / 2), txt, font=f, fill=(40, 50, 90))
    else:
        for r in range(3):
            for c in range(4):
                d.rounded_rectangle((x - 160*s + c * 85*s, y - 60*s + r * 80*s, x - 110*s + c * 85*s, y - 20*s + r * 80*s), 8*s, fill=(205, 212, 232))

def trophy(d, x, y, s, t):
    """トロフィー（1位・記録・勝者）"""
    gold, dk = (255, 205, 70), (220, 160, 40)
    d.arc((x - 230*s, y - 170*s, x - 50*s, y + 30*s), 90, 270, fill=dk, width=int(30*s))
    d.arc((x + 50*s, y - 170*s, x + 230*s, y + 30*s), 270, 90, fill=dk, width=int(30*s))
    d.chord((x - 170*s, y - 330*s, x + 170*s, y + 70*s), 0, 180, fill=gold)
    d.rectangle((x - 170*s, y - 200*s, x + 170*s, y - 130*s), fill=gold)
    d.rectangle((x - 30*s, y + 60*s, x + 30*s, y + 140*s), fill=dk)
    d.rounded_rectangle((x - 130*s, y + 130*s, x + 130*s, y + 200*s), 16*s, fill=(120, 90, 60))
    g = 0.5 + 0.5 * math.sin(t * 3)
    d.polygon([(x, y - 120*s), (x + 22*s, y - 72*s), (x + 72*s, y - 66*s), (x + 34*s, y - 32*s), (x + 45*s, y + 18*s),
               (x, y - 8*s), (x - 45*s, y + 18*s), (x - 34*s, y - 32*s), (x - 72*s, y - 66*s), (x - 22*s, y - 72*s)],
              fill=(255, 250, 200) if g > 0.3 else (255, 235, 150))

def database(d, x, y, s, t):
    """データベース（データ・記憶）"""
    for k in range(3):
        cy = y + 110*s - k * 110*s
        on = 0.5 + 0.5 * math.sin(t * 3 + k)
        d.rectangle((x - 180*s, cy - 50*s, x + 180*s, cy + 50*s), fill=(70, 100, 170))
        d.ellipse((x - 180*s, cy + 10*s, x + 180*s, cy + 90*s), fill=(70, 100, 170))
        d.ellipse((x - 180*s, cy - 90*s, x + 180*s, cy - 10*s), fill=(120, 160, 230))
        d.ellipse((x + 110*s, cy + 15*s, x + 140*s, cy + 45*s), fill=(120, 240, 170) if on > 0.4 else (50, 80, 90))

def gear(d, x, y, s, t, col=(170, 180, 210)):
    """歯車（仕組み・設定・自動化）。回る"""
    a0 = t * 0.9
    pts = []
    for k in range(40):
        a = a0 + k * math.pi / 20
        r = (190 if (k // 2) % 2 == 0 else 150) * s
        pts.append((x + math.cos(a) * r, y + math.sin(a) * r))
    d.polygon(pts, fill=col)
    d.ellipse((x - 70*s, y - 70*s, x + 70*s, y + 70*s), fill=(60, 70, 110))

def tag(d, x, y, s, t, txt="", col=(255, 200, 60)):
    """文字のバッジ（製品名・数字・キーワードを大きく見せる）"""
    f = F(int(110*s)); w = f.getlength(txt or "?"); bb = f.getbbox(txt or "?")
    pw = max(w, 160*s) + 110*s
    tc = (30, 30, 50) if sum(col[:3]) > 450 else (250, 250, 255)
    d.rounded_rectangle((x - pw/2, y - 95*s, x + pw/2, y + 95*s), 95*s, fill=tuple(col[:3]))
    d.text((x - w/2, y - (bb[1] + bb[3]) / 2), txt or "?", font=f, fill=tc)

def news(d, x, y, s, t, title=""):
    """新聞・ニュース記事"""
    d.rounded_rectangle((x - 220*s, y - 230*s, x + 220*s, y + 230*s), 16*s, fill=(246, 244, 236))
    d.rectangle((x - 190*s, y - 200*s, x + 190*s, y - 150*s), fill=(40, 44, 60))
    f = F(int(36*s)); d.text((x - 180*s, y - 198*s), "NEWS", font=f, fill=(250, 250, 255))
    if title:
        f = F(int(62*s)); w = min(f.getlength(title), 380*s)
        d.text((x - w/2, y - 135*s), title[:6], font=f, fill=(220, 60, 80))
    d.rectangle((x - 190*s, y - 30*s, x - 10*s, y + 110*s), fill=(180, 196, 230))
    for k in range(6):
        d.line((x + 10*s, y - 20*s + k * 26*s, x + 190*s, y - 20*s + k * 26*s), fill=(170, 175, 195), width=int(8*s))
    for k in range(3):
        d.line((x - 190*s, y + 145*s + k * 26*s, x + 190*s, y + 145*s + k * 26*s), fill=(170, 175, 195), width=int(8*s))

def bolt(d, x, y, s, t):
    """電気・電力・スピード"""
    g = 0.6 + 0.4 * math.sin(t * 5)
    d.ellipse((x - 200*s, y - 200*s, x + 200*s, y + 200*s), fill=(255, 220, 80, int(40 * g)))
    d.polygon([(x + 40*s, y - 230*s), (x - 130*s, y + 30*s), (x - 10*s, y + 30*s), (x - 60*s, y + 230*s),
               (x + 130*s, y - 40*s), (x + 10*s, y - 40*s)], fill=(255, 215, 60))

def car(d, x, y, s, t):
    """車（自動運転）"""
    d.rounded_rectangle((x - 260*s, y - 40*s, x + 260*s, y + 90*s), 40*s, fill=(80, 150, 255))
    d.polygon([(x - 150*s, y - 40*s), (x - 80*s, y - 150*s), (x + 100*s, y - 150*s), (x + 170*s, y - 40*s)], fill=(80, 150, 255))
    d.polygon([(x - 120*s, y - 50*s), (x - 70*s, y - 125*s), (x - 5*s, y - 125*s), (x - 5*s, y - 50*s)], fill=(200, 230, 255))
    d.polygon([(x + 15*s, y - 50*s), (x + 15*s, y - 125*s), (x + 90*s, y - 125*s), (x + 140*s, y - 50*s)], fill=(200, 230, 255))
    d.ellipse((x + 215*s, y - 10*s, x + 255*s, y + 25*s), fill=(255, 240, 160))
    for wx in (x - 150*s, x + 150*s):
        d.ellipse((wx - 62*s, y + 30*s, wx + 62*s, y + 154*s), fill=(40, 44, 60))
        d.ellipse((wx - 28*s, y + 64*s, wx + 28*s, y + 120*s), fill=(190, 196, 215))
        a = -t * 6
        d.line((wx, y + 92*s, wx + math.cos(a) * 26*s, y + 92*s + math.sin(a) * 26*s), fill=(90, 96, 120), width=int(8*s))

def video(d, x, y, s, t):
    """動画・映像"""
    d.rounded_rectangle((x - 250*s, y - 160*s, x + 250*s, y + 160*s), 30*s, fill=(40, 46, 80))
    d.rounded_rectangle((x - 225*s, y - 135*s, x + 225*s, y + 135*s), 18*s, fill=(70, 90, 150))
    g = 1 + 0.06 * math.sin(t * 4)
    d.ellipse((x - 85*s*g, y - 85*s*g, x + 85*s*g, y + 85*s*g), fill=(255, 90, 110))
    d.polygon([(x - 28*s, y - 45*s), (x + 50*s, y), (x - 28*s, y + 45*s)], fill=(255, 255, 255))

def map_pin(d, x, y, s, t):
    """場所・地域・拠点"""
    d.ellipse((x - 120*s, y + 170*s, x + 120*s, y + 220*s), fill=(0, 0, 0, 60))
    d.polygon([(x - 120*s, y - 60*s), (x, y + 200*s), (x + 120*s, y - 60*s)], fill=(255, 80, 100))
    d.ellipse((x - 150*s, y - 240*s, x + 150*s, y + 60*s), fill=(255, 80, 100))
    d.ellipse((x - 60*s, y - 150*s, x + 60*s, y - 30*s), fill=(255, 240, 240))

def arrow_big(d, x, y, s, t, col=(120, 210, 255)):
    """大きな矢印（→ 変化・移行）"""
    off = math.sin(t * 3) * 14*s
    d.polygon([(x - 220*s + off, y - 60*s), (x + 60*s + off, y - 60*s), (x + 60*s + off, y - 150*s), (x + 230*s + off, y),
               (x + 60*s + off, y + 150*s), (x + 60*s + off, y + 60*s), (x - 220*s + off, y + 60*s)], fill=tuple(col[:3]))

def big_text_count(d, x, y, s, t, lt, txt="?", col=ACC, appear=0.0, count=False):
    """大きな文字。count=True なら数字が0から数え上がる"""
    import re
    if count:
        m = re.search(r"\d[\d,]*(\.\d+)?", txt)
        if m:
            raw = m.group(0)
            val = float(raw.replace(",", ""))
            dec = len(m.group(1)) - 1 if m.group(1) else 0
            f = ease((lt - appear) / 1.1)
            v = val * f
            s_v = f"{v:,.{dec}f}" if "," in raw else f"{v:.{dec}f}"
            txt = txt[:m.start()] + s_v + txt[m.end():]
    big_text(d, x, y, s, t, txt=txt, col=col)

# ---- 小物の一覧（名前 → 描き方）。sc=1で縦横およそ450px（2倍解像度の画面上） ----
PROPS.update({
    "browser":   lambda d, x, y, sc, t, lt, o: browser(d, x, y, 1.0 * sc, t, url=o.get("text", "")),
    "code":      lambda d, x, y, sc, t, lt, o: code(d, x, y, 1.0 * sc, t, title=o.get("text", "")),
    "magnifier": _P(magnifier, 1.1),
    "cloud":     _P(cloud, 1.1),
    "mail":      _P(mail, 1.0),
    "calendar":  lambda d, x, y, sc, t, lt, o: calendar(d, x, y, 1.0 * sc, t, txt=o.get("text", "")),
    "trophy":    _P(trophy, 1.0),
    "database":  _P(database, 1.1),
    "gear":      lambda d, x, y, sc, t, lt, o: gear(d, x, y, 1.1 * sc, t),
    "tag":       lambda d, x, y, sc, t, lt, o: tag(d, x, y, 1.0 * sc, t, txt=o.get("text", ""), col=tuple(o.get("color", ACC))),
    "news":      lambda d, x, y, sc, t, lt, o: news(d, x, y, 1.0 * sc, t, title=o.get("text", "")),
    "bolt":      _P(bolt, 1.0),
    "car":       _P(car, 0.9),
    "video":     _P(video, 0.95),
    "map_pin":   _P(map_pin, 1.0),
    "arrow":     lambda d, x, y, sc, t, lt, o: arrow_big(d, x, y, 1.0 * sc, t, col=tuple(o.get("color", (120, 210, 255)))),
})
FLAT = {"big_text", "chat", "tag", "code", "browser", "news", "calendar"}   # 立体の陰影を付けない（文字をくっきり）

# ---- 場面の組み立て -------------------------------------------------------
def _layout(n):
    """小物の配置（2倍解像度の画面上の中心座標と大きさ）。画面の横いっぱいを使う"""
    cy = IH * 0.5
    if n == 1: return [(IW * 0.5, cy - 20, 1.75)]
    if n == 2: return [(IW * 0.28, cy, 1.3)]  + [(IW * 0.72, cy, 1.3)]
    return [(IW * 0.18, cy, 1.02), (IW * 0.5, cy, 1.02), (IW * 0.82, cy, 1.02)]

PREVIEW_WIDE = False   # 確認用の静止画では寄らずに全体を写す

def _delays(props):
    return [float(p.get("delay", 0.2 + 0.5 * k)) for k, p in enumerate(props)]

def camera(art, props, lay, lt, dur):
    """寄ったり引いたり。小物が出るたびにそこへ寄り、最後は全体へ引く。返り値 (中心x, 中心y, 倍率)"""
    W0, H0 = IW / 2, IH / 2
    mode = art.get("zoom", "auto")
    if mode in ("none", False) or not props or PREVIEW_WIDE:
        return W0, H0, 1.0
    keys = [(0.0, W0, H0, 1.0)]
    if len(props) == 1:
        x, y, sc = lay[0]
        keys += [(min(2.2, dur * 0.45), x, y + 40, 1.22), (max(2.3, dur - 1.6), x, y + 40, 1.22), (dur, W0, H0, 1.02)]
    else:
        tprev = -9.0
        for k, (dl, (x, y, sc)) in enumerate(zip(_delays(props), lay)):
            t0 = max(dl + 0.1, tprev + 1.5)
            if t0 + 1.1 > dur - 1.4: break
            z = 1.26 if len(props) == 3 else 1.2
            keys += [(t0 + 0.55, x, y + 60 * sc, z), (t0 + 1.25, x, y + 60 * sc, z)]
            tprev = t0
        last = keys[-1][0]
        keys += [(min(dur, last + 0.8), W0, H0, 1.0), (dur, W0, H0, 1.05)]
    keys.sort(key=lambda k: k[0])
    if lt <= keys[0][0]: return keys[0][1:]
    for (ta, xa, ya, za), (tb, xb, yb, zb) in zip(keys, keys[1:]):
        if lt <= tb:
            f = (lt - ta) / max(1e-3, tb - ta)
            f = f * f * (3 - 2 * f)
            return xa + (xb - xa) * f, ya + (yb - ya) * f, za + (zb - za) * f
    return keys[-1][1:]

def _prop_layer(fn, opts, sc, gt, lt, size):
    """小物を1つ、専用の透明レイヤーに描く（回転・拡大・揺れを付けるため）"""
    lay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    fn(ImageDraw.Draw(lay, "RGBA"), size / 2, size / 2, sc, gt, lt, opts)
    return lay

def _flow(o, a, b, ra, rb, gt, e, col=(120, 210, 255)):
    """小物aから小物bへ、光の粒が流れる矢印（データ・お金・情報の移動）"""
    (xa, ya), (xb, yb) = a, b
    dx, dy = xb - xa, yb - ya
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    x0, y0 = xa + ux * ra, ya + uy * ra
    x1, y1 = xb - ux * rb, yb - uy * rb
    L2 = math.hypot(x1 - x0, y1 - y0)
    if L2 < 40: return
    xe, ye = x0 + (x1 - x0) * e, y0 + (y1 - y0) * e
    o.line((x0, y0, xe, ye), fill=col + (90,), width=10)
    for k in range(4):                                   # 流れる光の粒
        f = ((gt * 0.8 + k / 4) % 1) * e
        px, py = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
        o.ellipse((px - 26, py - 26, px + 26, py + 26), fill=col + (70,))
        o.ellipse((px - 13, py - 13, px + 13, py + 13), fill=(255, 255, 255, 230))
    if e > 0.95:
        ang = math.atan2(y1 - y0, x1 - x0)
        o.polygon([(x1 + math.cos(ang) * 34, y1 + math.sin(ang) * 34),
                   (x1 + math.cos(ang + 2.4) * 40, y1 + math.sin(ang + 2.4) * 40),
                   (x1 + math.cos(ang - 2.4) * 40, y1 + math.sin(ang - 2.4) * 40)], fill=col + (230,))

def mascot(art, lt, gt):
    """案内役のキャラ（小さく左上に）。art の "robot" が null なら出さない。返り値 1080x680 RGBA か None"""
    from illus import shade3d
    mode = art.get("robot")
    if not mode: return None
    im = Image.new("RGBA", (IW, IH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    robot(d, 200, 150, 0.42, gt, mode)
    if mode == "sleep": zzz(d, 330, 40, gt, 0.6)
    out = shade3d(im.crop((0, 0, 1000, 600)).resize((500, 300), Image.LANCZOS), r_fine=3, r_broad=10)
    big = Image.new("RGBA", (1080, 680), (0, 0, 0, 0))
    big.alpha_composite(out, (0, 0))
    if art.get("bubble"):
        e = ease((lt - 0.5) / 0.4)
        if e > 0:
            bd = ImageDraw.Draw(big, "RGBA")
            txt = art["bubble"]; f = F(40); w = f.getlength(txt)
            bx0, by0 = 175, 18
            bd.rounded_rectangle((bx0, by0, bx0 + w + 50, by0 + 70), 26, fill=(255, 255, 255, int(240 * e)))
            bd.polygon([(bx0 + 8, by0 + 50), (bx0 - 18, by0 + 74), (bx0 + 30, by0 + 62)], fill=(255, 255, 255, int(240 * e)))
            bd.text((bx0 + 25, by0 + 10), txt, font=f, fill=(50, 50, 80, int(255 * e)))
    return big

def draw_recipe(art, lt, gt, dur=6.0):
    """場面の "art" 指定からイラストを描く（物は立体化、文字は平らなまま重ねる）。返り値 1080x680 RGBA"""
    from illus import shade3d
    im = Image.new("RGBA", (IW, IH), (0, 0, 0, 0))
    ov = Image.new("RGBA", (IW, IH), (0, 0, 0, 0))
    o = ImageDraw.Draw(ov, "RGBA")
    props = art.get("props", [])[:3]
    lay = _layout(len(props))
    dls = _delays(props)
    flows = art.get("flow") or ([[0, 1]] if art.get("arrow") and len(props) >= 2 else [])
    vis = []
    for k, (p_, (x, y, sc), dl) in enumerate(zip(props, lay, dls)):
        u = (lt - dl) / 0.6
        vis.append(u)
        if u <= 0: continue
        e = ease(u)
        typ = p_.get("type")
        known = typ in PROPS
        opts = {kk: vv for kk, vv in p_.items() if kk not in ("type", "label", "delay", "move", "from")} if known else {"text": "?"}
        if typ == "big_text":
            fn = lambda d, x_, y_, s_, t_, l_, o_: big_text_count(d, x_, y_, 1.0 * s_, t_, l_, txt=o_.get("text", "?"),
                                                                  col=tuple(o_.get("color", ACC)), appear=dl, count=o_.get("count", False))
        else:
            fn = PROPS[typ] if known else PROPS["big_text"]
        # 動き：登場（ぽんっ＋スライド）と、その後の動き（float/shake/spin/pulse）
        move = p_.get("move", {"warning": "shake", "gear": "none", "no_sign": "pulse", "bolt": "pulse"}.get(typ, "float"))
        frm = p_.get("from")
        dx = dy = 0.0; rot = 0.0; z = 0.5 + 0.5 * _back(u)
        if frm:
            dist = (1 - e) * 700
            dx, dy = {"left": (-dist, 0), "right": (dist, 0), "top": (0, -dist), "bottom": (0, dist)}.get(frm, (0, 0))
            z = 1.0
        if move == "float":
            dy += math.sin(gt * 1.5 + k * 2.1) * 14 * e; rot = math.sin(gt * 1.1 + k) * 2.0 * e
        elif move == "shake":
            dx += math.sin(gt * 31) * 9 * e * (0.5 + 0.5 * math.sin(gt * 2.3) ** 2); rot = math.sin(gt * 23) * 2.5 * e
        elif move == "spin":
            rot = -gt * 40
        elif move == "pulse":
            z *= 1 + 0.06 * math.sin(gt * 4.0)
        size = int(1100 * sc) + 40
        pl = _prop_layer(fn, opts, sc, gt, lt, size)
        if abs(z - 1) > 0.003:
            nz = max(2, int(size * z)); pl = pl.resize((nz, nz), Image.BICUBIC)
        if abs(rot) > 0.15:
            pl = pl.rotate(rot, resample=Image.BICUBIC)
        target = ov if typ in FLAT else im
        _composite_c(target, pl, x + dx, y + dy)
        if p_.get("label"):
            label(o, x, y + 290 * sc + 20, p_["label"], 54 if len(props) > 1 else 68, alpha=ease((u - 0.3) / 0.7))
    for (a, b) in flows:                                     # 小物どうしをつなぐ流れ
        if a < len(props) and b < len(props) and vis[a] > 0 and vis[b] > 0:
            e = ease(min(vis[a], vis[b]) - 0.3)
            if e > 0:
                _flow(o, lay[a][:2], lay[b][:2], 260 * lay[a][2], 260 * lay[b][2], gt, e)
    # カメラ（2倍の絵から切り出すので、寄ってもぼやけない）
    cx, cy, z = camera(art, props, lay, lt, dur)
    cw, ch = IW / z, IH / z
    x0 = min(max(cx - cw / 2, 0), IW - cw); y0 = min(max(cy - ch / 2, 0), IH - ch)
    box = (x0, y0, x0 + cw, y0 + ch)
    out = shade3d(im.resize((1080, 680), Image.LANCZOS, box=box))
    out.alpha_composite(ov.resize((1080, 680), Image.LANCZOS, box=box))
    m = mascot(art, lt, gt)
    if m is not None: out.alpha_composite(m)
    return out

def _composite_c(dst, src, cx, cy):
    """中心座標で貼る（はみ出しは切る）"""
    x, y = int(round(cx - src.width / 2)), int(round(cy - src.height / 2))
    sx0, sy0 = max(0, -x), max(0, -y)
    sx1, sy1 = min(src.width, dst.width - x), min(src.height, dst.height - y)
    if sx1 <= sx0 or sy1 <= sy0: return
    dst.alpha_composite(src.crop((sx0, sy0, sx1, sy1)), (x + sx0, y + sy0))
