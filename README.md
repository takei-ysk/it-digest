# ITトレンド ダイジェスト(スマホアプリ)

システムエンジニアとして、IT全般の技術・潮流・話題・変化を追い続けるための個人用アプリ(PWA)。

- 公開:GitHub Pages(`https://<ユーザー名>.github.io/<リポジトリ名>/`)
- 更新:Claudeのスケジュールされたタスクが、火・木・土の朝に `CLAUDE.md` の手順で `data/` を更新して push する
- 「今日の必読」:Claudeが全記事を 仕事への影響・複数メディア・反響・継続中・関心分野 の基準で採点し、上位3〜5本を選ぶ
- 記録(既読・保存・用語の学習・関心分野)は、使っている端末のブラウザの中(localStorage)に保存される

## フォルダ構成
| パス | 内容 |
|---|---|
| `index.html` | アプリ本体 |
| `manifest.webmanifest`・`sw.js`・`icons/` | ホーム画面に追加してアプリとして動かすための設定 |
| `data/index.json` | 号の一覧 |
| `data/editions/YYYY-MM-DD.json` | 1号分(記事・必読・全体像・キーワード・週のまとめ) |
| `data/terms.json` | IT用語集 |
| `scripts/fetch_feeds.py` | 情報源のRSSを集める |
| `scripts/validate.py` | data/ の形が正しいか確かめる |
| `CLAUDE.md` | Claudeが更新するときの手順と、必読の採点基準 |
