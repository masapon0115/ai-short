#!/usr/bin/env python3
"""ナレーション音声をElevenLabsで作る（クラウドの作業環境で実行）

使い方: python3 voice.py narration.txt OUTDIR
  - 環境変数 ELEVENLABS_API_KEY（必須）、ELEVENLABS_VOICE_ID（任意。既定は Shin M）
  - yomi.txt（読み替え辞書：「書き方=読み方」）が同じフォルダにあれば、送る前に置き換える
  - OUTDIR に voice00.mp3, voice01.mp3 ... を書く。失敗したら終了コード1と理由を表示
  - たどたどしくならないように：
      ・前後の行の文（previous_text / next_text）と直前の音声のID（previous_request_ids）を一緒に送り、
        1本の語りとして抑揚がつながるようにする（ElevenLabs の「つなぎ合わせ」機能）
      ・かな書きの数字の間の空白など、不要な間を作る空白を取り除く
      ・各行の頭とお尻の無音を削って、行と行のあいだが空きすぎないようにする
  - 任意の環境変数：ELEVENLABS_MODEL（既定 eleven_multilingual_v2）、ELEVENLABS_SPEED（既定 1.08。0.7〜1.2）
"""
import json, os, re, subprocess, sys, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_VOICE = "lDdVGZb7WThyrgVORbh0"   # Shin M - Japanese male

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
    model = os.environ.get("ELEVENLABS_MODEL", "").strip() or "eleven_multilingual_v2"
    try: speed = float(os.environ.get("ELEVENLABS_SPEED", "") or 1.08)
    except ValueError: speed = 1.08
    payload = {"text": text, "model_id": model,
               "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.0,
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

def trim(path):
    """頭とお尻の無音を削る（少しだけ余白を残す）。失敗したらそのまま"""
    tmp = path + ".trim.mp3"
    af = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
          "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse")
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
    ids = []
    for i, tx in enumerate(texts):
        out = os.path.join(sys.argv[2], f"voice{i:02d}.mp3")
        rid = tts(tx, key, voice, out,
                  prev_text="".join(texts[max(0, i - 2):i]), next_text=texts[i + 1] if i + 1 < len(texts) else "",
                  prev_ids=ids)
        if rid: ids.append(rid)
        trim(out)
        print(f"voice {i + 1}/{len(lines)} ok", flush=True)
