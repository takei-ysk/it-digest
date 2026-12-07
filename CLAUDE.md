# ITトレンド ダイジェスト:更新の手順(Claude向け)

このリポジトリは、システムエンジニアの武井さんがiPhoneで読むIT情報アプリ(PWA、GitHub Pagesで公開)です。
目的は「幅広いIT情報の中から、SEとして押さえておくべきものを先に渡し、技術・潮流・話題・変化に敏感でいられるようにすること」。
スケジュールされたタスクから起動されたら、次の手順で**最新号の追加**と**用語の追加**を行い、`main` に push する。
ユーザーへの質問はせず、最後まで自分で判断して進める。**変更してよいのは data/ だけ**(index.html・core.js・sw.js・scripts・inbox は変更しない)。

## 読者について(必読の選定に使う)
- 日本のシステムエンジニア(SIer・業務システム寄り)。情報処理安全確保支援士の勉強を終えたところ。
- 関心分野:**AI・データ(ai)、クラウド・インフラ(cloud)、業界・ビジネス(biz)**。
- 技術や潮流を押さえて、提案力・市場価値を上げたい。

## データの置き場所と役割分担
- `inbox/feeds.json`:**GitHub Actions**(.github/workflows/fetch.yml)が毎日 5:17 と 17:17 に情報源のRSSを取得して貯める受信箱。Claude は書き換えない。
- `data/index.json`:号の一覧(新しい順)/`data/editions/YYYY-MM-DD.json`:1号分/`data/terms.json`:IT用語集
- `data/status/fetch.json`(Actions が書く)・`data/status/build.json`(このタスクが最後に書く):アプリの「最終更新」表示に使う
- 計算で決まること(点数の合計、重要度、必読の選定、日付、id、index の更新、古い号の削除)は **scripts/build_edition.py が行う**。Claude は JSON の数値や日付を手で計算しない。

## (A) 号の作成
1. 候補を出す:`python3 scripts/prepare.py > /tmp/candidates.json`
   - 前号より後に取得された、まだ載せていない記事が `candidates` に入る。`recent_keywords` は直近3号のキーワード。
   - 受信箱が古いときは自動で直接取得を試みる。候補が0件なら号は作らず (B) へ進み、(C) で `--note "新しい記事がありませんでした"` を付ける。
2. 記事を選ぶ(合計 最大45件):
   - ニュース(kind=news)最大30件:ITmedia NEWS・AI+・@IT・日経クロステック・Publickey から。
   - 技術記事(kind=tech)最大15件:Qiita・Zenn・はてなブックマーク・DevelopersIO から、学びや話題性のあるもの(はてブ数 `hatena` が多いものを優先)。DevelopersIO は広く役立つもの(主要サービスの新機能の解説など)に絞る。
   - 除外:セミナー・イベント告知、製品の宣伝だけの記事、ITと無関係の記事、個人の日記的な記事。
   - 同じ話題を複数の媒体が報じていたら1件にまとめ、代表の1本を残して、他の媒体名を `also` に入れる。
3. 下書き `/tmp/draft.json` を書く(全て日本語。要約は自分の言葉で書き、記事の文章を写さない。情報源にない事実を足さない。不確かなら控えめに):
   ```json
   {"brief": ["今号の全体像を3文(各60字以内)。個別の記事ではなく流れを書く"],
    "keywords": [{"k": "生成AI", "n": 8}],
    "sources": [{"name": "情報源名", "ok": true}],
    "weekly": {"title": "今週の5大ニュース", "top": ["5つ"], "techs": ["注目技術3つ"], "next": ["来週の予定・注意(分かるものだけ)"]},
    "items": [
     {"url": "候補のURLそのまま", "title": "記事タイトル(そのまま)", "source": "候補の source", "kind": "news|tech", "date": "候補の date",
      "hatena": 候補に hatena があればその数,
      "also": ["同じ話題を報じた他の媒体名"],
      "fields": ["ai","cloud","dev","sec","biz","career" から1〜2個],
      "impact": 0-40,
      "summary": "何が起きたか・何が書かれているか 2〜3文",
      "point": "背景・なぜ重要か 1〜2文",
      "se": "SEとしての視点(impact 20以上の記事は必ず。仕事・提案・学習で何をすべきか 1〜2文)",
      "terms": ["理解に必要な専門用語 2〜4個(用語集にあれば term の値そのまま)"],
      "keywords": ["この記事のキーワード 1〜3個(下の keywords と同じ表記)"]}]}
   ```
   - sources は prepare.py の出力の `sources`(name と ok)をそのまま使う。
   - fields:ai=AI・データ、cloud=クラウド・インフラ、dev=開発(言語・ツール・手法)、sec=セキュリティ、biz=業界・ビジネス・製品・制度、career=キャリア・働き方・組織
   - **impact(仕事への影響 0〜40)だけは Claude が判断する**:主要なクラウド・言語・OS・フレームワーク・業務パッケージの大型更新、サポート終了(EOL)、料金や規約の変更、法律・制度・ガイドライン、広く使われる製品の緊急の脆弱性、大手IT企業の戦略的な動き ほど高い。目安:30〜40=多くのSEの仕事に直接響く、20〜29=関係する人は多い、10〜19=知っておくと役立つ、0〜9=話題・読み物。
   - それ以外の点(複数メディア=also の数、反響=はてブ数、継続中=recent_keywords との一致、関心分野=ai・cloud・biz)はスクリプトが付ける。そのため `also`・`keywords` は正確に書く。
   - keywords(号全体):上位15個と登場した記事数。表記は号をまたいで揃える(例:「生成AI」「AWS」「Kubernetes」「Copilot」)。`recent_keywords` にある表記を優先して使う。
   - weekly は**土曜日の号だけ**。直近の号(火・木)の内容もふまえる。
4. 組み立てる:`python3 scripts/build_edition.py /tmp/draft.json`
   - 必読に選ばれた記事に se がないと止まるので、書き足して再実行する。
   - 出力された必読のタイトルが妥当か確認する(明らかにおかしければ impact を見直して再実行してよい)。

## (B) 用語の追加(1回あたり10〜12語)
1. `data/terms.json` の term・aliases・en を全て集め、重複を避ける。
2. 追加する用語:まず今号の terms・keywords に出てきたが用語集にないもの(最大6語)。残りは下の候補リストの先頭から、まだないものを順に。
   候補リスト:Transformer、マルチモーダル、拡散モデル、エンベディング、ガードレール、LLMOps、MLOps、推論(インファレンス)、量子化、蒸留、SLM、AI規制(EU AI法)、データレイク、データウェアハウス、ETL、データメッシュ、BI、VPC、IAM、マネージドサービス、リージョンとアベイラビリティゾーン、オブジェクトストレージ、オートスケーリング、ロードバランサ、CDN、DR(災害対策)、RPOとRTO、エッジコンピューティング、サービスメッシュ、GitOps、プラットフォームエンジニアリング、eBPF、WebAssembly、Rust、Go、Python、JavaのLTS、React、Next.js、GraphQL、gRPC、イベント駆動アーキテクチャ、ドメイン駆動設計、テスト自動化、TDD、コードレビュー、リファクタリング、静的解析、フィーチャーフラグ、モノレポ、AIコーディングアシスタント、セマンティックバージョニング、RDBとNoSQL、トランザクション、キャッシュ、CAP定理、EDR、SOC、WAF、脆弱性診断、CVEとCVSS、多要素認証、DLP、CASB、SIEM、プロンプトインジェクション、PoC、RFP、請負契約と準委任契約、SLA、TCO、ROI、BPR、RPA、ERP、CRM、ガバメントクラウド、デジタル庁、電子帳簿保存法、EOL(サポート終了)、スクラム、プロダクトマネージャー、テックリード、ITアーキテクト、ITストラテジスト、応用情報技術者試験、AWS認定、OKR、1on1、ファンクションポイント法、ドキュメンテーション
3. 各用語の形(日本語、初心者が仕組みまで理解できるように。正確さを最優先し、確かでない内容は書かない):
   ```json
   {"id": "英小文字・数字・ハイフンのスラッグ", "term": "正式名", "en": "英語表記", "aliases": ["略称・別名"],
    "cat": "ai|cloud|dev|sec|biz|career のどれか",
    "one": "一言で40〜60字", "role": "役割(何のためにあるか)1〜2文", "how": "仕組み2〜3文",
    "example": "具体例・どこで使われるか1〜2文(今号の記事に関係すればそれに触れる)", "work": "SEの仕事でのポイント1〜2文",
    "related": ["関連用語2〜4個"], "added": "YYYY-MM-DD"}
   ```
4. `data/terms.json` の配列の末尾に追加する。

## (C) 確認とpush
1. `python3 scripts/validate.py` を実行し、OK になるまで直す。
2. `python3 scripts/status.py`(号を作らなかったときは `--note "理由"` を付ける)。
3. `git add data && git commit -m "<日付>号と用語を追加"`、`git pull --rebase origin main`(Actions の更新と重なったとき用)、`git push origin main`。
4. 最後に、記事の件数(ニュース・技術記事)、必読のタイトル、追加した用語の一覧、読めなかった情報源(prepare.py の sources で ok:false のもの)を4〜5行で報告する。
