#!/usr/bin/env python3
"""ナレーション音声をElevenLabsで作る（クラウドの作業環境で実行）

使い方: python3 voice.py narration.txt OUTDIR
  - 環境変数 ELEVENLABS_API_KEY（必須）、ELEVENLABS_VOICE_ID（任意。既定は Akira）
  - yomi.txt（読み替え辞書：「書き方=読み方」）が同じフォルダにあれば、送る前に置き換える
  - OUTDIR に voice00.mp3, voice01.mp3 ... を書く。失敗したら終了コード1と理由を表示
  - 抑揚を自然にするため、既定では台本全体を「1回の通し読み」で作る（eleven_v3 モデル）。
    文字ごとの発音時刻（with-timestamps）を使って、場面と場面の間で切り分けて voice00.mp3〜 にする。
    （以前は1行ずつ別々に作っていたが、eleven_multilingual_v2 は日本語の抑揚が弱く、
      「工夫」が「くぅーふーう」のように伸びるなど不自然になりやすかった）
  - 通し読みは既定で3回作り、文の途中の変な間・音の伸びが一番少ないものを自動で選ぶ（ELEVENLABS_TAKES で回数変更）。
    選んだ通し読みは voice_full.mp3、文字ごとの時刻と点数は voice_full.json に残す
  - 通し読みに失敗したときは、1行ずつ作る方式に切り替える
  - かな書きの数字の間の空白など、不要な間を作る空白を取り除く
  - 各行の頭とお尻の無音を削って、行と行のあいだが空きすぎないようにする
  - 任意の環境変数：ELEVENLABS_MODEL（既定 eleven_v3）、ELEVENLABS_VOICE_ID（既定 Akira：明るくはっきりした若い男性）、
    ELEVENLABS_SPEED（1行ずつ方式のときだけ使う。既定 1.0）
"""
import base64, json, os, re, subprocess, sys, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_VOICE = "CtUbzbpXB2NakSL8sYID"   # Akira - Bright, Clear & Friendly：明るくはっきりした若い男性（依頼主が2026-12-27に選んだ声）
DEFAULT_MODEL = "eleven_v3"

def load_yomi():
    p = os.path.join(HERE, "yomi.txt")
    rules = []
    if os.path.exists(p):
        for ln in open(p, encoding="utf-8-sig"):
            ln = ln.strip()
            if not ln or ln.startswith("#") or "=" not in ln: continue
            a, b = ln.split("=", 1)
            if a.strip(): rules.append((a.strip(), b.strip()))
    rules.sort(key=lambda r: -len(r[0]))
    return rules

def apply_yomi(txt, rules):
    for a, b in rules:
        txt = re.sub(r"(?<![0-9])" + re.escape(a), lambda m: b, txt)
    return txt

def clean(txt):
    """読み上げの前に、不要な間のもとになる空白などを取る"""
    txt = re.sub(r"(?<=[^\x00-\x7f])[ \u3000]+(?=[^\x00-\x7f])", "", txt)   # 日本語どうしの間の空白
    txt = re.sub(r"[ \u3000]{2,}", " ", txt)
    txt = re.sub(r"、{2,}", "、", txt)
    return txt.strip()

def tts(text, key, voice, out, prev_text="", next_text="", prev_ids=None):
    model = os.environ.get("ELEVENLABS_MODEL", "").strip() or DEFAULT_MODEL
    try: speed = float(os.environ.get("ELEVENLABS_SPEED", "") or 1.0)
    except ValueError: speed = 1.0
    if model == "eleven_v3":
        payload = {"text": text, "model_id": model, "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}
    else:
        payload = {"text": text, "model_id": model,
                   "voice_settings": {"stability": 0.6, "similarity_boost": 0.75, "style": 0.0,
                                      "use_speaker_boost": True, "speed": max(0.7, min(1.2, speed))}}
        if prev_text: payload["previous_text"] = prev_text
        if next_text: payload["next_text"] = next_text
        if prev_ids: payload["previous_request_ids"] = prev_ids[-3:]
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128",
        data=body, method="POST",
        headers={"xi-api-key": key, "Content-Type": "application/json", "User-Agent": "ai-short/1.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=90) as r, open(out + ".part", "wb") as f:
                f.write(r.read())
                rid = r.headers.get("request-id")
            os.replace(out + ".part", out)
            return rid
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:400]
            if e.code in (429, 500, 502, 503) and attempt < 2:
                time.sleep(5 * (attempt + 1)); continue
            raise SystemExit(f"ElevenLabs error {e.code}: {msg}")
        except urllib.error.URLError as e:
            if attempt < 2: time.sleep(5); continue
            raise SystemExit(f"ElevenLabs unreachable: {e.reason}（ネットワークの許可ドメインに api.elevenlabs.io が必要）")

PUNCT = set("、。？！?!…「」\n ")

def _take(full, key, voice, model):
    """台本全体を1回読ませる。(音声bytes, 文字, 開始時刻, 終了時刻) か None"""
    vs = {"stability": 0.5, "similarity_boost": 0.75} if model == "eleven_v3" else \
         {"stability": 0.6, "similarity_boost": 0.75, "style": 0.0, "use_speaker_boost": True, "speed": 1.0}
    body = json.dumps({"text": full, "model_id": model, "voice_settings": vs}).encode("utf-8")
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
        data=body, method="POST", headers={"xi-api-key": key, "Content-Type": "application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                d = json.loads(r.read()); break
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:300]
            if e.code in (429, 500, 502, 503) and attempt < 2:
                time.sleep(5 * (attempt + 1)); continue
            print(f"通し読みに失敗（{e.code}: {msg}）", flush=True); return None
        except urllib.error.URLError as e:
            if attempt < 2: time.sleep(5); continue
            print(f"通し読みに失敗（{e.reason}）", flush=True); return None
    for k in ("alignment", "normalized_alignment"):
        al = d.get(k) or {}
        ch = al.get("characters", [])
        if ch and "".join(ch) == full:
            return base64.b64decode(d["audio_base64"]), ch, al["character_start_times_seconds"], al["character_end_times_seconds"]
    print("通し読みの時刻が台本と合わない", flush=True)
    return None

def _score(ch, st, en):
    """不自然さの点数（小さいほど良い）と、その内訳。
    ・文の途中（句読点でない所）で 0.3 秒を超える間 ・かな1文字が 0.35 秒を超えて伸びる（「くぅーふーう」の類）"""
    pen, notes = 0.0, []
    for k in range(len(ch) - 1):
        if ch[k] in PUNCT or ch[k + 1] in PUNCT: continue
        gap = st[k + 1] - en[k]
        if gap > 0.3:
            pen += gap - 0.3; notes.append(f"「{ch[max(0,k-3):k+1] and ''.join(ch[max(0,k-3):k+1])}|{''.join(ch[k+1:k+4])}」の間 {gap:.2f}秒")
    for k, c in enumerate(ch):
        if c in PUNCT: continue
        dur = en[k] - st[k]
        if re_kana.match(c) and dur > 0.35:
            pen += dur - 0.35; notes.append(f"「{c}」が {dur:.2f}秒に伸びる")
    return pen, notes

re_kana = re.compile(r"[\u3041-\u30ff]")

def one_take(texts, key, voice, outdir):
    """台本全体を通しで読ませ（既定3回）、文の途中の変な間や伸びが一番少ないものを選んで、
    文字ごとの時刻で場面ごとに切り分ける。成功したら True"""
    model = os.environ.get("ELEVENLABS_MODEL", "").strip() or DEFAULT_MODEL
    tries = max(1, int(os.environ.get("ELEVENLABS_TAKES", "") or 3))
    sep = "\n\n"
    full = sep.join(texts)
    best = None
    for t in range(tries):
        r = _take(full, key, voice, model)
        if not r: continue
        pen, notes = _score(*r[1:])
        print(f"通し読み {t + 1}/{tries}: 不自然さ {pen:.2f}" + ("（" + "、".join(notes[:4]) + "）" if notes else ""), flush=True)
        if best is None or pen < best[0]:
            best = (pen, r, notes)
        if pen < 0.05: break
    if best is None:
        print("→ 1行ずつ作る方式に切り替え", flush=True); return False
    pen, (audio, ch, st, en), notes = best
    whole = os.path.join(outdir, "voice_full.mp3")
    open(whole, "wb").write(audio)
    json.dump({"score": pen, "notes": notes, "characters": ch, "start": st, "end": en},
              open(os.path.join(outdir, "voice_full.json"), "w", encoding="utf-8"), ensure_ascii=False)
    # 場面 i の範囲：その行の最初の文字の発音開始〜最後の文字の発音終了（前後に少し余白）。
    bounds, pos = [], 0
    for tx in texts:
        a, b = pos, pos + len(tx) - 1
        bounds.append((st[a], en[b]))
        pos = b + 1 + len(sep)
    for i in range(len(texts)):
        s0 = max(0.0, bounds[i][0] - 0.12) if i == 0 else max(bounds[i][0] - 0.12, (bounds[i - 1][1] + bounds[i][0]) / 2)
        e0 = bounds[i][1] + 0.25 if i == len(texts) - 1 else min(bounds[i][1] + 0.25, (bounds[i][1] + bounds[i + 1][0]) / 2)
        out = os.path.join(outdir, f"voice{i:02d}.mp3")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", whole, "-ss", f"{s0:.3f}", "-to", f"{e0:.3f}",
                        "-c:a", "libmp3lame", "-b:a", "128k", out], check=True)
        trim(out)
        cap_pauses(out)
        print(f"voice {i + 1}/{len(texts)} ok（通し読みから切り出し）", flush=True)
    if notes:
        print("残った不自然さ：" + "、".join(notes), flush=True)
    return True

def cap_pauses(path, keep=0.45, longer=0.6):
    """行の中の長すぎる間（longer 秒超）を keep 秒に縮める。句点のあとの間が2秒近く空くことがあるため"""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", f"silencedetect=noise=-40dB:d={longer}", "-f", "null", "-"],
                       capture_output=True, text=True)
    ss = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", r.stderr)]
    ee = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r.stderr)]
    gaps = [(a, b) for a, b in zip(ss, ee) if b - a > longer]
    if not gaps: return
    keeps, t = [], 0.0
    for a, b in gaps:
        mid = (a + b) / 2
        keeps.append((t, mid - keep / 2)); t = mid + keep / 2
    keeps.append((t, None))
    parts = []
    for k, (x, y) in enumerate(keeps):
        parts.append(f"[0:a]atrim=start={x:.3f}" + (f":end={y:.3f}" if y else "") + f",asetpts=PTS-STARTPTS[p{k}]")
    fl = ";".join(parts) + ";" + "".join(f"[p{k}]" for k in range(len(keeps))) + f"concat=n={len(keeps)}:v=0:a=1[o]"
    tmp = path + ".cap.mp3"
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-filter_complex", fl, "-map", "[o]",
                        "-c:a", "libmp3lame", "-b:a", "128k", tmp])
    if r.returncode == 0 and os.path.getsize(tmp) > 2000:
        os.replace(tmp, path)
    elif os.path.exists(tmp):
        os.remove(tmp)

def trim(path):
    """頭とお尻の無音を削る（少しだけ余白を残す）。失敗したらそのまま"""
    tmp = path + ".trim.mp3"
    af = ("silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.05,"
          "areverse,silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.08,areverse")
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-af", af, "-c:a", "libmp3lame", "-b:a", "128k", tmp])
    if r.returncode == 0 and os.path.getsize(tmp) > 2000:
        os.replace(tmp, path)
    elif os.path.exists(tmp):
        os.remove(tmp)

if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key: sys.exit("ELEVENLABS_API_KEY が設定されていません（環境の環境変数に設定してください）")
    voice = os.environ.get("ELEVENLABS_VOICE_ID", "").strip() or DEFAULT_VOICE
    lines = [l.strip() for l in open(sys.argv[1], encoding="utf-8-sig") if l.strip()]
    os.makedirs(sys.argv[2], exist_ok=True)
    rules = load_yomi()
    texts = [clean(apply_yomi(ln, rules)) for ln in lines]
    for i, tx in enumerate(texts):
        latin = re.findall(r"[A-Za-z]+", tx)
        if latin:
            print(f"注意：{i + 1}行目に英字 {latin} があります。英字の手前の音が伸びやすいので、カタカナにしてください", flush=True)
    if os.environ.get("ELEVENLABS_ONE_TAKE", "1") != "0" and one_take(texts, key, voice, sys.argv[2]):
        sys.exit(0)
    ids = []
    for i, tx in enumerate(texts):
        out = os.path.join(sys.argv[2], f"voice{i:02d}.mp3")
        rid = tts(tx, key, voice, out,
                  prev_text="".join(texts[max(0, i - 2):i]), next_text=texts[i + 1] if i + 1 < len(texts) else "",
                  prev_ids=ids)
        if rid: ids.append(rid)
        trim(out)
        print(f"voice {i + 1}/{len(lines)} ok", flush=True)
