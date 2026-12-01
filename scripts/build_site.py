"""data/companies.json から公開用のWebページ(docs/ フォルダ)を生成する。

使い方:  python scripts/build_site.py
"""

from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

# (URL名, 正式名称, 略称, カードの色, 色の上に置くアイコンの色)  色は各法人のグループのコーポレートカラー
FIRMS = [
    ("tohmatsu", "有限責任監査法人トーマツ", "トーマツ", "#86BC25", "#0a0a0a"),
    ("azsa", "有限責任 あずさ監査法人", "あずさ", "#1E49E2", "#ffffff"),
    ("ey", "EY新日本有限責任監査法人", "EY新日本", "#FFE600", "#0a0a0a"),
    ("pwc", "PwC Japan有限責任監査法人", "PwC Japan", "#FD5108", "#ffffff"),
]

SITE_NAME = "Audit Roulette"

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


INDEX_TEMPLATE = """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__SITE__ | 4大監査法人の監査先をランダムに企業研究</title>
<meta name="description" content="4大監査法人の監査先上場企業から1社をランダムに選び、Wikipediaの記事を開きます。">
<meta property="og:title" content="__SITE__">
<meta property="og:description" content="4大監査法人の監査先上場企業から1社をランダムに選び、Wikipediaの記事を開きます。">
<meta property="og:type" content="website">
<meta name="theme-color" content="#ffffff">
<meta name="color-scheme" content="light">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%23111'/%3E%3Crect x='7' y='7' width='8' height='8' rx='2' fill='%2386BC25'/%3E%3Crect x='17' y='7' width='8' height='8' rx='2' fill='%231E49E2'/%3E%3Crect x='7' y='17' width='8' height='8' rx='2' fill='%23FFE600'/%3E%3Crect x='17' y='17' width='8' height='8' rx='2' fill='%23FD5108'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400..700&family=Noto+Sans+JP:wght@400;500;700&display=swap">
<style>
:root{--fg:#1d1d1f;--sub:#6e6e73;--faint:#86868b;--tile:#f5f5f7;--line:#d2d2d7;--ring:#0071e3}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:#fff;color:var(--fg);
  font-family:"Inter",-apple-system,BlinkMacSystemFont,"SF Pro Text","Hiragino Sans","Noto Sans JP","Yu Gothic UI",sans-serif;
  line-height:1.5;-webkit-font-smoothing:antialiased;font-feature-settings:"palt"}
a{color:inherit}
:focus-visible{outline:2px solid var(--ring);outline-offset:4px;border-radius:8px}
.wrap{max-width:1000px;margin:0 auto;padding:0 22px}

header{position:sticky;top:0;z-index:10;background:rgba(255,255,255,.8);
  -webkit-backdrop-filter:saturate(180%) blur(20px);backdrop-filter:saturate(180%) blur(20px);
  border-bottom:1px solid rgba(0,0,0,.08)}
header .wrap{height:52px;display:flex;align-items:center;justify-content:space-between}
.brand{display:flex;align-items:center;gap:10px;font-weight:600;font-size:15px;letter-spacing:-.01em;text-decoration:none}
.mark{display:grid;grid-template-columns:repeat(2,8px);gap:2px}
.mark i{width:8px;height:8px;border-radius:2px}
nav a{font-size:13px;color:var(--sub);text-decoration:none}
nav a:hover{color:var(--fg)}

.hero{padding:96px 0 56px;text-align:center}
h1{font-size:clamp(44px,8vw,80px);line-height:1.05;letter-spacing:-.035em;margin:0 0 16px;font-weight:700}
.lead{font-size:clamp(17px,2.4vw,21px);color:var(--sub);margin:0;letter-spacing:-.01em}
.status{display:inline-flex;align-items:center;gap:10px;margin-top:28px;font-size:12px;color:var(--faint);font-variant-numeric:tabular-nums}
.status .bar{width:96px;height:3px;border-radius:3px;background:#e8e8ed;overflow:hidden}
.status .bar i{display:block;height:100%;background:var(--fg)}

.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:20px;padding-bottom:96px}
@media (max-width:680px){.grid{grid-template-columns:1fr;gap:14px}.hero{padding:64px 0 40px}}
.card{position:relative;isolation:isolate;overflow:hidden;display:flex;flex-direction:column;justify-content:space-between;
  min-height:240px;padding:32px;border-radius:28px;background:var(--tile);text-decoration:none;
  transition:transform .4s cubic-bezier(.2,.8,.2,1),box-shadow .4s}
.card::after{content:"";position:absolute;z-index:-1;width:320px;height:320px;right:-120px;bottom:-140px;border-radius:50%;
  background:radial-gradient(closest-side,var(--c),transparent);opacity:.22;transition:opacity .4s,transform .6s cubic-bezier(.2,.8,.2,1)}
.card:hover{transform:scale(1.015);box-shadow:0 20px 40px -24px rgba(0,0,0,.25)}
.card:hover::after{opacity:.42;transform:scale(1.25)}
.card:focus-visible{border-radius:28px}
.head{display:flex;align-items:center;gap:10px}
.swatch{width:14px;height:14px;border-radius:50%;background:var(--c);box-shadow:0 0 0 3px #fff,0 0 0 4px rgba(0,0,0,.1);flex:none}
.name{font-size:28px;font-weight:700;letter-spacing:-.02em;line-height:1.2}
.legal{display:block;font-size:13px;color:var(--sub);margin-top:8px}
.foot{display:flex;align-items:flex-end;justify-content:space-between;margin-top:40px}
.num{font-size:48px;font-weight:600;letter-spacing:-.04em;line-height:1;font-variant-numeric:tabular-nums}
.num small{font-size:15px;font-weight:500;color:var(--sub);letter-spacing:0;margin-left:4px}
.go{width:44px;height:44px;border-radius:50%;background:var(--c);color:var(--on);flex:none;
  display:grid;place-items:center;transition:transform .4s cubic-bezier(.2,.8,.2,1)}
.go svg{width:18px;height:18px}
.card:hover .go{transform:translate(2px,-2px)}

footer{background:var(--tile);padding:40px 0 48px;font-size:12px;color:var(--sub)}
footer h2{font-size:12px;font-weight:600;color:var(--fg);margin:0 0 14px}
dl{display:grid;grid-template-columns:max-content 1fr;gap:8px 24px;margin:0;line-height:1.6}
dt{color:var(--faint)}
dd{margin:0}
@media (max-width:680px){dl{grid-template-columns:1fr;gap:2px}dd{margin-bottom:10px}}
.fine{margin:28px 0 0;padding-top:16px;border-top:1px solid var(--line);color:var(--faint)}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <a class="brand" href="./"><span class="mark" aria-hidden="true"><i style="background:#86BC25"></i><i style="background:#1E49E2"></i><i style="background:#FFE600"></i><i style="background:#FD5108"></i></span>__SITE__</a>
    <nav><a href="#about">データについて</a></nav>
  </div>
</header>
<main class="wrap">
  <section class="hero">
    <h1>__SITE__</h1>
    <p class="lead">4大監査法人の監査先から、1社をランダムにWikipediaで。</p>
    __STATUS__
  </section>
  <div class="grid">
__CARDS__
  </div>
</main>
<footer id="about">
  <div class="wrap">
    <h2>データについて</h2>
    <dl>
      <dt>対象</dt><dd>__SRC_LISTED__ の上場企業</dd>
      <dt>監査法人</dt><dd>__SRC_AUDITOR__（提出日 __P0__〜__P1__）</dd>
      <dt>Wikipedia</dt><dd>__SRC_WIKI__。記事を特定できない企業、共同監査の企業は対象外です。</dd>
      <dt>交代の反映</dt><dd>交代後の有価証券報告書の提出後、毎月の更新で反映します。</dd>
      <dt>一覧</dt><dd><a href="data/companies.json">companies.json</a></dd>
    </dl>
    <p class="fine">最終更新 __UPDATED__ ・ 個人が公開情報をもとに作成した非公式サイトです。各監査法人とは関係ありません。</p>
  </div>
</footer>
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
    for slug, full, short, color, on in FIRMS:
        targets = sorted({c["wiki_title"] for c in companies if c["auditor"] == slug and c["wiki_title"]})
        total = sum(1 for c in companies if c["auditor"] == slug)
        if not targets:
            raise SystemExit(f"{slug} の抽選対象が0社です。データを確認してください。")
        page = REDIRECT_PAGE.format(
            short=esc(short), full=esc(full), site=esc(SITE_NAME), count=len(targets),
            titles=json.dumps(targets, ensure_ascii=False).replace("</", "<\\/"))
        (DOCS / slug).mkdir(parents=True, exist_ok=True)
        (DOCS / slug / "index.html").write_text(page, encoding="utf-8")
        rows.append((slug, full, short, color, on, total, len(targets)))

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
    cards = "\n".join(f"""    <a class="card" href="{slug}/" target="_blank" rel="noopener" style="--c:{color};--on:{on}" aria-label="{esc(full)}の監査先をランダムに開く(新しいタブ)">
      <div><div class="head"><span class="swatch" aria-hidden="true"></span><span class="name">{esc(short)}</span></div><span class="legal">{esc(full)}</span></div>
      <div class="foot">
        <div class="num">{n:,}<small>社</small></div>
        <span class="go" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17L17 7M8 7h9v9"/></svg></span>
      </div>
    </a>""" for slug, full, short, color, on, total, n in rows)

    done = sum(1 for c in companies if c.get("auditor"))
    need = sum(1 for c in companies if c.get("report")) or 1
    if data.get("complete", True):
        status = ""
    else:
        pct = done * 100 // need
        status = (f'<div class="status" role="progressbar" aria-valuenow="{pct}" aria-valuemin="0" aria-valuemax="100" aria-label="データ更新の進み具合">'
                  f'<span>データ更新中</span><span class="bar"><i style="width:{pct}%"></i></span><span>{pct}%</span></div>')
    index = (INDEX_TEMPLATE
             .replace("__STATUS__", status).replace("__CARDS__", cards)
             .replace("__SRC_LISTED__", esc(src["listed_companies"])).replace("__SRC_AUDITOR__", esc(src["auditor"]))
             .replace("__SRC_WIKI__", esc(src["wikipedia"])).replace("__P0__", esc(period[0])).replace("__P1__", esc(period[1]))
             .replace("__UPDATED__", esc(data["generated_at"][:16].replace("T", " ")))
             .replace("__SITE__", esc(SITE_NAME)))
    (DOCS / "index.html").write_text(index, encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    for slug, full, short, color, on, total, n in rows:
        print(f"{slug}: {n}/{total}")


if __name__ == "__main__":
    main()
