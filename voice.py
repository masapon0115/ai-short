#!/usr/bin/env python3
"""ナレーション音声をElevenLabsで作る（クラウドの作業環境で実行）

使い方: python3 voice.py narration.txt OUTDIR
  - 環境変数 ELEVENLABS_API_KEY（必須）、ELEVENLABS_VOICE_ID（任意。既定は Shin M）
  - yomi.txt（読み替え辞書：「書き方=読み方」）が同じフォルダにあれば、送る前に置き換える
  - OUTDIR に voice00.mp3, voice01.mp3 ... を書く。失敗したら終了コード1と理由を表示
"""
import json, os, re, sys, time, urllib.request, urllib.error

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

def tts(text, key, voice, out):
    body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2",
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}).encode("utf-8")
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128",
        data=body, method="POST",
        headers={"xi-api-key": key, "Content-Type": "application/json", "User-Agent": "ai-short/1.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=90) as r, open(out + ".part", "wb") as f:
                f.write(r.read())
            os.replace(out + ".part", out)
            return
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:400]
            if e.code in (429, 500, 502, 503) and attempt < 2:
                time.sleep(5 * (attempt + 1)); continue
            raise SystemExit(f"ElevenLabs error {e.code}: {msg}")
        except urllib.error.URLError as e:
            if attempt < 2: time.sleep(5); continue
            raise SystemExit(f"ElevenLabs unreachable: {e.reason}（ネットワークの許可ドメインに api.elevenlabs.io が必要）")

if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key: sys.exit("ELEVENLABS_API_KEY が設定されていません（環境の環境変数に設定してください）")
    voice = os.environ.get("ELEVENLABS_VOICE_ID", "").strip() or DEFAULT_VOICE
    lines = [l.strip() for l in open(sys.argv[1], encoding="utf-8-sig") if l.strip()]
    os.makedirs(sys.argv[2], exist_ok=True)
    rules = load_yomi()
    for i, ln in enumerate(lines):
        tts(apply_yomi(ln, rules), key, voice, os.path.join(sys.argv[2], f"voice{i:02d}.mp3"))
        print(f"voice {i + 1}/{len(lines)} ok", flush=True)
