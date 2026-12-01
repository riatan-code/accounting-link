"""監査先データを更新するスクリプト。

処理の流れ:
  1. EDINETコードリスト(金融庁)から上場企業の一覧を取得する
  2. EDINET API で直近の有価証券報告書を探し、監査報告書から監査法人を判定する
  3. Wikidata を使い、法人番号(または証券コード+社名)で日本語Wikipedia記事を特定する
  4. 日本語Wikipedia API で記事の実在・曖昧さ回避ページでないことを確認する
  5. data/companies.json に保存する

使い方:  python scripts/update_data.py
  環境変数 EDINET_API_KEY (または .env ファイル) にAPIキーが必要。
  前回の結果を data/companies.json から再利用するので、2回目以降は差分だけ取得する。
"""

from __future__ import annotations

import csv
import datetime as dt
import io
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "companies.json"
JST = dt.timezone(dt.timedelta(hours=9))
USER_AGENT = "accounting-link/1.0 (random company research; https://github.com/)"

EDINET_API = "https://api.edinet-fsa.go.jp/api/v2"
CODELIST_URL = "https://disclosure2dl.edinet-fsa.go.jp/searchdocument/codelist/Edinetcode.zip"
LOOKBACK_DAYS = 400  # 決算期が年1回なので、13か月強さかのぼれば全社の最新有報が見つかる

# 監査法人の判定に使う名称(NFKC正規化・空白除去・小文字化した後の文字列で照合)
FIRMS = {
    "tohmatsu": "有限責任監査法人トーマツ",
    "azsa": "有限責任あずさ監査法人",
    "ey": "ey新日本有限責任監査法人",
    "pwc": "pwcjapan有限責任監査法人",
}

# 書類種別コード: 120=有価証券報告書, 030=有価証券届出書(上場直後でまだ有報が無い会社用)
DOC_TYPES_PRIORITY = {"120": 0, "030": 1}


# ---------------------------------------------------------------- 共通

def log(*a):
    print(*a, flush=True)


def http_get(url: str, *, retries: int = 4, accept: str | None = None) -> bytes:
    headers = {"User-Agent": USER_AGENT}
    if accept:
        headers["Accept"] = accept
    for i in range(retries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as r:
                return r.read()
        except (urllib.error.URLError, TimeoutError) as e:
            if i == retries - 1:
                raise
            log(f"  retry ({e}) {url.split('?')[0]}")  # APIキーを含むクエリはログに出さない
            time.sleep(5 * (i + 1))
    raise RuntimeError("unreachable")


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s or "")
    return re.sub(r"\s", "", s).lower()


def norm_company(s: str) -> str:
    s = norm(s)
    return re.sub(r"株式会社|\(株\)", "", s)


def api_key() -> str:
    key = os.environ.get("EDINET_API_KEY", "").strip()
    env = ROOT / ".env"
    if not key and env.exists():
        for line in env.read_text(encoding="utf-8-sig").splitlines():
            if line.strip().startswith("EDINET_API_KEY="):
                key = line.split("=", 1)[1].strip()
    if not key:
        sys.exit("EDINET_API_KEY が設定されていません (README の手順を参照)")
    return key


# ---------------------------------------------------------------- 1. 上場企業一覧

def load_listed_companies() -> tuple[dict[str, dict], str]:
    raw = http_get(CODELIST_URL)
    z = zipfile.ZipFile(io.BytesIO(raw))
    lines = z.read("EdinetcodeDlInfo.csv").decode("cp932").splitlines()
    as_of = lines[0].split(",")[1]  # 例: 2026年12月01日現在
    companies = {}
    for r in csv.reader(lines[2:]):
        if len(r) < 13 or r[2] != "上場" or not r[11]:
            continue
        companies[r[0]] = {
            "edinet_code": r[0],
            "name": r[6],
            "sec_code": r[11][:4],
            "corporate_number": r[12],
            "industry": r[10],
        }
    return companies, as_of


# ---------------------------------------------------------------- 2. 監査法人

def find_latest_reports(key: str, codes: set[str], today: dt.date, days: int,
                        best: dict[str, dict]) -> dict[str, dict]:
    """直近 days 日の提出書類一覧から、各社の最新の有報(無ければ届出書)を探す。

    best に前回の結果を渡すと、それより新しい書類だけで更新する(差分更新)。
    """
    best = {k: v for k, v in best.items() if k in codes}
    for n in range(days):
        day = today - dt.timedelta(days=n)
        url = f"{EDINET_API}/documents.json?date={day}&type=2&Subscription-Key={key}"
        data = json.loads(http_get(url))
        if data.get("metadata", {}).get("status") != "200":
            sys.exit(f"EDINET API エラー: {data}")
        for d in data.get("results") or []:
            code = d.get("edinetCode")
            dtype = d.get("docTypeCode")
            if (code not in codes or dtype not in DOC_TYPES_PRIORITY
                    or d.get("ordinanceCode") != "010"  # 010=企業内容等開示府令(投資信託等を除く)
                    or d.get("withdrawalStatus") != "0" or d.get("csvFlag") != "1"):
                continue
            cand = {
                "doc_id": d["docID"],
                "doc_type": dtype,
                "submitted": d["submitDateTime"],
                "period_end": d.get("periodEnd"),
            }
            cur = best.get(code)
            if (cur is None
                    or DOC_TYPES_PRIORITY[dtype] < DOC_TYPES_PRIORITY[cur["doc_type"]]
                    or (dtype == cur["doc_type"] and cand["submitted"] > cur["submitted"])):
                best[code] = cand
        if n % 50 == 0:
            log(f"  書類一覧 {day} まで確認 (見つかった会社 {len(best)})")
        time.sleep(0.3)
    return best


def detect_auditor(key: str, doc_id: str) -> str | None:
    """書類のCSV(XBRL変換)から監査報告書を読み、監査法人を判定する。

    戻り値: FIRMS のキー / "other"(4大以外) / None(監査報告書が見つからない)
    """
    raw = http_get(f"{EDINET_API}/documents/{doc_id}?type=5&Subscription-Key={key}")
    try:
        z = zipfile.ZipFile(io.BytesIO(raw))
    except zipfile.BadZipFile:
        return None
    found_report = False
    hits: set[str] = set()
    for name in z.namelist():
        # 監査報告書は jpaud-* (aar=監査報告書, aai=監査報告書及び内部統制監査報告書) というファイル名
        if "/jpaud-" not in name or not name.endswith(".csv"):
            continue
        found_report = True
        text = z.read(name).decode("utf-16")
        for row in csv.reader(io.StringIO(text), delimiter="\t"):
            if len(row) < 9:
                continue
            # 監査人の名称を表す要素(署名欄)だけを見る。本文中の「前任監査人」等の記述で誤判定しないため。
            if not re.search(AUDITOR_ELEMENT_RE, row[0]):
                continue
            v = norm(row[8])
            for slug, firm in FIRMS.items():
                if firm in v:
                    hits.add(slug)
    if not found_report:
        return None
    if len(hits) == 1:
        return hits.pop()
    if len(hits) > 1:
        return "multiple"  # 共同監査。どの法人のURLにも入れない
    return "other"


# 監査報告書XBRL内で監査法人名を持つ要素名(EDINETタクソノミ jpaud)
AUDITOR_ELEMENT_RE = r":AuditFirm\d+(?:Consolidated|NonConsolidated)$"


# ---------------------------------------------------------------- 3. Wikipedia 記事

def sparql(query: str) -> list[dict]:
    body = urllib.parse.urlencode({"query": query}).encode()
    req = urllib.request.Request(
        "https://query.wikidata.org/sparql", data=body,
        headers={"Accept": "application/sparql-results+json", "User-Agent": USER_AGENT})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return [{k: v["value"] for k, v in b.items()} for b in json.load(r)["results"]["bindings"]]
        except urllib.error.URLError as e:
            log(f"  retry wikidata ({e})")
            time.sleep(10 * (i + 1))
    raise RuntimeError("Wikidata query failed")


def resolve_wikipedia(companies: dict[str, dict]) -> None:
    """各社に wiki_title / wiki_match を設定する。確実に特定できない会社は None のまま。"""
    by_cn = {c["corporate_number"]: c for c in companies.values() if c["corporate_number"]}
    by_tick = {c["sec_code"]: c for c in companies.values()}
    cn_titles: dict[str, set[str]] = {}
    items_with_cn: dict[str, str] = {}

    cns = list(by_cn)
    for i in range(0, len(cns), 300):
        vals = " ".join(f'"{c}"' for c in cns[i:i + 300])
        for b in sparql(f"""SELECT ?cn ?title WHERE {{ VALUES ?cn {{ {vals} }}
            ?item wdt:P3225 ?cn . ?a schema:about ?item ;
            schema:isPartOf <https://ja.wikipedia.org/> ; schema:name ?title . }}"""):
            cn_titles.setdefault(b["cn"], set()).add(b["title"])

    ticks = list(by_tick)
    tick_hits: dict[str, set[str]] = {}
    for i in range(0, len(ticks), 300):
        vals = " ".join(f'"{t}"' for t in ticks[i:i + 300])
        for b in sparql(f"""SELECT ?t ?title ?label ?cn WHERE {{ VALUES ?t {{ {vals} }}
            ?item p:P414 ?s . ?s pq:P249 ?t .
            ?a schema:about ?item ; schema:isPartOf <https://ja.wikipedia.org/> ; schema:name ?title .
            OPTIONAL {{ ?item rdfs:label ?label FILTER(lang(?label) = "ja") }}
            OPTIONAL {{ ?item wdt:P3225 ?cn }} }}"""):
            c = by_tick[b["t"]]
            # 証券コードは海外市場や過去の上場廃止企業と重複しうるので、社名の一致も必須にする
            if b.get("cn") and b["cn"] != c["corporate_number"]:
                continue
            target = norm_company(c["name"])
            if target in (norm_company(b.get("label", "")), norm_company(re.sub(r" \(.*\)$", "", b["title"]))):
                tick_hits.setdefault(c["edinet_code"], set()).add(b["title"])

    for c in companies.values():
        c["wiki_title"] = None
        c["wiki_match"] = None
        t = cn_titles.get(c["corporate_number"], set())
        if len(t) == 1:
            c["wiki_title"], c["wiki_match"] = t.pop(), "法人番号"
        elif not t:
            t2 = tick_hits.get(c["edinet_code"], set())
            if len(t2) == 1:
                c["wiki_title"], c["wiki_match"] = t2.pop(), "証券コード+社名"

    match_by_title_and_code([c for c in companies.values() if not c["wiki_title"]])

    # 1つの記事に複数の上場企業が対応する場合は、どちらの記事か確定できないので除外
    seen: dict[str, list[dict]] = {}
    for c in companies.values():
        if c["wiki_title"]:
            seen.setdefault(c["wiki_title"], []).append(c)
    for title, cs in seen.items():
        if len(cs) > 1:
            log(f"  重複のため除外: {title} <- {[x['name'] for x in cs]}")
            for x in cs:
                x["wiki_title"] = x["wiki_match"] = None


def match_by_title_and_code(missing: list[dict]) -> None:
    """Wikidata で見つからない会社を、記事名=社名 かつ 記事の市場情報欄に同じ証券コード、で特定する。

    リダイレクト経由の記事は親会社・ブランド等の別記事であることがあるため採用しない。
    """
    cands = []
    for c in missing:
        base = re.sub(r"株式会社", "", unicodedata.normalize("NFKC", c["name"])).strip()
        cands += [(c, base), (c, base + " (企業)")]
    hits: dict[str, set[str]] = {}
    for i in range(0, len(cands), 50):
        chunk = cands[i:i + 50]
        q = urllib.parse.urlencode({
            "action": "query", "format": "json", "formatversion": "2", "prop": "revisions",
            "rvprop": "content", "rvslots": "main", "titles": "|".join(t for _, t in chunk)})
        data = json.loads(http_get(f"https://ja.wikipedia.org/w/api.php?{q}"))["query"]
        norm_map = {n["from"]: n["to"] for n in data.get("normalized", [])}
        pages = {p["title"]: p for p in data["pages"]}
        for c, t in chunk:
            p = pages.get(norm_map.get(t, t))
            if not p or p.get("missing") or "revisions" not in p:
                continue
            text = p["revisions"][0]["slots"]["main"]["content"]
            if text.lstrip().upper().startswith("#REDIRECT") or text.lstrip().startswith("#転送"):
                continue
            code = re.escape(c["sec_code"])
            if re.search(r"\{\{\s*(?:上場情報|市場情報)[^{}]*?(?<![0-9A-Z])" + code + r"(?![0-9A-Z])", text):
                hits.setdefault(c["edinet_code"], set()).add(p["title"])
        time.sleep(0.5)
    for c in missing:
        t = hits.get(c["edinet_code"], set())
        if len(t) == 1:
            c["wiki_title"], c["wiki_match"] = t.pop(), "記事名+証券コード"


def verify_wikipedia(companies: dict[str, dict]) -> None:
    """日本語Wikipediaで記事が実在し、曖昧さ回避・リダイレクトでないことを確認する。"""
    targets = [c for c in companies.values() if c["wiki_title"]]
    for i in range(0, len(targets), 50):
        chunk = targets[i:i + 50]
        q = urllib.parse.urlencode({
            "action": "query", "format": "json", "formatversion": "2", "prop": "pageprops",
            "ppprop": "disambiguation", "titles": "|".join(c["wiki_title"] for c in chunk)})
        data = json.loads(http_get(f"https://ja.wikipedia.org/w/api.php?{q}"))["query"]
        norm_map = {n["from"]: n["to"] for n in data.get("normalized", [])}
        redirects = {r["from"] for r in data.get("redirects", [])}
        pages = {p["title"]: p for p in data["pages"]}
        for c in chunk:
            t = norm_map.get(c["wiki_title"], c["wiki_title"])
            p = pages.get(t)
            if not p or p.get("missing") or "disambiguation" in p.get("pageprops", {}) or t in redirects:
                log(f"  記事確認NG: {c['name']} -> {c['wiki_title']}")
                c["wiki_title"] = c["wiki_match"] = None
            else:
                c["wiki_title"] = t
        time.sleep(0.5)


# ---------------------------------------------------------------- main

def main() -> None:
    key = api_key()
    now = dt.datetime.now(JST)
    today = now.date()

    log("1. 上場企業一覧を取得")
    companies, codelist_as_of = load_listed_companies()
    log(f"  上場企業 {len(companies)} 社 ({codelist_as_of})")

    prev, prev_date = {}, None
    if DATA_FILE.exists():
        old = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        prev = {c["edinet_code"]: c for c in old["companies"]}
        prev_date = dt.date.fromisoformat(old["generated_at"][:10])

    # 前回実行から日が浅ければ、前回以降(+余裕10日)の書類一覧だけを確認する
    days = LOOKBACK_DAYS
    if prev_date and (today - prev_date).days + 10 < LOOKBACK_DAYS:
        days = (today - prev_date).days + 10
    log(f"2. 最新の有価証券報告書を検索 (直近 {days} 日分)")
    prev_reports = {} if days == LOOKBACK_DAYS else {
        k: c["report"] for k, c in prev.items() if c.get("report")}
    reports = find_latest_reports(key, set(companies), today, days, prev_reports)

    for code, c in companies.items():
        c["report"] = reports.get(code)
        c["auditor"] = None

    # Wikipedia の特定は監査法人と無関係なので先に行い、判定が済んだ会社から順に使えるようにする
    log("3. Wikipedia 記事を特定")
    resolve_wikipedia(companies)
    verify_wikipedia(companies)

    def save(complete: bool) -> None:
        submitted = [c["report"]["submitted"][:10] for c in companies.values() if c.get("report")]
        out = {
            "generated_at": now.isoformat(timespec="seconds"),
            "complete": complete,
            "sources": {
                "listed_companies": f"EDINETコードリスト(金融庁) {codelist_as_of}",
                "auditor": "EDINET API v2 で取得した各社の最新の有価証券報告書(上場直後で未提出の会社は有価証券届出書)に含まれる監査報告書",
                "auditor_reports_submitted_between": [min(submitted), max(submitted)] if submitted else None,
                "wikipedia": "Wikidata の法人番号(P3225)による特定を基本とし、補助的に「証券コード+社名」または「記事名+記事内の証券コード」の二重一致で日本語Wikipedia記事を特定",
            },
            "companies": sorted(companies.values(), key=lambda c: c["sec_code"]),
        }
        tmp = DATA_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        tmp.replace(DATA_FILE)  # 書きかけのファイルを読まれないよう、完成してから置き換える

    log("4. 監査報告書から監査法人を判定")
    todo = 0
    for i, (code, c) in enumerate(sorted(companies.items())):
        rep = c["report"]
        if not rep:
            continue
        old = prev.get(code)
        if old and old.get("report") and old["report"]["doc_id"] == rep["doc_id"] and old.get("auditor"):
            c["auditor"] = old["auditor"]  # 同じ書類は前回の判定結果を再利用
            continue
        try:
            c["auditor"] = detect_auditor(key, rep["doc_id"])
        except Exception as e:  # 1社の失敗で全体を止めない
            log(f"  取得失敗 {c['name']} {rep['doc_id']}: {e}")
        todo += 1
        if todo % 200 == 0:
            save(complete=False)  # 途中保存: 中断しても次回はここから再開でき、判定済みの会社はすぐ使える
            log(f"  {todo} 件ダウンロード済み ({i + 1}/{len(companies)}) 途中保存")
        time.sleep(0.5)
    save(complete=True)

    from collections import Counter
    cnt = Counter(c["auditor"] for c in companies.values())
    log("完了:", dict(cnt))
    for slug in FIRMS:
        n = sum(1 for c in companies.values() if c["auditor"] == slug and c["wiki_title"])
        log(f"  {slug}: 監査先 {cnt[slug]} 社 / Wikipedia記事あり {n} 社")


if __name__ == "__main__":
    main()
