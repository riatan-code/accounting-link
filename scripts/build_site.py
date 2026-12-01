"""data/companies.json から公開用のWebページ(docs/ フォルダ)を生成する。

使い方:  python scripts/build_site.py
"""

from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

FIRMS = [
    ("tohmatsu", "有限責任監査法人トーマツ", "トーマツ"),
    ("azsa", "有限責任 あずさ監査法人", "あずさ"),
    ("ey", "EY新日本有限責任監査法人", "EY新日本"),
    ("pwc", "PwC Japan有限責任監査法人", "PwC Japan"),
]

SITE_NAME = "監査先ランダム企業研究"

REDIRECT_PAGE = """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{short}の監査先をランダム表示 | {site}</title>
<meta name="description" content="{full}が監査する上場企業から1社をランダムに選び、Wikipediaの記事を開きます。">
<meta property="og:title" content="{short}の監査先をランダム表示">
<meta property="og:description" content="{full}が監査する上場企業{count}社から1社をランダムに選び、Wikipediaの記事を開きます。">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary">
<script>
(function () {{
  var T = {titles};
  // 各社が均等な確率になるよう、偏りのない乱数で1社を選ぶ
  var n = T.length, limit = Math.floor(4294967296 / n) * n, b = new Uint32Array(1);
  do {{ crypto.getRandomValues(b); }} while (b[0] >= limit);
  var title = T[b[0] % n].replace(/ /g, "_");
  location.replace("https://ja.wikipedia.org/wiki/" + encodeURIComponent(title).replace(/%2F/g, "/"));
}})();
</script>
<style>body{{font-family:system-ui,sans-serif;margin:2rem 1rem;color:#222;background:#fff}}</style>
</head>
<body>
<p>Wikipediaを開いています…</p>
<noscript><p>このページはJavaScriptを使用します。ブラウザの設定でJavaScriptを有効にしてください。</p></noscript>
<p><a href="../">{site} トップへ</a></p>
</body>
</html>
"""


def esc(s) -> str:
    return html.escape(str(s))


def main() -> None:
    data = json.loads((ROOT / "data" / "companies.json").read_text(encoding="utf-8"))
    companies = data["companies"]
    src = data["sources"]

    rows = []
    for slug, full, short in FIRMS:
        targets = sorted({c["wiki_title"] for c in companies if c["auditor"] == slug and c["wiki_title"]})
        total = sum(1 for c in companies if c["auditor"] == slug)
        if not targets:
            raise SystemExit(f"{slug} の抽選対象が0社です。データを確認してください。")
        page = REDIRECT_PAGE.format(
            short=esc(short), full=esc(full), site=esc(SITE_NAME), count=len(targets),
            titles=json.dumps(targets, ensure_ascii=False).replace("</", "<\\/"))
        (DOCS / slug).mkdir(parents=True, exist_ok=True)
        (DOCS / slug / "index.html").write_text(page, encoding="utf-8")
        rows.append((slug, full, total, len(targets)))

    # 抽選対象の一覧(透明性のため公開)
    public = [{
        "証券コード": c["sec_code"], "会社名": c["name"], "監査法人": c["auditor"],
        "Wikipedia": c["wiki_title"], "記事の特定方法": c["wiki_match"],
        "根拠書類ID": c["report"]["doc_id"] if c.get("report") else None,
        "根拠書類提出日": c["report"]["submitted"][:10] if c.get("report") else None,
    } for c in companies if c["auditor"] in dict((f[0], 1) for f in FIRMS)]
    (DOCS / "data").mkdir(exist_ok=True)
    (DOCS / "data" / "companies.json").write_text(
        json.dumps({"generated_at": data["generated_at"], "sources": src, "companies": public},
                   ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    period = src.get("auditor_reports_submitted_between") or ["-", "-"]
    cards = "\n".join(f"""  <a class="card" href="{slug}/">
    <span class="firm">{esc(full)}</span>
    <span class="count">抽選対象 {n:,}社 <small>(監査先 {total:,}社中)</small></span>
  </a>""" for slug, full, total, n in rows)

    done = sum(1 for c in companies if c.get("auditor"))
    need = sum(1 for c in companies if c.get("report"))
    notice = "" if data.get("complete", True) else (
        f'<p class="notice">ただいまデータ取得中です({done:,}/{need:,}社判定済み)。判定が済んだ企業から順に抽選対象に追加しています。</p>\n')
    index = f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{SITE_NAME}</title>
<meta name="description" content="4大監査法人の監査先上場企業から1社をランダムに選び、Wikipediaの記事を開きます。">
<meta property="og:title" content="{SITE_NAME}">
<meta property="og:description" content="4大監査法人の監査先上場企業から1社をランダムに選び、Wikipediaの記事を開きます。">
<meta property="og:type" content="website">
<style>
:root{{--bg:#fafafa;--fg:#1d1d1f;--sub:#666;--card:#fff;--line:#ddd;--accent:#0b57d0}}
@media (prefers-color-scheme:dark){{:root{{--bg:#151515;--fg:#eee;--sub:#aaa;--card:#222;--line:#333;--accent:#8ab4f8}}}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:system-ui,-apple-system,"Hiragino Sans","Yu Gothic UI",sans-serif;background:var(--bg);color:var(--fg);line-height:1.7}}
main{{max-width:640px;margin:0 auto;padding:32px 16px 48px}}
h1{{font-size:1.5rem;margin:0 0 8px}}
p.lead{{color:var(--sub);margin:0 0 24px}}
.notice{{background:var(--card);border-left:4px solid var(--accent);padding:8px 12px;font-size:.9rem}}
.card{{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin-bottom:12px;text-decoration:none;color:inherit}}
.card:hover{{border-color:var(--accent)}}
.firm{{display:block;font-weight:700;color:var(--accent)}}
.count{{font-size:.9rem;color:var(--sub)}}
h2{{font-size:1.05rem;margin:32px 0 8px}}
section{{font-size:.88rem;color:var(--sub)}}
section ul{{padding-left:1.2em}}
code{{word-break:break-all}}
a{{color:var(--accent)}}
</style>
</head>
<body>
<main>
<h1>{SITE_NAME}</h1>
{notice}<p class="lead">監査法人を選ぶと、その監査法人が監査する上場企業から1社がランダムに選ばれ、日本語Wikipediaの記事が開きます。各URLはブックマークやSNSでの共有にそのまま使えます。開くたびに抽選し直します。</p>
{cards}
<h2>データについて</h2>
<section>
<ul>
<li>対象企業: {esc(src['listed_companies'])} の上場企業</li>
<li>監査法人: {esc(src['auditor'])}(提出日 {esc(period[0])}〜{esc(period[1])})</li>
<li>Wikipedia記事: {esc(src['wikipedia'])}。記事を確実に特定できない企業、共同監査の企業は抽選対象外です。</li>
<li>データ更新日時: {esc(data['generated_at'][:16].replace('T', ' '))}(日本時間)</li>
<li>抽選対象の全一覧: <a href="data/companies.json">companies.json</a></li>
</ul>
<p>監査法人の交代は、交代後の有価証券報告書が提出されてから反映されます。本サイトは個人が公開情報をもとに作成したもので、各監査法人とは関係ありません。</p>
</section>
</main>
</body>
</html>
"""
    (DOCS / "index.html").write_text(index, encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    for slug, full, total, n in rows:
        print(f"{slug}: {n}/{total}")


if __name__ == "__main__":
    main()
