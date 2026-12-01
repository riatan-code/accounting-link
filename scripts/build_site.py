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
h1{font-size:clamp(44px,8vw,96px);line-height:.95;letter-spacing:-.045em;margin:0;font-weight:700}
.lead{font-size:clamp(15px,1.7vw,18px);color:var(--sub);margin:20px 0 0;letter-spacing:-.01em}
.meta{position:relative;isolation:isolate;z-index:1;display:flex;flex-direction:column;align-items:flex-end;gap:8px;font-size:13px;color:var(--sub);text-align:right;padding-bottom:4px}
.meta::before{content:"";position:absolute;z-index:-1;inset:-10px -24px;background:radial-gradient(closest-side,rgba(255,255,255,.85) 40%,rgba(255,255,255,0));pointer-events:none}
.orb{position:fixed;inset:0;width:100%;height:100%;z-index:0;pointer-events:none;opacity:0;transition:opacity 1.2s}
.orb.ready{opacity:1}
main,footer{position:relative;z-index:1}
.stat{display:flex;align-items:baseline;gap:6px;line-height:1}
.stat b{font-size:clamp(44px,5.6vw,68px);font-weight:600;color:var(--fg);letter-spacing:-.045em;font-variant-numeric:tabular-nums}
.stat span{font-size:clamp(16px,1.8vw,20px);font-weight:500;color:var(--fg)}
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
  scroll-snap-align:start;border-radius:32px;background:rgba(245,245,247,.72);-webkit-backdrop-filter:blur(24px) saturate(160%);backdrop-filter:blur(24px) saturate(160%);overflow:hidden;isolation:isolate;
  display:flex;flex-direction:column;justify-content:flex-end;padding:28px;text-decoration:none;
  -webkit-user-drag:none;opacity:0;animation:fade .9s var(--ease) forwards;animation-delay:calc(var(--i) * 90ms + 150ms);
  transition:box-shadow .5s var(--ease)}
@keyframes fade{to{opacity:1}}
.card>*{animation:slide 1s var(--ease) backwards;animation-delay:calc(var(--i) * 90ms + 150ms)}
@keyframes slide{from{transform:translateX(48px)}}
.card:hover{box-shadow:0 30px 60px -30px rgba(0,0,0,.3)}
@media (max-width:680px){.card{--w:78vw}}
.info{display:flex;align-items:flex-end;justify-content:space-between;gap:16px}
.go{width:44px;height:44px;border-radius:50%;background:var(--c);color:var(--on);display:grid;place-items:center;
  transition:transform .5s var(--ease)}
.go svg{width:18px;height:18px}
.card:hover .go{transform:rotate(45deg)}
.wheel{position:absolute;z-index:-1;width:80%;aspect-ratio:1;right:-24%;top:7%;
  transition:transform 1.4s var(--ease)}
.wheel svg{width:100%;height:100%;display:block;animation:idle 14s linear infinite}
@keyframes idle{to{transform:rotate(360deg)}}
.name{font-size:clamp(30px,3.2vw,40px);font-weight:700;letter-spacing:-.035em;line-height:1.1}
.legal{font-size:13px;color:var(--sub);margin-top:8px}
.num{margin-top:18px;font-size:15px;color:var(--sub)}
.num b{font-size:22px;font-weight:600;color:var(--fg);letter-spacing:-.02em;font-variant-numeric:tabular-nums;margin-right:2px}

.controls{display:flex;align-items:center;justify-content:space-between;gap:24px;padding-top:4px;padding-bottom:96px}
.progress{flex:1;max-width:240px;height:2px;background:#e8e8ed;border-radius:2px;overflow:hidden}
.progress i{display:block;height:100%;width:25%;background:var(--fg);border-radius:2px;transform-origin:left;transition:transform .2s linear}
.arrows{display:flex;gap:10px}
.arrows button{width:44px;height:44px;border-radius:50%;border:0;background:var(--tile);color:var(--fg);cursor:pointer;
  display:grid;place-items:center;transition:background .2s,opacity .2s}
.arrows button:hover{background:#e8e8ed}
.arrows button:disabled{opacity:.35;cursor:default}
.arrows svg{width:18px;height:18px}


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
<canvas class="orb" id="orb" aria-hidden="true" data-colors='__ORB_COLORS__' data-counts='__ORB_COUNTS__'></canvas>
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
    <div class="meta"><div class="stat"><b id="total" aria-label="__TOTAL__社">__TOTAL__</b><span>社</span></div><span>抽選対象の上場企業</span>__STATUS__</div>
  </section>
  <div class="track" id="track" tabindex="0" aria-label="監査法人を選ぶ">
__CARDS__
  </div>
  <div class="controls wrap">
    <span class="progress" aria-hidden="true"><i id="bar"></i></span>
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
<script>
(function () {
  var track = document.getElementById("track"), cards = [].slice.call(track.querySelectorAll(".card"));
  var bar = document.getElementById("bar");
  var prev = document.getElementById("prev"), next = document.getElementById("next");
  function step() { return cards[0].offsetWidth + parseFloat(getComputedStyle(track).columnGap || 20); }

  // スクロール位置を表示に反映
  function update() {
    var max = track.scrollWidth - track.clientWidth, r = max > 0 ? track.scrollLeft / max : 0;
    var vis = track.clientWidth / track.scrollWidth;
    bar.style.width = (vis * 100) + "%";
    bar.style.transform = "translateX(" + (r * (1 / vis - 1) * 100) + "%)";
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

  // 合計社数: 0から高速でカウントアップし、減速して最終値で止まる
  var tot = document.getElementById("total"), goal = parseInt(tot.textContent.replace(/\D/g, ""), 10);
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
    var dur = 1800, t0 = Date.now() + 200, fmt = function (v) { return v.toLocaleString("en-US"); };
    window.AR_T0 = t0; window.AR_DUR = dur;  // 粒の集まる速さを数字と合わせる
    tot.textContent = "0";
    setTimeout(function () { tot.textContent = fmt(goal); }, dur + 400);  // 必ず最終値で止める
    (function tick() {
      var p = Math.min(1, Math.max(0, (Date.now() - t0) / dur));
      tot.textContent = fmt(Math.round(goal * (p === 1 ? 1 : 1 - Math.pow(2, -10 * p))));
      if (p < 1) setTimeout(tick, 16);
    })();
  }

  update();
})();
</script>
<script type="module">
// 抽選対象の企業を1社=1粒の光で表し、画面全体の背景に大きな球体として描く
const cv = document.getElementById("orb");
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
try {
  const THREE = await import("https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js");
  const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
  const colors = JSON.parse(cv.dataset.colors).map(hex), counts = JSON.parse(cv.dataset.counts);
  const N = counts.reduce((a, b) => a + b, 0);

  // 法人の並びをシャッフルして球面に混ぜる。出現順も別にシャッフルする
  const firm = [];
  counts.forEach((c, f) => { for (let i = 0; i < c; i++) firm.push(f); });
  const shuffle = (a) => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  shuffle(firm);
  const order = shuffle([...Array(N).keys()]);
  const pos = new Float32Array(N * 3), start = new Float32Array(N * 3), col = new Float32Array(N * 3);
  const aFirm = new Float32Array(N), aOrder = new Float32Array(N), aRand = new Float32Array(N);
  const byFirm = colors.map(() => []);
  for (let i = 0; i < N; i++) {
    const y = 1 - 2 * (i + 0.5) / N, r = Math.sqrt(1 - y * y), th = i * 2.399963, k = 1 + (Math.random() - 0.5) * 0.08;
    pos.set([Math.cos(th) * r * k, y * k, Math.sin(th) * r * k], i * 3);
    const u = Math.random() * 2 - 1, ph = Math.random() * Math.PI * 2, s = Math.sqrt(1 - u * u), d = 2.5 + Math.random() * 3.5;
    start.set([Math.cos(ph) * s * d, u * d, Math.sin(ph) * s * d], i * 3);
    col.set(colors[firm[i]], i * 3);
    aFirm[i] = firm[i]; aOrder[i] = order[i]; aRand[i] = Math.random();
    byFirm[firm[i]].push(order[i]);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  geo.setAttribute("aStart", new THREE.BufferAttribute(start, 3));
  geo.setAttribute("aColor", new THREE.BufferAttribute(col, 3));
  geo.setAttribute("aFirm", new THREE.BufferAttribute(aFirm, 1));
  geo.setAttribute("aOrder", new THREE.BufferAttribute(aOrder, 1));
  geo.setAttribute("aRand", new THREE.BufferAttribute(aRand, 1));

  const U = { uProg: { value: still ? 1 : 0 }, uTime: { value: 0 }, uN: { value: N }, uHi: { value: -1 }, uHiMix: { value: 0 },
    uPx: { value: 1 }, uFade: { value: 1 }, uPick: { value: -1 }, uPickT: { value: -9 } };
  const mat = new THREE.ShaderMaterial({
    uniforms: U, transparent: true, depthWrite: false, premultipliedAlpha: true,
    vertexShader: `
      attribute vec3 aStart; attribute vec3 aColor; attribute float aFirm; attribute float aOrder; attribute float aRand;
      uniform float uProg, uTime, uN, uHi, uHiMix, uPx, uFade, uPick, uPickT;
      varying vec3 vColor; varying float vAlpha;
      void main() {
        float a = clamp((uProg * uN - aOrder) / (uN * 0.12), 0.0, 1.0);
        a = 1.0 - pow(1.0 - a, 3.0);
        vec3 p = mix(aStart, position, a);
        p += normalize(position) * sin(uTime * 1.3 + aRand * 6.2832) * 0.014 * a;
        float pk = (abs(aOrder - uPick) < 0.5) ? sin(clamp((uTime - uPickT) / 1.6, 0.0, 1.0) * 3.14159) : 0.0;
        p *= 1.0 + pk * 0.6;
        vec4 mv = modelViewMatrix * vec4(p, 1.0);
        vec4 c = modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0);
        float depth = clamp((mv.z - c.z) / length((modelViewMatrix * vec4(1.0, 0.0, 0.0, 0.0)).xyz), -1.0, 1.0);
        gl_Position = projectionMatrix * mv;
        float on = abs(aFirm - uHi) < 0.5 ? 1.0 : 0.0;
        float hl = mix(1.0, mix(0.08, 1.0, on), uHiMix);
        float big = mix(1.0, mix(0.7, 1.6, on), uHiMix) * (1.0 + pk * 6.0);
        gl_PointSize = uPx * big * (0.55 + aRand * 0.8) * mix(0.6, 1.45, depth * 0.5 + 0.5);
        vAlpha = a * max(hl, pk) * mix(0.18, 1.0, depth * 0.5 + 0.5) * max(uFade, pk);
        vColor = aColor;
      }`,
    fragmentShader: `
      varying vec3 vColor; varying float vAlpha;
      void main() {
        float d = length(gl_PointCoord - 0.5);
        if (d > 0.5) discard;
        float al = vAlpha * smoothstep(0.5, 0.3, d);
        gl_FragColor = vec4(vColor * al, al);
      }`,
  });
  const orb = new THREE.Points(geo, mat);
  const scene = new THREE.Scene(); scene.add(orb);
  const cam = new THREE.PerspectiveCamera(35, 1, 0.1, 100); cam.position.z = 10;
  const gl = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: true, powerPreference: "low-power" });
  const pr = Math.min(devicePixelRatio, 2); gl.setPixelRatio(pr);

  // 画面の形に合わせて球体の位置と大きさを決める(横長: 右寄りに大きく / 縦長: 上部に画面幅より大きく)
  let base = { x: 0, y: 0, s: 1 }, baseFade = 1;
  const fit = () => {
    const w = innerWidth, h = innerHeight; gl.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix();
    const vh = 2 * cam.position.z * Math.tan(THREE.MathUtils.degToRad(cam.fov / 2)), vw = vh * cam.aspect;
    base = w / h > 0.9 ? { x: vw * 0.24, y: vh * 0.06, s: vh * 0.42 } : { x: vw * 0.28, y: vh * 0.2, s: vw * 0.62 };
    U.uPx.value = pr * Math.min(7, Math.max(3.2, Math.min(w, h) / 150));
    baseFade = w / h > 0.9 ? 1 : 0.6;  // 縦長(スマホ)は文字と重なるので控えめに
  };
  addEventListener("resize", fit); fit();

  // タイルにマウスを重ねると、その法人の粒だけを強調する。押すと1粒が光って飛び出す
  let hover = false, px = 0, py = 0;
  document.querySelectorAll(".track .card").forEach((c, i) => {
    const on = () => { U.uHi.value = i; hover = true; }, off = () => { hover = false; };
    c.addEventListener("pointerenter", on); c.addEventListener("pointerleave", off);
    c.addEventListener("focus", on); c.addEventListener("blur", off);
    c.addEventListener("click", () => {
      const list = byFirm[i]; U.uPick.value = list[Math.floor(Math.random() * list.length)]; U.uPickT.value = U.uTime.value;
    });
  });
  addEventListener("pointermove", (e) => { px = e.clientX / innerWidth - 0.5; py = e.clientY / innerHeight - 0.5; }, { passive: true });

  const t0 = window.AR_T0 || 0, dur = window.AR_DUR || 1;
  let last = performance.now(), ry = 0, sm = 0;
  const loop = (now) => {
    requestAnimationFrame(loop);
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    if (document.hidden) return;
    U.uHiMix.value += ((hover ? 1 : 0) - U.uHiMix.value) * Math.min(1, dt * 8);
    // スクロールに合わせて回転を進め、少し拡大しながら薄くして、下の内容を読みやすくする
    const sc = Math.min(1.5, scrollY / innerHeight);
    sm += (sc - sm) * Math.min(1, dt * 6);
    if (!still) {
      U.uTime.value += dt;
      const p = Math.min(1, Math.max(0, (Date.now() - t0) / dur));
      U.uProg.value = p >= 1 ? 1 : 1 - Math.pow(2, -10 * p);
      ry += dt * 0.12;
    }
    U.uFade.value = baseFade * (1 - Math.min(1, sm) * 0.55);
    orb.position.set(base.x, base.y + sm * base.s * 0.5, 0);
    orb.scale.setScalar(base.s * (1 + sm * 0.25));
    orb.rotation.y += (ry + sm * 1.6 + px * 0.5 - orb.rotation.y) * Math.min(1, dt * 4);
    orb.rotation.x += (0.3 + py * 0.35 - orb.rotation.x) * Math.min(1, dt * 4);
    gl.render(scene, cam);
  };
  requestAnimationFrame(loop);
  cv.classList.add("ready");
} catch (e) {
  cv.remove();  // WebGLが使えない環境では何も表示しない
}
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
    cards = "\n".join(f"""    <a class="card" href="{slug}/" target="_blank" rel="noopener" draggable="false" style="--i:{i};--c:{color};--on:{on};--hub:#eef0f2" aria-label="{esc(full)}の監査先をランダムに開く(新しいタブ)">
      <div class="wheel" aria-hidden="true">{wheel_svg([color])}</div>
      <div class="info"><div><div class="name">{esc(short)}</div><div class="legal">{esc(full)}</div><div class="num"><b>{n:,}</b>社</div></div><span class="go" aria-hidden="true">{arrow}</span></div>
    </a>""" for i, (slug, full, short, color, on, total, n) in enumerate(rows))

    done = sum(1 for c in companies if c.get("auditor"))
    need = sum(1 for c in companies if c.get("report")) or 1
    if data.get("complete", True):
        status = ""
    else:
        pct = done * 100 // need
        status = (f'<div class="status" role="progressbar" aria-valuenow="{pct}" aria-valuemin="0" aria-valuemax="100" aria-label="データ更新の進み具合">'
                  f'<span>データ更新中</span><span class="bar"><i style="width:{pct}%"></i></span><span>{pct}%</span></div>')
    index = (INDEX_TEMPLATE
             .replace("__STATUS__", status)
             .replace("__ORB_COLORS__", json.dumps([("#F5D000" if r[3] == "#FFE600" else r[3]) for r in rows]))
             .replace("__ORB_COUNTS__", json.dumps([r[6] for r in rows])).replace("__TOTAL__", f"{sum(r[6] for r in rows):,}").replace("__CARDS__", cards)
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
