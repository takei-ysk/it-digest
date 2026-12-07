# ITトレンド ダイジェスト(スマホアプリ)

システムエンジニアとして、IT全般の技術・潮流・話題・変化を追い続けるための個人用アプリ(PWA)。

- 公開:GitHub Pages(`https://<ユーザー名>.github.io/<リポジトリ名>/`)
- 記事の取得:GitHub Actions(`.github/workflows/fetch.yml`)が毎日2回、情報源のRSSを `inbox/feeds.json` に貯める
- 号の作成:Claudeのスケジュールされたタスクが、火・木・土の朝に `CLAUDE.md` の手順で要約・判断し、`scripts/build_edition.py` が点数・必読・日付を計算して `data/` に書く
- 「今日の必読」:Claudeが全記事を 仕事への影響・複数メディア・反響・継続中・関心分野 の基準で採点し、上位3〜5本を選ぶ
- 記録(既読・保存・用語の学習・関心分野)は、使っている端末のブラウザの中(localStorage)に保存される

## フォルダ構成
| パス | 内容 |
|---|---|
| `index.html` | アプリ本体 |
| `core.js` | 共通の土台(検索・Claudeに聞く・バックアップ・更新の状態)。全アプリで同じファイル |
| `.github/workflows/fetch.yml`・`inbox/feeds.json` | 記事の取得(GitHub Actions)と受信箱 |
| `data/status/` | 取得(fetch.json)と号の作成(build.json)の状態 |
| `manifest.webmanifest`・`sw.js`・`icons/` | ホーム画面に追加してアプリとして動かすための設定 |
| `data/index.json` | 号の一覧 |
| `data/editions/YYYY-MM-DD.json` | 1号分(記事・必読・全体像・キーワード・週のまとめ) |
| `data/terms.json` | IT用語集 |
| `scripts/feeds.json`・`fetch_feeds.py` | 情報源の一覧と、RSSの取得 |
| `scripts/prepare.py`・`build_edition.py`・`status.py` | 候補の取り出し、号の組み立て(点数・必読)、状態の記録 |
| `scripts/validate.py` | data/ の形が正しいか確かめる |
| `CLAUDE.md` | Claudeが更新するときの手順と、必読の採点基準 |
