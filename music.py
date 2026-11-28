"""BGM：シネマティック・アンビエント（ゆっくり動く和音のパッド＋低音のドローン＋きらめき＋長い残響）

ピコピコした8bit風の音（矩形波・速いアルペジオ・ハイハット）は使わない。
日付(seed)でキーと和音の進行が変わる。出力はステレオ 44.1kHz の WAV。
"""
import math, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100

def _hz(m): return 440.0 * 2 ** ((m - 69) / 12)

def _lowpass(x, fc, order=2):
    return sosfilt(butter(order, fc, btype="low", fs=SR, output="sos"), x)

def _highpass(x, fc, order=2):
    return sosfilt(butter(order, fc, btype="high", fs=SR, output="sos"), x)

def _reverb_ir(seconds, rng, damp=3500):
    n = int(SR * seconds)
    t = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-t * (6.9 / seconds))     # 約60dB減衰
    ir = _lowpass(ir, damp)
    ir[: int(SR * 0.012)] = 0                                        # プリディレイ
    return ir / np.sqrt((ir ** 2).sum())

def _pad_voice(f, t, rng):
    """少しずつ音程をずらした3本の柔らかい波（倍音を控えめにしたノコギリ波）"""
    y = np.zeros_like(t)
    for det in (-0.08, 0.0, 0.07):                                   # セント単位のずれ（×100）
        ff = f * 2 ** (det / 12)
        ph = rng.uniform(0, 2 * math.pi)
        for h in range(1, 7):
            y += np.sin(2 * math.pi * ff * h * t + ph * h) / (h ** 1.6)
    return y / 3

def make_music(path, dur, seed=0):
    rng = np.random.default_rng(seed)
    n = int(SR * (dur + 0.5))
    t = np.arange(n) / SR
    # 進行（短調の響き・ゆっくり）。各和音 ≒ 6.5秒
    MIN, MAJ, SUS = (0, 3, 7, 10), (0, 4, 7, 11), (0, 5, 7, 14)
    progs = [[(0, MIN), (8, MAJ), (3, MAJ), (10, SUS)],    # i - VI - III - VII
             [(0, MIN), (5, MIN), (8, MAJ), (7, SUS)],     # i - iv - VI - v
             [(8, MAJ), (3, MAJ), (10, SUS), (0, MIN)],    # VI - III - VII - i
             [(0, MIN), (10, SUS), (8, MAJ), (5, MIN)]]    # i - VII - VI - iv
    prog = progs[seed % len(progs)]
    key = 45 + [0, 2, 3, 5, -2][(seed // 4) % 5]           # A, B, C, D, G 付近（低め）
    seg = 6.5
    xf = 2.2                                               # 和音のつなぎ（ゆっくり重ねる）
    pad = np.zeros(n); sub = np.zeros(n); shim = np.zeros(n)
    nseg = int(math.ceil(dur / seg)) + 1
    for k in range(nseg):
        root, q = prog[k % 4]
        st, en = k * seg - xf / 2, (k + 1) * seg + xf / 2
        i0, i1 = max(0, int(st * SR)), min(n, int(en * SR))
        if i1 <= i0: continue
        tt = t[i0:i1]
        env = np.clip((tt - st) / xf, 0, 1) * np.clip((en - tt) / xf, 0, 1)
        env = np.sin(env * math.pi / 2) ** 2
        voice = np.zeros_like(tt)
        for iv in q:
            voice += _pad_voice(_hz(key + 12 + root + iv), tt, rng)
        pad[i0:i1] += voice * env
        sub[i0:i1] += np.sin(2 * math.pi * _hz(key + root - 12) * tt) * env
        # きらめき：和音の音を高い音域で、ぽつぽつと（長い余韻）
        for j in range(3):
            ns = k * seg + 0.6 + j * 2.1 + rng.uniform(-0.3, 0.3)
            a0 = int(ns * SR)
            if a0 >= n or a0 < 0: continue
            L = min(n - a0, int(SR * 3.5))
            tl = np.arange(L) / SR
            iv = q[rng.integers(0, len(q))]
            f = _hz(key + 36 + root + iv)
            shim[a0:a0 + L] += (np.sin(2 * math.pi * f * tl) + 0.3 * np.sin(4 * math.pi * f * tl)) \
                * np.exp(-tl * 1.4) * np.clip(tl / 0.02, 0, 1)
    # パッドは明るさがゆっくり揺れる（フィルターを2帯域でクロスフェード）
    sweep = 0.5 + 0.5 * np.sin(2 * math.pi * t / 17.0 - math.pi / 2)
    pad = _lowpass(pad, 700) * (1 - sweep) + _lowpass(pad, 1800) * sweep
    pad = _highpass(pad, 110)
    # 低いうねり（ゆっくりした呼吸のような音量変化）
    swell = 0.75 + 0.25 * np.sin(2 * math.pi * t / 9.0)
    sub = _lowpass(sub, 160) * swell
    # 静かな鼓動（低いタム風。2小節に1回、ごく控えめ）
    boom = np.zeros(n)
    for b in np.arange(seg, dur, seg):
        a0 = int(b * SR); L = min(n - a0, int(SR * 1.2))
        if L <= 0: continue
        tl = np.arange(L) / SR
        boom[a0:a0 + L] += np.sin(2 * math.pi * (52 + 30 * np.exp(-tl * 18)) * tl) * np.exp(-tl * 4.5)
    # ノイズの風（とても小さく）
    air = _highpass(_lowpass(rng.standard_normal(n), 5000), 1500) * (0.5 + 0.5 * np.sin(2 * math.pi * t / 11.0))
    dry = pad * 0.16 + sub * 0.20 + boom * 0.22
    wet_src = pad * 0.10 + shim * 0.05 + air * 0.004
    irL, irR = _reverb_ir(3.2, rng), _reverb_ir(3.2, rng)
    L = dry + fftconvolve(wet_src + shim * 0.02, irL)[:n] * 1.2
    R = dry + fftconvolve(wet_src + shim * 0.02, irR)[:n] * 1.2
    # 左右に少し広げる
    st = np.stack([L, R], axis=1)
    fade = np.clip(t / 1.8, 0, 1) * np.clip((dur - t) / 2.5, 0, 1)
    st *= fade[:, None]
    st = st[: int(SR * dur)]
    peak = max(1e-6, np.abs(st).max())
    st = st / peak * 0.6
    y = (st * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())

if __name__ == "__main__":
    import sys
    make_music(sys.argv[1] if len(sys.argv) > 1 else "bgm_test.wav", float(sys.argv[2]) if len(sys.argv) > 2 else 50, int(sys.argv[3]) if len(sys.argv) > 3 else 0)
