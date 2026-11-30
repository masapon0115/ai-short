#!/usr/bin/env python3
"""台本の確認シート：依頼主に OK をもらうための文面を作る

使い方: python3 script_sheet.py topic.json
  topic.json の script（漢字入り）と yomi（全部ひらがな）を場面ごとに並べ、
  文字数・だいたいの秒数と、yomi にひらがな以外が混ざっていないかの点検を出す。
  出力はそのままメール本文に貼れるプレーンテキスト。問題があれば終了コード1。
"""
import json, re, sys

SEC_PER_KANA = 1 / 8.0          # 声（速さ1.08）でおよそ 1秒に8音。目安
NOT_HIRA = re.compile(r"[^ぁ-ゟー\s、。？！「」・ー]")


def main(path):
    t = json.load(open(path, encoding="utf-8"))
    script, yomi = t.get("script") or [], t.get("yomi") or []
    n = len(t.get("scenes", []))
    probs = []
    if len(script) != n or len(yomi) != n:
        probs.append(f"場面の数({n})と script({len(script)})・yomi({len(yomi)})の数が合っていません")
    out = []
    total_s = total_y = 0
    for i in range(max(len(script), len(yomi))):
        s = script[i] if i < len(script) else ""
        y = yomi[i] if i < len(yomi) else ""
        ys = re.sub(r"\s", "", y)
        total_s += len(s); total_y += len(ys)
        bad = sorted(set(NOT_HIRA.findall(y)))
        if bad:
            probs.append(f"場面{i + 1}の yomi にひらがな以外が入っています：{''.join(bad)}")
        out.append(f"【{i + 1}】{s}\n　よみ：{y}")
    sec = total_y * SEC_PER_KANA + 0.5 * len(yomi)
    head = [f"台本（{len(script)}場面・漢字 {total_s}文字・よみ {total_y}音・約{sec:.0f}秒）", ""]
    if not (210 <= total_s <= 270):
        probs.append(f"台本の合計が {total_s} 文字です（目安 210〜270文字）")
    if sec > 45:
        probs.append(f"約{sec:.0f}秒になりそうです（45秒以内にする）")
    print("\n".join(head + out))
    if probs:
        print("\n点検：" + "\n点検：".join(probs), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
