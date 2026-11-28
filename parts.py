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

def _layout(n):
    """小物の配置（2倍解像度の画面上の中心座標と大きさ）。ロボットは左側"""
    cx, cy = IW / 2, IH * 0.5
    if n == 1: return [(cx + 380, cy, 1.4)]
    if n == 2: return [(cx + 40, cy + 20, 1.0), (cx + 700, cy + 20, 1.0)]
    return [(cx + 370, cy - 300, 0.8), (cx + 40, cy + 300, 0.8), (cx + 700, cy + 300, 0.8)]

def draw_recipe(art, lt, gt):
    """場面の "art" 指定からイラストを描く（物は立体化、文字は平らなまま重ねる）"""
    from illus import shade3d
    im = Image.new("RGBA", (IW, IH), (0, 0, 0, 0))
    ov = Image.new("RGBA", (IW, IH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    o = ImageDraw.Draw(ov, "RGBA")
    cx, cy = IW / 2, IH * 0.52
    props = art.get("props", [])[:3]
    mode = art.get("robot", "open")
    if mode:
        rx = cx - 560 if props else cx
        robot(d, rx, cy + 60, 1.45 if props else 1.7, gt, mode)
        if mode == "sleep": zzz(o, rx + 200, cy - 250, gt, 1.2)
    lay = _layout(len(props))
    for k, (p_, (x, y, sc)) in enumerate(zip(props, lay)):
        u = (lt - float(p_.get("delay", 0.2 + 0.5 * k))) / 0.6
        if u <= 0: continue
        e = ease(u)
        known = p_.get("type") in PROPS
        fn = PROPS[p_["type"]] if known else PROPS["big_text"]
        opts = {kk: vv for kk, vv in p_.items() if kk not in ("type", "label", "delay")} if known else {"text": "?"}
        flat = p_.get("type") in ("big_text", "chat")
        bob = math.sin(gt * 1.5 + k * 2.1) * 12 * e          # ふわふわ浮かぶ
        fn(o if flat else d, x, y + bob - (1 - e) * 60, sc * (0.5 + 0.5 * _back(u)), gt, lt, opts)
        if p_.get("label"):
            label(o, x, y + 290 * sc + 20, p_["label"], 52 if len(props) > 1 else 64, alpha=ease((u - 0.3) / 0.7))
    if art.get("arrow") and props and mode:
        e = ease((lt - 0.4) / 0.6)
        x0 = cx - 330
        x1 = lay[0][0] - 280 * lay[0][2]
        if e > 0 and x1 > x0: dash_arrow(o, x0, cy - 40, x0 + (x1 - x0) * e, cy - 40, gt)
    if art.get("bubble") and mode:
        e = ease((lt - 0.6) / 0.4)
        if e > 0:
            txt = art["bubble"]; f = F(84); w = f.getlength(txt)
            bx0 = (cx - 560 if props else cx) - 60
            bubble(o, bx0, 40, bx0 + w + 120, 250, int(255 * e))
            o.text((bx0 + 60, 95), txt, font=f, fill=(50, 50, 80, int(255 * e)))
    out = shade3d(im.resize((1080, 680), Image.LANCZOS))
    out.alpha_composite(ov.resize((1080, 680), Image.LANCZOS))
    return out
