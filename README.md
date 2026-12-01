# Audit Roulette

4大監査法人の監査先の上場企業から1社をランダムに選び、日本語Wikipediaの記事を開くサービスです。

| 監査法人 | URL |
|---|---|
| 有限責任監査法人トーマツ | https://riatan-code.github.io/accounting-link/tohmatsu/ |
| 有限責任 あずさ監査法人 | https://riatan-code.github.io/accounting-link/azsa/ |
| EY新日本有限責任監査法人 | https://riatan-code.github.io/accounting-link/ey/ |
| PwC Japan有限責任監査法人 | https://riatan-code.github.io/accounting-link/pwc/ |

トップページ（説明・データの出典）: https://riatan-code.github.io/accounting-link/

## 仕組み

```
[毎月4日 GitHub Actions]
  EDINETコードリスト ──> 上場企業一覧
  EDINET API ─────────> 各社の最新の有価証券報告書の監査報告書 ──> 監査法人
  Wikidata / Wikipedia > 法人番号などで記事を特定・実在確認
        │
        ▼
  data/companies.json ──(build_site.py)──> docs/ (公開ページ)

[利用者がURLを開く]
  docs/<監査法人>/index.html に埋め込んだ記事名リストから
  ブラウザ内で1社を均等な確率で抽選 ──> Wikipediaへ移動
```

- **監査法人の判定**: 監査報告書XBRLの「監査法人名」項目（`AuditFirm1Consolidated` など）を使用。本文は見ないため「前任監査人」等の記述で誤判定しません。共同監査の企業は対象外。
- **Wikipedia記事の特定**（社名だけでは探しません）:
  1. Wikidata の法人番号（P3225）が一致する記事
  2. Wikidata の証券コードと社名が両方一致する記事
  3. 記事名が社名と一致し、かつ記事の市場情報欄に同じ証券コードがある記事（リダイレクトは不可）
  - その上で、記事の実在・曖昧さ回避ページでないことを確認。1つの記事に複数社が対応する場合は除外。

## ファイル

| パス | 内容 |
|---|---|
| `scripts/update_data.py` | データ取得（EDINET・Wikidata・Wikipedia）→ `data/companies.json` |
| `scripts/build_site.py` | `data/companies.json` から公開ページ `docs/` を生成 |
| `.github/workflows/update.yml` | 毎月の自動更新 |
| `docs/` | 公開されるページ（自動生成なので直接編集しない） |

## 運用

基本的に**何もしなくて大丈夫**です。毎月4日に自動でデータが更新されます。

- **今すぐ更新したいとき**: GitHubのリポジトリ画面 → 上部の「Actions」→ 左の「監査先データの月次更新」→ 右の「Run workflow」ボタン。
- **自動更新が失敗したとき**: GitHubから通知メールが届きます。APIキーの期限切れなどが考えられます。
- **APIキーを変えるとき**: リポジトリの「Settings」→「Secrets and variables」→「Actions」→ `EDINET_API_KEY` を編集。

### 手元のパソコンで実行する場合

```
python scripts/update_data.py   # 要: .env に EDINET_API_KEY=... を記載
python scripts/build_site.py
```

Python 3.10以上のみで動き、追加のライブラリは不要です。初回は約3,800社分の書類を取得するため1〜2時間、2回目以降は新しい書類の分だけ取得します。

## 出典

- 金融庁 EDINET（EDINETコードリスト、EDINET API v2）
- Wikidata（CC0）
- Wikipedia 日本語版
