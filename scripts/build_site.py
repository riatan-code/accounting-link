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
<title>{short} | {site}</title>
<meta name="description" content="{full}が監査する上場企業から1社をランダムに選び、Wikipediaの記事を開きます。">
<meta property="og:title" content="{short} | {site}">
<meta property="og:url" content="https://riatan-code.github.io/accounting-link/{slug}/">
<meta property="og:image" content="https://riatan-code.github.io/accounting-link/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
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
<meta property="og:url" content="https://riatan-code.github.io/accounting-link/">
<meta property="og:image" content="https://riatan-code.github.io/accounting-link/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffffff">
<meta name="color-scheme" content="light">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%23111'/%3E%3Crect x='7' y='7' width='8' height='8' rx='2' fill='%2386BC25'/%3E%3Crect x='17' y='7' width='8' height='8' rx='2' fill='%231E49E2'/%3E%3Crect x='7' y='17' width='8' height='8' rx='2' fill='%23FFE600'/%3E%3Crect x='17' y='17' width='8' height='8' rx='2' fill='%23FD5108'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400..700&family=Noto+Sans+JP:wght@400;500;700&display=swap">
<style>
:root{--fg:#1d1d1f;--sub:#6e6e73;--faint:#86868b;--tile:#f5f5f7;--line:#d2d2d7;--ring:#0071e3;
  --gutter:max(22px,calc((100vw - 1100px) / 2 + 22px));--ease:cubic-bezier(.2,.8,.2,1)}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:#fff;color:var(--fg);overflow-x:hidden;
  font-family:"Inter",-apple-system,BlinkMacSystemFont,"SF Pro Text","Hiragino Sans","Noto Sans JP","Yu Gothic UI",sans-serif;
  line-height:1.5;-webkit-font-smoothing:antialiased;font-feature-settings:"palt"}
a{color:inherit}
:focus-visible{outline:2px solid var(--ring);outline-offset:4px;border-radius:8px}
.wrap{padding:0 var(--gutter)}

header{position:sticky;top:0;z-index:20;background:rgba(255,255,255,.8);
  -webkit-backdrop-filter:saturate(180%) blur(20px);backdrop-filter:saturate(180%) blur(20px);
  border-bottom:1px solid rgba(0,0,0,.08)}
header .wrap{height:52px;display:flex;align-items:center;justify-content:space-between}
.brand{display:flex;align-items:center;gap:10px;font-weight:600;font-size:15px;letter-spacing:-.01em;text-decoration:none}
.mark{display:grid;grid-template-columns:repeat(2,8px);gap:2px}
.mark i{width:8px;height:8px;border-radius:2px}
nav a{font-size:13px;color:var(--sub);text-decoration:none}
nav a:hover{color:var(--fg)}

.hero{padding-top:88px;padding-bottom:48px;display:flex;align-items:flex-end;justify-content:space-between;gap:32px;flex-wrap:wrap}
h1{font-size:clamp(48px,9vw,112px);line-height:.95;letter-spacing:-.045em;margin:0;font-weight:700}
.lead{font-size:clamp(16px,2vw,19px);color:var(--sub);margin:20px 0 0;letter-spacing:-.01em}
.meta{display:flex;flex-direction:column;align-items:flex-end;gap:6px;font-size:13px;color:var(--sub);text-align:right;padding-bottom:6px}
.meta b{font-size:28px;font-weight:600;color:var(--fg);letter-spacing:-.03em;font-variant-numeric:tabular-nums}
.status{display:flex;align-items:center;gap:8px;font-size:12px;color:var(--faint);font-variant-numeric:tabular-nums}
.status .bar{width:64px;height:3px;border-radius:3px;background:#e8e8ed;overflow:hidden}
.status .bar i{display:block;height:100%;background:var(--fg)}
@media (max-width:680px){.hero{padding-top:56px;padding-bottom:32px}.meta{align-items:flex-start;text-align:left}}

/* ---- 横に流れるカード ---- */
.track{display:flex;gap:20px;overflow-x:auto;overscroll-behavior-x:contain;scroll-snap-type:x mandatory;
  padding:8px var(--gutter) 28px;scroll-padding-inline:var(--gutter);scrollbar-width:none;cursor:grab;
  -webkit-user-select:none;user-select:none}
.track::-webkit-scrollbar{display:none}
.track.dragging{cursor:grabbing;scroll-snap-type:none}
.track.dragging .card{pointer-events:none}
.card{--w:clamp(280px,30vw,380px);position:relative;flex:0 0 var(--w);height:calc(var(--w) * 1.36);
  scroll-snap-align:start;border-radius:32px;background:var(--tile);overflow:hidden;isolation:isolate;
  display:flex;flex-direction:column;justify-content:space-between;padding:28px;text-decoration:none;
  -webkit-user-drag:none;opacity:0;animation:fade .9s var(--ease) forwards;animation-delay:calc(var(--i) * 90ms + 150ms);
  transition:box-shadow .5s var(--ease)}
@keyframes fade{to{opacity:1}}
.card>*{animation:slide 1s var(--ease) backwards;animation-delay:calc(var(--i) * 90ms + 150ms)}
@keyframes slide{from{transform:translateX(48px)}}
.card:hover{box-shadow:0 30px 60px -30px rgba(0,0,0,.3)}
@media (max-width:680px){.card{--w:78vw}}
.top{display:flex;justify-content:space-between;align-items:center}
.idx{font-size:13px;font-weight:600;color:var(--faint);font-variant-numeric:tabular-nums;letter-spacing:.02em}
.go{width:44px;height:44px;border-radius:50%;background:var(--c);color:var(--on);display:grid;place-items:center;
  transition:transform .5s var(--ease)}
.go svg{width:18px;height:18px}
.card:hover .go{transform:rotate(45deg)}
.wheel{position:absolute;z-index:-1;width:76%;aspect-ratio:1;right:-22%;top:14%;
  transition:transform 1.4s var(--ease)}
.wheel svg{width:100%;height:100%;display:block;animation:idle 60s linear infinite}
@keyframes idle{to{transform:rotate(360deg)}}
.card:hover .wheel{transform:rotate(150deg) scale(1.04)}
.name{font-size:clamp(30px,3.2vw,40px);font-weight:700;letter-spacing:-.035em;line-height:1.1}
.legal{font-size:13px;color:var(--sub);margin-top:8px}
.num{margin-top:18px;font-size:15px;color:var(--sub)}
.num b{font-size:22px;font-weight:600;color:var(--fg);letter-spacing:-.02em;font-variant-numeric:tabular-nums;margin-right:2px}
.card.lucky{background:#1d1d1f;color:#f5f5f7}
.card.lucky .legal,.card.lucky .num{color:#a1a1a6}
.card.lucky .idx{color:#6e6e73}
.card.lucky .go{background:#f5f5f7;color:#1d1d1f}

.controls{display:flex;align-items:center;justify-content:space-between;gap:24px;padding-bottom:96px}
.progress{flex:1;max-width:320px;height:2px;background:#e8e8ed;border-radius:2px;overflow:hidden}
.progress i{display:block;height:100%;width:25%;background:var(--fg);border-radius:2px;transform-origin:left;transition:transform .2s linear}
.counter{font-size:13px;color:var(--sub);font-variant-numeric:tabular-nums;min-width:56px}
.left{display:flex;align-items:center;gap:20px;flex:1}
.arrows{display:flex;gap:10px}
.arrows button{width:44px;height:44px;border-radius:50%;border:0;background:var(--tile);color:var(--fg);cursor:pointer;
  display:grid;place-items:center;transition:background .2s,opacity .2s}
.arrows button:hover{background:#e8e8ed}
.arrows button:disabled{opacity:.35;cursor:default}
.arrows svg{width:18px;height:18px}

/* デスクトップ: カーソルに追従するラベル */
.cursor{--x:-200px;--y:-200px;position:fixed;left:0;top:0;z-index:30;pointer-events:none;width:84px;height:84px;margin:-42px 0 0 -42px;border-radius:50%;
  background:var(--cc,#1d1d1f);color:var(--co,#fff);display:grid;place-items:center;font-size:13px;font-weight:600;letter-spacing:-.01em;
  transform:translate(var(--x),var(--y)) scale(0);transition:transform .35s var(--ease),background .3s,color .3s}
.cursor.on{transform:translate(var(--x),var(--y)) scale(1)}
@media (hover:none),(pointer:coarse){.cursor{display:none}}

footer{background:var(--tile);padding:40px 0 48px;font-size:12px;color:var(--sub)}
footer h2{font-size:12px;font-weight:600;color:var(--fg);margin:0 0 14px}
dl{display:grid;grid-template-columns:max-content 1fr;gap:8px 24px;margin:0;line-height:1.6;max-width:1056px}
dt{color:var(--faint)}
dd{margin:0}
@media (max-width:680px){dl{grid-template-columns:1fr;gap:2px}dd{margin-bottom:10px}}
.fine{margin:28px 0 0;padding-top:16px;border-top:1px solid var(--line);color:var(--faint);max-width:1056px}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}.card{opacity:1}}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <a class="brand" href="./"><span class="mark" aria-hidden="true"><i style="background:#86BC25"></i><i style="background:#1E49E2"></i><i style="background:#FFE600"></i><i style="background:#FD5108"></i></span>__SITE__</a>
    <nav><a href="#about">データについて</a></nav>
  </div>
</header>
<main>
  <section class="hero wrap">
    <div>
      <h1>__SITE__</h1>
      <p class="lead">4大監査法人の監査先から、1社をランダムにWikipediaで。</p>
    </div>
    <div class="meta"><b>__TOTAL__</b><span>社の上場企業から抽選</span>__STATUS__</div>
  </section>
  <div class="track" id="track" tabindex="0" aria-label="監査法人を選ぶ">
__CARDS__
  </div>
  <div class="controls wrap">
    <div class="left">
      <span class="counter" id="counter">01 / 05</span>
      <span class="progress" aria-hidden="true"><i id="bar"></i></span>
    </div>
    <div class="arrows">
      <button type="button" id="prev" aria-label="前へ"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 6l-6 6 6 6"/></svg></button>
      <button type="button" id="next" aria-label="次へ"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 6l6 6-6 6"/></svg></button>
    </div>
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
<div class="cursor" id="cursor" aria-hidden="true">Spin</div>
<script>
(function () {
  var track = document.getElementById("track"), cards = [].slice.call(track.querySelectorAll(".card"));
  var bar = document.getElementById("bar"), counter = document.getElementById("counter");
  var prev = document.getElementById("prev"), next = document.getElementById("next");
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function step() { return cards[0].offsetWidth + parseFloat(getComputedStyle(track).columnGap || 20); }

  // スクロール位置を表示に反映
  function update() {
    var max = track.scrollWidth - track.clientWidth, r = max > 0 ? track.scrollLeft / max : 0;
    var vis = track.clientWidth / track.scrollWidth;
    bar.style.width = (vis * 100) + "%";
    bar.style.transform = "translateX(" + (r * (1 / vis - 1) * 100) + "%)";
    var i = Math.min(cards.length - 1, Math.round(track.scrollLeft / step()));
    if (track.scrollLeft >= max - 2) i = cards.length - 1;
    counter.textContent = pad(i + 1) + " / " + pad(cards.length);
    prev.disabled = track.scrollLeft <= 2; next.disabled = track.scrollLeft >= max - 2;
  }
  track.addEventListener("scroll", update, { passive: true });
  window.addEventListener("resize", update);
  prev.onclick = function () { track.scrollBy({ left: -step(), behavior: "smooth" }); };
  next.onclick = function () { track.scrollBy({ left: step(), behavior: "smooth" }); };
  track.addEventListener("keydown", function (e) {
    if (e.target !== track) return;
    if (e.key === "ArrowRight") { next.onclick(); e.preventDefault(); }
    if (e.key === "ArrowLeft") { prev.onclick(); e.preventDefault(); }
  });

  // マウスでつかんで横に動かす(タッチは標準のスワイプ)
  var down = false, moved = false, sx = 0, sl = 0;
  track.addEventListener("pointerdown", function (e) {
    if (e.pointerType !== "mouse" || e.button !== 0) return;
    down = true; moved = false; sx = e.clientX; sl = track.scrollLeft;
  });
  window.addEventListener("pointermove", function (e) {
    if (!down) return;
    var dx = e.clientX - sx;
    if (!moved && Math.abs(dx) > 6) { moved = true; track.classList.add("dragging"); }
    if (moved) track.scrollLeft = sl - dx;
  });
  window.addEventListener("pointerup", function () {
    if (!down) return; down = false;
    if (moved) {
      var target = Math.round(track.scrollLeft / step()) * step(), from = track.scrollLeft;
      track.classList.remove("dragging"); track.scrollLeft = from;
      track.scrollTo({ left: target, behavior: "smooth" });
    }
  });
  track.addEventListener("click", function (e) { if (moved) { e.preventDefault(); moved = false; } }, true);
  track.addEventListener("dragstart", function (e) { e.preventDefault(); });

  // どれか1つ: 4法人から均等に選んで開く
  var lucky = track.querySelector(".lucky");
  if (lucky) lucky.addEventListener("click", function (e) {
    e.preventDefault();
    var s = lucky.dataset.slugs.split(","), b = new Uint32Array(1); crypto.getRandomValues(b);
    window.open(s[b[0] % s.length] + "/", "_blank", "noopener");
  });

  // カーソル追従ラベル
  var cur = document.getElementById("cursor");
  if (matchMedia("(hover:hover) and (pointer:fine)").matches) {
    window.addEventListener("pointermove", function (e) {
      cur.style.setProperty("--x", e.clientX + "px"); cur.style.setProperty("--y", e.clientY + "px");
    });
    cards.forEach(function (c) {
      c.addEventListener("pointerenter", function () {
        var cs = getComputedStyle(c);
        cur.style.setProperty("--cc", cs.getPropertyValue("--c")); cur.style.setProperty("--co", cs.getPropertyValue("--on"));
        cur.classList.add("on");
      });
      c.addEventListener("pointerleave", function () { cur.classList.remove("on"); });
    });
  }
  update();
})();
</script>
</body>
</html>
"""


def wheel_svg(colors: list[str], n: int = 12) -> str:
    """ルーレット盤のSVG。colors を順に使い、1色なら濃淡を交互にする。"""
    import math
    parts = []
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n - math.pi / 2, 2 * math.pi * (i + 1) / n - math.pi / 2
        x0, y0 = 100 + 100 * math.cos(a0), 100 + 100 * math.sin(a0)
        x1, y1 = 100 + 100 * math.cos(a1), 100 + 100 * math.sin(a1)
        color = colors[i % len(colors)]
        op = (1 if i % 2 == 0 else .35) if len(colors) == 1 else 1
        parts.append(f'<path d="M100 100L{x0:.2f} {y0:.2f}A100 100 0 0 1 {x1:.2f} {y1:.2f}Z" fill="{color}" fill-opacity="{op}"/>')
    return ('<svg viewBox="0 0 200 200">' + "".join(parts)
            + '<circle cx="100" cy="100" r="34" fill="currentColor" style="color:var(--hub)"/></svg>')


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
            short=esc(short), full=esc(full), site=esc(SITE_NAME), count=len(targets), slug=slug,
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
    arrow = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17L17 7M8 7h9v9"/></svg>'
    cards = "\n".join(f"""    <a class="card" href="{slug}/" target="_blank" rel="noopener" draggable="false" style="--i:{i};--c:{color};--on:{on};--hub:#f5f5f7" aria-label="{esc(full)}の監査先をランダムに開く(新しいタブ)">
      <div class="top"><span class="idx">{i + 1:02d}</span><span class="go" aria-hidden="true">{arrow}</span></div>
      <div class="wheel" aria-hidden="true">{wheel_svg([color])}</div>
      <div><div class="name">{esc(short)}</div><div class="legal">{esc(full)}</div><div class="num"><b>{n:,}</b>社</div></div>
    </a>""" for i, (slug, full, short, color, on, total, n) in enumerate(rows))
    cards += f"""
    <a class="card lucky" href="./" draggable="false" data-slugs="{','.join(r[0] for r in rows)}" style="--i:{len(rows)};--c:#f5f5f7;--on:#1d1d1f;--hub:#1d1d1f" aria-label="4法人のどれかからランダムに開く(新しいタブ)">
      <div class="top"><span class="idx">{len(rows) + 1:02d}</span><span class="go" aria-hidden="true">{arrow}</span></div>
      <div class="wheel" aria-hidden="true">{wheel_svg([r[3] for r in rows])}</div>
      <div><div class="name">Any firm</div><div class="legal">4法人のどこかから</div><div class="num"><b>{sum(r[6] for r in rows):,}</b>社</div></div>
    </a>"""

    done = sum(1 for c in companies if c.get("auditor"))
    need = sum(1 for c in companies if c.get("report")) or 1
    if data.get("complete", True):
        status = ""
    else:
        pct = done * 100 // need
        status = (f'<div class="status" role="progressbar" aria-valuenow="{pct}" aria-valuemin="0" aria-valuemax="100" aria-label="データ更新の進み具合">'
                  f'<span>データ更新中</span><span class="bar"><i style="width:{pct}%"></i></span><span>{pct}%</span></div>')
    index = (INDEX_TEMPLATE
             .replace("__STATUS__", status).replace("__TOTAL__", f"{sum(r[6] for r in rows):,}").replace("__CARDS__", cards)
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
