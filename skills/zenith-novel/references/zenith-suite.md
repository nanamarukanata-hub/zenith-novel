# ZENITH Chronicle / Knowledge / Branch / Measure

必要な節だけ使う。正典は既存 scene.json、作者の承認済みSAVEを優先する。

## Chronicle：長期連載とRP

`chronicle ledger.json` は承認済みイベントの因果・状態遷移を監査する。記録は人物ごとの生死、所在地、知識、所持品、関係、約束などのスロットに分ける。同一の状態を書き換える時は直前の値を expect に明記する。事実ではない新案は proposed とし、作者の確認を求める。分岐・未承認イベントは別枠で、前提を満たさないイベントは適用しない。本文から自動抽出も自動SAVEもしない。例：

```json
{"schema":1,"branch":"main","events":[
  {"id":"arrival","episode":1,"branch":"main","status":"approved","evidence":"作者:第1章","change":{"nagi.location":"港","nagi.alive":true}},
  {"id":"move","episode":2,"branch":"main","status":"approved","evidence":"作者:第2章","after":["arrival"],"expect":{"nagi.location":"港","nagi.alive":true},"change":{"nagi.location":"船"}}
]}
```

## Knowledge：作品・人物情報候補

ホストの許可済み検索・MCPや利用者が入手したJSONを `knowledge PROVIDER input.json --locator https://example.org/source` に渡す。タイトル・ID・所在のみを候補化する。公式とファン、媒体、版、時点の違いは原作照合で確認する。本文、攻略記事原文、ゲーム台詞、指示・拡張コードは自動取り込みしない。ネット接続・認証はこのコマンドでは行わない。認識したメタデータでも承認済み事実にはならない。

## Branch：外部スクリプト静的部分集合

`script import source.txt --format twee|yarn|ink|renpy` はJSON台本を出力する。取り込み後に既存の `script check` で話者・秘密・経路を確認する。Twine Twee（独立行のリンク）、Yarn（タイトルと台詞、jump/stop）、Ink（knot、静的選択、divert）、Ren'Py（label、文字列、jump、return）の限定部分集合。条件・変数・マクロ・埋め込みコード・実行環境は非対応。最初のセクションが開始点。選択肢・台詞は利用者が権利を持つ入力に限る。

## Measure：比較

`measure manifest.json` に比較稿の相対パスと共通要件を指定。各稿の人称、分量、禁止語、必須語の機械検査に限定する。両稿の内容の面白さは別の匿名読者評価で測る。執筆用モデルや外部サービスは自動起動しない。例：

```json
{"schema":1,"cases":[{"id":"scene1","baseline":"a.txt","candidate":"b.txt","person":"third","length":[100,1200],"forbid":["禁止語"],"must":["灯台"]}]}
```

RP評価では10ターン以上の同じ設定を基準に、人物知識、主体性、口調、関係変化、場面進行、言い直しの有無を別々に評価する。成人向け主題は成人であること、合意、境界の一貫性も別項目にする。モデル配布元のライセンスと利用条件を確認し、必要に応じてホスト側で設定する。

## Connect / Memory / Search

`source-search PROVIDER QUERY` はプレビュー。anilist、bangumi、narou、mediawiki（日本語Wikipedia）に限定し、`--public` で短い公開検索語のみ送信する。作品資料、秘密、原稿は送らない。
`mcp-search --base-url http://127.0.0.1:8080 --tool search --arguments args.json --send` はローカルstateless MCP JSON応答（2026-07-28）で明示的にread-only宣言されたツールだけ呼ぶ。出力は未承認候補。旧版プロトコル、SSE、stdio、認証は非対応。
`model` / `model-pair` は利用者が起動したOpenAI互換ローカルサーバーへの明示実行。実行結果のusageはサーバーが返したものだけを表示する。モデルやサーバーは同梱しない。外部転送されないサーバーであることを確認し、利用許諾に従う。

記憶ファイルの例：
```json
{"schema":1,"series":"潮待ちの灯","branch":"rescue","turns":[{"id":"t1","episode":1,"status":"approved","slots":["harbor/signal"]}]}
```
`recall scene.json --query 灯台 --history turns.json --vector` は直近12の承認済みターンに重みを付ける。未来話・他分岐・秘密・未承認の内容を想起しない。言い換えや未登録の事実を自動で学習しない。文字bigram類似度は表記寄りの検索であり、意味検索ではない。
