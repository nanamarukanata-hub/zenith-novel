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
