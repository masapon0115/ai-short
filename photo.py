"""Wikimedia Commons から「使ってよいライセンス」の写真を探して保存する。

使い方:
  python3 photo.py "検索語（英語が当たりやすい）" 保存先.jpg [--pick N] [--list]

- 許可ライセンスだけ（パブリックドメイン / CC0 / CC BY / CC BY-SA）。NC・ND・不明は使わない。
- 横幅 1000px 以上の写真（jpg/png）だけ。
- 保存先.jpg と同じ名前の .json に、出典ページURL・作者・ライセンスを書く。
  動画の写真クレジットと YouTube 説明文の「写真」欄にそのまま使う。
- --list で候補を一覧表示（保存しない）。--pick N で N 番目の候補を保存。
"""
import html, json, os, re, sys, time, urllib.parse, urllib.request

UA = "ShortVideoPhotoFetcher/1.0 (personal non-commercial tool)"   # Wikimedia は用途がわかる UA を求める
API = "https://commons.wikimedia.org/w/api.php"
OK_LICENSE = re.compile(r"^(public domain|pd|cc0|cc[- ]by(-sa)?( \d\.\d)?)", re.I)
BAD = re.compile(r"\b(nc|nd)\b|non-?commercial|no ?deriv", re.I)


def _get(url, tries=5):
    """Wikimedia は短時間に続けて呼ぶと 429 を返す。Retry-After（無ければ 15/30/45/60 秒）待って再試行する"""
    for k in range(tries):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                time.sleep(2)                                   # 連続アクセスを避ける
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429 and k < tries - 1:
                ra = e.headers.get("Retry-After", "")
                time.sleep(min(90, int(ra)) if ra.isdigit() else 15 * (k + 1)); continue
            raise


def _plain(s):
    s = re.sub(r"<[^>]+>", "", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def search(query, limit=20):
    q = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
         "gsrsearch": f"{query} filetype:bitmap", "gsrlimit": limit,
         "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 1600}
    d = json.loads(_get(API + "?" + urllib.parse.urlencode(q)))
    pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    out = []
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        m = ii.get("extmetadata", {})
        lic = _plain(m.get("LicenseShortName", {}).get("value", ""))
        if ii.get("mime") not in ("image/jpeg", "image/png"): continue
        if ii.get("width", 0) < 1000: continue
        if not OK_LICENSE.match(lic) or BAD.search(lic): continue
        restr = {x.strip() for x in _plain(m.get("Restrictions", {}).get("value", "")).split("|") if x.strip()}
        if restr - {"personality"}:                          # 商標などの注意書きがある物は避ける
            continue                                         # （肖像権の注意だけの人物写真は、報道・解説の用途で使ってよい）
        artist = _plain(m.get("Artist", {}).get("value", "")) or "不明"
        out.append({"title": p["title"], "page": ii.get("descriptionurl"), "url": ii.get("thumburl") or ii.get("url"),
                    "width": ii["width"], "height": ii["height"], "artist": artist[:80], "license": lic,
                    "desc": _plain(m.get("ImageDescription", {}).get("value", ""))[:120]})
    return out


def credit_line(c):
    """動画の写真の右下に入れる短いクレジット"""
    return f"写真: {c['artist'][:40]} / {c['license']} / Wikimedia Commons"


def save(c, dst):
    os.makedirs(os.path.dirname(os.path.abspath(dst)) or ".", exist_ok=True)
    with open(dst, "wb") as f:
        f.write(_get(c["url"]))
    c = dict(c, credit=credit_line(c))
    with open(os.path.splitext(dst)[0] + ".json", "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False, indent=1)
    return c


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    pick = int(sys.argv[sys.argv.index("--pick") + 1]) if "--pick" in sys.argv else 0
    if "--pick" in sys.argv: args.remove(str(pick))
    import signal; signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    cands = search(args[0])
    if "--list" in sys.argv or len(args) < 2:
        for i, c in enumerate(cands):
            print(i, f"{c['width']}x{c['height']}", c["license"], "|", c["artist"][:30], "|", c["title"], "|", c["desc"][:60])
        sys.exit(0 if cands else 1)
    if not cands:
        print("候補なし：検索語を変えてください", file=sys.stderr); sys.exit(1)
    c = save(cands[min(pick, len(cands) - 1)], args[1])
    print(json.dumps(c, ensure_ascii=False))
