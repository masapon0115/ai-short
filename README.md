# AI最前線 ショート 自動作成エンジン

毎朝の定期タスク（Claude）がこのリポジトリを取得して、YouTubeショートを1本作る。PCは使わない。

- `make_short.py` … 話題JSON（topic.json）から縦型動画を作る（`--frames` で確認用静止画）
- `photo.py` … Wikimedia Commons から話題に合う写真（再利用可のライセンスのみ）を探して保存。場面に `"photo"` を書くと実写カードになる
- `script_sheet.py` … 台本の確認シート（漢字入りの台本とひらがなの読み）を作る。依頼主の OK をもらってから声と動画を作る
- `voice.py` … narration.txt から ElevenLabs でナレーションを作る（環境変数 `ELEVENLABS_API_KEY`）
- `parts.py` / `illus.py` / `background.py` … 小物・キャラ・背景
- `TOPIC_GUIDE.md` … topic.json の書き方（背景・キャラ設計・読み上げのルール・メールの固定コメント用テキスト）
- `yomi.txt` … 読み替え辞書（ナレーションの読み間違いを直す。GitHub上で直接編集してよい）
- `history.json` … 過去に作った話題・背景・キャラ（重複を避けるため、毎回追記）
- `examples/` … 見本の topic.json

動画は必要なら `python3 make_short.py topic.json --voice-dir voices --out out.mp4 --mail-out mail.mp4`（`--mail-out` はメール添付用の 720p・2.9MB 以下版）
