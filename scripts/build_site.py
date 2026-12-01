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


INDEX_TEMPLATE = """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__SITE__</title>
<meta name="description" content="4大監査法人の監査先上場企業から1社をランダムに選び、Wikipediaの記事を開きます。">
<meta property="og:title" content="__SITE__">
<meta property="og:description" content="4大監査法人の監査先上場企業から1社をランダムに選び、Wikipediaの記事を開きます。">
<meta property="og:type" content="website">
<meta name="theme-color" content="#0a0a0a" media="(prefers-color-scheme: dark)">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%23111'/%3E%3Ccircle cx='11' cy='11' r='2.6' fill='%23fff'/%3E%3Ccircle cx='21' cy='21' r='2.6' fill='%23fff'/%3E%3Ccircle cx='16' cy='16' r='2.6' fill='%23fff'/%3E%3C/svg%3E">
<style>
:root{
  --bg:#ffffff;--fg:#0a0a0a;--sub:#6b6b6b;--faint:#a3a3a3;--line:#e8e8e8;--line-strong:#d4d4d4;
  --surface:#fafafa;--hover:#f4f4f4;--accent:#0a0a0a;--on-accent:#fff;--ring:#2563eb;
  --radius:16px;
}
@media (prefers-color-scheme:dark){:root{
  --bg:#0a0a0a;--fg:#ededed;--sub:#a1a1a1;--faint:#666;--line:#1f1f1f;--line-strong:#2e2e2e;
  --surface:#111;--hover:#171717;--accent:#ededed;--on-accent:#0a0a0a;--ring:#60a5fa;
}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);
  font-family:"Inter","Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic UI",Meiryo,system-ui,sans-serif;
  line-height:1.6;-webkit-font-smoothing:antialiased;font-feature-settings:"palt"}
a{color:inherit}
:focus-visible{outline:2px solid var(--ring);outline-offset:3px;border-radius:6px}
.wrap{max-width:960px;margin:0 auto;padding:0 24px}

header{border-bottom:1px solid var(--line)}
header .wrap{height:60px;display:flex;align-items:center;justify-content:space-between}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;font-size:15px;letter-spacing:.01em;text-decoration:none}
.mark{width:22px;height:22px;border-radius:6px;background:var(--accent);display:grid;place-items:center}
.mark svg{width:14px;height:14px;fill:var(--on-accent)}
nav a{font-size:14px;color:var(--sub);text-decoration:none}
nav a:hover{color:var(--fg)}

.hero{padding:72px 0 40px}
.eyebrow{display:inline-flex;align-items:center;gap:8px;font-size:13px;color:var(--sub);
  border:1px solid var(--line);border-radius:999px;padding:4px 12px 4px 10px;margin-bottom:20px}
.dot{width:6px;height:6px;border-radius:50%;background:#22c55e}
.dot.busy{background:#f59e0b;animation:pulse 1.6s ease-in-out infinite}
@keyframes pulse{50%{opacity:.35}}
h1{font-size:clamp(32px,6vw,56px);line-height:1.15;letter-spacing:-.02em;margin:0 0 16px;font-weight:800}
.lead{font-size:clamp(15px,2vw,17px);color:var(--sub);margin:0;max-width:34em}

.progress{margin-top:28px;max-width:320px}
.progress .row{display:flex;justify-content:space-between;font-size:12px;color:var(--sub);margin-bottom:6px;font-variant-numeric:tabular-nums}
.bar{height:4px;border-radius:4px;background:var(--line);overflow:hidden}
.bar i{display:block;height:100%;background:var(--fg);border-radius:4px}

.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;padding-bottom:80px}
@media (max-width:640px){.grid{grid-template-columns:1fr}.hero{padding:48px 0 32px}}
.card{position:relative;display:flex;flex-direction:column;justify-content:space-between;min-height:200px;
  padding:24px;border:1px solid var(--line);border-radius:var(--radius);background:var(--surface);
  transition:border-color .2s,background .2s,transform .2s}
.card:hover{border-color:var(--line-strong);background:var(--hover);transform:translateY(-2px)}
.card:active{transform:translateY(0)}
.card a.go{text-decoration:none}
.card a.go::after{content:"";position:absolute;inset:0;border-radius:var(--radius)}
.card a.go:focus-visible{outline:none}
.card:has(a.go:focus-visible){outline:2px solid var(--ring);outline-offset:3px}
.name{font-size:24px;font-weight:700;letter-spacing:-.01em;line-height:1.3}
.legal{display:block;font-size:12px;color:var(--faint);margin-top:4px}
.foot{display:flex;align-items:flex-end;justify-content:space-between;margin-top:32px}
.num{font-size:40px;font-weight:700;letter-spacing:-.03em;line-height:1;font-variant-numeric:tabular-nums}
.num small{font-size:14px;font-weight:500;color:var(--sub);letter-spacing:0;margin-left:4px}
.cap{font-size:12px;color:var(--faint);margin-top:6px}
.arrow{width:44px;height:44px;border-radius:50%;background:var(--accent);color:var(--on-accent);
  display:grid;place-items:center;transition:transform .25s cubic-bezier(.2,.8,.2,1)}
.arrow svg{width:18px;height:18px}
.card:hover .arrow{transform:translateX(3px) rotate(-45deg)}
.copy{position:absolute;top:16px;right:16px;z-index:1;width:36px;height:36px;border-radius:10px;
  border:1px solid transparent;background:transparent;color:var(--faint);cursor:pointer;display:grid;place-items:center;
  transition:color .15s,background .15s,border-color .15s}
.copy:hover{color:var(--fg);background:var(--bg);border-color:var(--line)}
.copy svg{width:16px;height:16px}

footer{border-top:1px solid var(--line);padding:32px 0 48px;font-size:13px;color:var(--sub)}
details summary{cursor:pointer;list-style:none;display:inline-flex;align-items:center;gap:6px;color:var(--fg);font-weight:600}
details summary::-webkit-details-marker{display:none}
details summary svg{width:14px;height:14px;transition:transform .2s}
details[open] summary svg{transform:rotate(90deg)}
dl{display:grid;grid-template-columns:max-content 1fr;gap:10px 24px;margin:20px 0 0}
dt{color:var(--faint)}
dd{margin:0}
.fine{margin-top:28px;color:var(--faint);font-size:12px}

.toast{position:fixed;left:50%;bottom:28px;transform:translate(-50%,16px);opacity:0;pointer-events:none;
  background:var(--accent);color:var(--on-accent);font-size:13px;padding:10px 16px;border-radius:999px;
  transition:opacity .2s,transform .2s}
.toast.show{opacity:1;transform:translate(-50%,0)}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <a class="brand" href="./"><span class="mark"><svg viewBox="0 0 16 16"><circle cx="5" cy="5" r="1.6"/><circle cx="8" cy="8" r="1.6"/><circle cx="11" cy="11" r="1.6"/></svg></span>__SITE__</a>
    <nav><a href="#about">データについて</a></nav>
  </div>
</header>
<main class="wrap">
  <section class="hero">
    __EYEBROW__
    <h1>知らない会社に、<br>出会う。</h1>
    <p class="lead">監査法人を選ぶと、監査先の上場企業から1社をランダムに選んでWikipediaで開きます。</p>
    __PROGRESS__
  </section>
  <div class="grid">
__CARDS__
  </div>
</main>
<footer id="about">
  <div class="wrap">
    <details>
      <summary><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2"><path d="M6 3l5 5-5 5"/></svg>データについて</summary>
      <dl>
        <dt>対象</dt><dd>__SRC_LISTED__ の上場企業</dd>
        <dt>監査法人</dt><dd>__SRC_AUDITOR__（提出日 __P0__〜__P1__）</dd>
        <dt>Wikipedia</dt><dd>__SRC_WIKI__。記事を特定できない企業、共同監査の企業は対象外です。</dd>
        <dt>交代の反映</dt><dd>交代後の有価証券報告書の提出後、毎月の更新で反映します。</dd>
        <dt>一覧</dt><dd><a href="data/companies.json">companies.json</a></dd>
      </dl>
    </details>
    <p class="fine">最終更新 __UPDATED__ ・ 個人が公開情報をもとに作成した非公式サイトです。各監査法人とは関係ありません。</p>
  </div>
</footer>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script>
document.querySelectorAll(".copy").forEach(function (b) {
  b.addEventListener("click", function () {
    var url = new URL(b.dataset.path, location.href).href, t = document.getElementById("toast");
    navigator.clipboard.writeText(url).then(function () {
      t.textContent = "リンクをコピーしました";
      t.classList.add("show");
      clearTimeout(t._h); t._h = setTimeout(function () { t.classList.remove("show"); }, 1800);
    });
  });
});
</script>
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
        rows.append((slug, full, short, total, len(targets)))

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
    cards = "\n".join(f"""    <article class="card">
      <button class="copy" type="button" data-path="{slug}/" aria-label="{esc(short)}のリンクをコピー" title="リンクをコピー"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/></svg></button>
      <a class="go" href="{slug}/"><span class="name">{esc(short)}</span><span class="legal">{esc(full)}</span></a>
      <div class="foot">
        <div><div class="num">{n:,}<small>社</small></div><div class="cap">監査先 {total:,}社中</div></div>
        <span class="arrow" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></span>
      </div>
    </article>""" for slug, full, short, total, n in rows)

    done = sum(1 for c in companies if c.get("auditor"))
    need = sum(1 for c in companies if c.get("report")) or 1
    updated = esc(data["generated_at"][:10].replace("-", "."))
    if data.get("complete", True):
        eyebrow = f'<span class="eyebrow"><span class="dot"></span>{updated} 更新</span>'
        progress = ""
    else:
        pct = done * 100 // need
        eyebrow = '<span class="eyebrow"><span class="dot busy"></span>データ更新中</span>'
        progress = (f'<div class="progress" role="progressbar" aria-valuenow="{pct}" aria-valuemin="0" aria-valuemax="100" aria-label="データ更新の進み具合">'
                    f'<div class="row"><span>{done:,} / {need:,}社</span><span>{pct}%</span></div>'
                    f'<div class="bar"><i style="width:{pct}%"></i></div></div>')
    index = (INDEX_TEMPLATE
             .replace("__EYEBROW__", eyebrow).replace("__PROGRESS__", progress).replace("__CARDS__", cards)
             .replace("__SRC_LISTED__", esc(src["listed_companies"])).replace("__SRC_AUDITOR__", esc(src["auditor"]))
             .replace("__SRC_WIKI__", esc(src["wikipedia"])).replace("__P0__", esc(period[0])).replace("__P1__", esc(period[1]))
             .replace("__UPDATED__", esc(data["generated_at"][:16].replace("T", " ")))
             .replace("__SITE__", esc(SITE_NAME)))
    (DOCS / "index.html").write_text(index, encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    for slug, full, short, total, n in rows:
        print(f"{slug}: {n}/{total}")


if __name__ == "__main__":
    main()
