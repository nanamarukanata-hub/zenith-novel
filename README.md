# ZENITH Novel

日本語の小説とゲームシナリオを、設計・執筆・改稿・検査するプラグイン。Claude Code、Codex、Hermes Agent に、このリポジトリから直接導入できる。

- **単体で動く。** 他のプラグイン、pip、APIキーは不要。本文は、導入先のAIが書く。
- **小説**：文庫向けの長編、短編、連載の続き、二次創作、群像、戦闘。
- **ゲームシナリオ**：台詞枠と選択肢のある台本、キャラクターストーリー、ボイス台詞、アイテム文。
- **検査**：視点人物が知らない秘密の漏れ、行動の順、分岐の行き止まり、合流での食い違い、伏線の返し忘れを、手元のPythonだけで調べる。
- **キャラ索引（ZENITH Engine）**：キャラ作品向けの内蔵構成要素。原作キャラの台詞索引を検索し、声の実測と出所つきサンプルで再現に根拠を付ける。サービスは手元で起動する任意のローカル連携で、索引は各自の資料から手元で作る。

*English: a Japanese-first writing plugin for novels and character-driven game scenarios. Your host agent writes; the plugin supplies craft guides and offline checkers for viewpoint, secrets, branching scripts and long-running plot threads. No API key or extra install.*

## 導入

**Claude Code**

```
/plugin install zenith-novel --marketplace nanamarukanata-hub/zenith-novel
```

古い版では `/plugin marketplace add nanamarukanata-hub/zenith-novel` の後に `/plugin install zenith-novel@zenith-novel`。

**Codex**

```sh
codex plugin marketplace add nanamarukanata-hub/zenith-novel
codex plugin add zenith-novel@zenith-novel
```

**Hermes Agent**

```sh
hermes skills install nanamarukanata-hub/zenith-novel/skills/zenith-novel
```

**その他**：[Agent Skills](https://agentskills.io) に対応した環境なら、`skills/zenith-novel/` フォルダをスキル置き場へ複製する。

## 使い方

普通に頼めばよい。

> 廃業寸前の温泉旅館を継いだ、元・税務署員の長編。冒頭を2,000字で。
>
> この新キャラクターの初登場イベントを、台詞枠40個、結末2つの台本に。
>
> 第7話の続き。来栖の秘密は、まだ読者にも伏せて。
>
> この章を講評して。直すなら効く順に3つ。

同じ場面を小説と分岐台本の両方で書いた見本が [`examples/four-minutes`](examples/four-minutes/) にある。

## 収録しているもの

| 資料 | 内容 |
|---|---|
| 場面と文章 | 書く手順、語りと視点、会話、群像、戦闘、改稿 |
| 本と連載 | 1冊の構成、章の引き、思い込みと変化、敵役、約束の台帳、連載の1話、短編 |
| ジャンル | 謎解き、恋愛、怪異、サスペンス、異能・異世界、喜劇、日常・お仕事 |
| ゲームシナリオ | 台詞枠、演出、選択肢、人物の見せ方、長く続く謎、ボイス、アイテム文 |
| 整合性と講評 | 原作・連載・分岐の切り分け、秘密の管理、初読の読み方、比較の方法 |
| キャラ索引 | ZENITH Engine：索引の作り方、検索の格、声の再現の根拠付け |
| 長い仕事の回し方 | 7層ハーネスの執筆版：分業（統括／書く係／確かめる係）、作業ファイルと作業票、トークンの設計、完了の示し方 |
| ノート基盤との連携 | Obsidian：原作シートと台帳の置き方、リンクでの知識状態と分岐の管理、GBrain 連携の考え方 |

AIは、依頼に合うものだけを読む。

## 検査の道具

AIが必要に応じて使う。自分で動かす場合はPython 3.10以上。通信はしない。

```sh
Z=skills/zenith-novel/scripts/zenith.py
python3 $Z lint draft.txt --person third           # 人称、字数、禁止語、文体の癖（行番号と直し方つき）
python3 $Z init scene.json                         # 場面設定のひな形
python3 $Z plan scene.json --format prompt         # 視点人物に許された情報だけの執筆指示書
python3 $Z inspect scene.json draft.txt            # 秘密、行動順、分量
python3 $Z script check scene.json script.json     # 分岐、話者、秘密、台詞枠の字数、合流
python3 $Z script render script.json --format csv  # 収録・翻訳用の表
python3 $Z threads threads.json                    # 伏線と約束の返し忘れ
```

`python3 -m pip install .` を行うと、同じものを `zenith-novel` コマンドとして使える。

## NotebookLM単体版（1.7.0）

[ZENITH-Novel-NotebookLM.md](notebooklm/ZENITH-Novel-NotebookLM.md) をソースに追加するだけで、Python・Javaなしの執筆手順を利用できる。作品資料は権利を持つもののみ別ソースとして追加し、対象時点に不要なものは選択しない。必要に応じ、ファイル内のカスタム指示をチャット設定へ貼る。機械検査・自動索引・自動SAVEは通常版の機能で、NotebookLMでは実行されない。創作回答が拒否される場合があり、実機の文章品質・速度・トークン消費は未測定。

通常版は `plan scene.json --format prompt --compact` で、省サイズの行形式を任意選択できる。旧形式より大きくなる場合は旧形式へ戻す。事実・知識・出典・順序・制約を削らない。実トークンの削減を保証するものではない。

## ZENITH Recall（日本語RP用）

```sh
python3 $Z recall scene.json --query "港 救難" --controlled sui --budget 16000
python3 $Z ingest character.json
```

既存の正典・知識解決を使い、必須事実・場面制約を保ったうえで、関連語に一致する任意事実だけを予算内に選ぶ。通常の plan は変更しない。文字列一致のため意味検索ではなく、予算はUTF-8バイト数。未選択の情報は未確認として扱い、必要なら required を追加する。V2/V3のJSONカードは未承認候補としてのみ取り込み、拡張コード・システムプロンプトは実行しない。

日本語小説・RPの作法は [ZENITH JP / RP](skills/zenith-novel/references/zenith-jp-rp.md)。NotebookLMでも手動版を利用できる。

## ZENITH 統合ツール（オフライン）

```sh
python3 $Z chronicle ledger.json
python3 $Z knowledge anilist metadata.json
python3 $Z script import story.twee --format twee
python3 $Z measure manifest.json
python3 $Z recall scene.json --query "灯台修理" --related
```

長期イベントの状態監査、メタデータ候補化、静的台本の変換、同条件の機械比較、日本語の任意の文字bigram想起。使用法・制約は [ZENITH suite](skills/zenith-novel/references/zenith-suite.md)。外部サービス接続・モデル自動起動・外部脚本の完全互換ではない。

## ZENITH Connect（任意）

```sh
python3 $Z source-search anilist "竹取物語" --public
python3 $Z recall scene.json --query "灯台" --vector --history turns.json
python3 $Z mcp-search --base-url http://127.0.0.1:8080 --send
python3 $Z model --base-url http://127.0.0.1:1234 --model local-model prompt.txt
python3 $Z model-pair --base-url http://127.0.0.1:1234 --model local-model a.prompt b.prompt --send
```

公開検索は4つの固定公式エンドポイントに短い検索語だけを送る。通常はプレビュー。MCP・モデルはループバック限定で `--send` を指定した場合のみ通信し、サーバーが外部に転送しないことは利用者が確認する。MCPは2026-07-28版のstateless JSON応答と明示read-only宣言のあるツールのみ。実モデル比較は未測定。記憶は承認済みの事実枠を参照し、内容は既存正典の現在の値から解決する。疎ベクトルは文字bigramであり意味埋め込みではない。

## ZENITH Engine（キャラ索引）

1.5.1: 作品・場面で声集計の範囲を統一し、検索の上位件数だけを保持。通信は既定のローカル接続に限定し、JavaのCIを追加。詳しくはCHANGELOGを参照。

キャラ作品向けの内蔵構成要素。Spring Boot のローカルサービス（[`services/zenith-engine`](services/zenith-engine/)）が、利用者の手元の台詞コーパスから話者帰属つきのキャラ索引を作り、プラグインの `engine` コマンドから検索と声サンプルの取得ができる。

```sh
cd services/zenith-engine && mvn spring-boot:run   # JDK 17以上とMavenが要る。任意の連携
python3 $Z engine status                            # 稼働と索引の規模
python3 $Z engine characters                        # キャラ一覧（複数作品にまたがる同一キャラは1件）
python3 $Z engine search 灯台 --character minato    # 台詞の検索（--web で RustXNG の結果を別枠に）
python3 $Z engine voice minato                      # 声の実測プロファイルと出所つきサンプル
```

- 索引の単位は人物。続編や別媒体で名前が変わっても、正規IDで束ねて管理する。
- 再現の根拠は索引から取得した台詞だけに置く。外部検索（RustXNG）の結果は参考として別枠に分け、サンプルに無い台詞は推測と記す。作法は [`references/zenith-engine.md`](skills/zenith-novel/references/zenith-engine.md)。
- このリポジトリに原作データは入っていない。収録見本は全て架空で、索引は各自が手元で構築する。
- サービスが起動していなくても、執筆と検査の機能は全部動く。Java 側のソースは JDK の無い環境で作成したためコンパイル未検証で、初回起動は手元の JDK で確かめてほしい。

## 実測

同じモデルに同じ依頼を出し、プラグインあり・なしの稿を、書き手を伏せて順番を入れ替えながら2回ずつ比べた（1課題1組、Claude Code）。

| | 結果 |
|---|---|
| 13課題（冒頭、群像、戦闘、謎解き、恋愛、怪異、サスペンス、異能、喜劇、連載、二次創作の秘密、改稿、分岐台本） | 12勝・1分・0敗 |
| 人称・分量・禁止語の違反 | あり 0／13、なし 1／13（人称の取り違え） |
| Hermes Agent 0.19 の安全検査 | safe |
| 自動テスト | 92件合格 |

読むうえでの注意：

- 判定者もAIで、技法資料はこの課題の一部を見ながら直した。示せるのは「なしより良い」までで、商業出版の水準を証明するものではない。
- 開発中の旧版との比較は、15組で8勝3敗4分だった。ジャンル別の資料だけに限ると5勝3敗2分で、差は小さい。
- 判定の理由は [`evals/results/1.0.0.json`](evals/results/1.0.0.json) にある。

## できないこと

- 単独でAIを呼び出して本文を生成することはない。文章の質は、導入先のモデルにも左右される。
- 秘密の検査は、登録した語の一致で見る。言い換えた漏れは、読んで確かめる。
- 検査の合格は、面白さの証明ではない。

## 開発

```sh
python3 -m unittest discover -s tests   # PyYAML があれば全件
python3 evals/run.py --out /tmp/zenith-eval   # 自分のClaudeの利用枠を使う
```

設計と判断の理由は [`docs/DESIGN.md`](docs/DESIGN.md)、変更点は [`CHANGELOG.md`](CHANGELOG.md)。

MIT License。[ZEYIN Novel engine](https://github.com/nanamarukanata-hub/zeyin-agent/releases/tag/zeyin-novel-v1.0.0) を引き継いだもの。
