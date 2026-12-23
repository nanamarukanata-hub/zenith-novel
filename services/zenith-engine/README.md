# ZENITH Engine — chara-index server

ZENITH Novel に内蔵された構成要素「ZENITH Engine」のサーバー側。Spring Boot 3.3 / Java 17 のローカルサービスで、利用者が手元で用意した台詞コーパスからキャラ索引を構築し、検索 API と声サンプル取得 API を提供する。作法（索引の作り方、検索の格、再現の根拠付け）はプラグイン側の `skills/zenith-novel/references/zenith-engine.md` が正本で、ここはサーバーの運用だけを書く。

接続はプラグインの `engine` コマンド（`zenith.py engine status` など）が担う。サービスが起動していなくても、プラグインの執筆・検査の機能は従来どおり動く（任意のローカル連携）。

## 起動

```sh
mvn spring-boot:run          # 開発時
mvn package -DskipTests      # jar を作る場合
java -jar target/zenith-engine-chara-index-1.4.0.jar
```

既定の待ち受けは 127.0.0.1:18081。コーパスは `./corpus` の `*.jsonl`。収録の `corpus/demo.jsonl` は全て架空の見本で、差し替えて使う。実在作品のデータはこのリポジトリに入れない。

## 設定（環境変数）

| 変数 | 既定 | 意味 |
|---|---|---|
| `ZENITH_ENGINE_PORT` | `18081` | 待ち受けポート |
| `ZENITH_ENGINE_CORPUS` | `./corpus` | コーパスのフォルダ |
| `RUSTXNG_URL` | `http://127.0.0.1:29483` | RustXNG（利用者のローカル検索基盤）の接続先 |
| `RUSTXNG_ENABLED` | `true` | 外部検索の併記を使うか |

RustXNG へは SearXNG 互換の `GET /search?q=...&format=json` で問い合わせる。落ちていても索引検索は動き、外部分だけ空になる。

## API

| メソッドとパス | 内容 |
|---|---|
| `GET /api/health` | 稼働、キャラ数、台詞数、読み飛ばした行数、RustXNG の接続先 |
| `GET /api/characters` | キャラ一覧（正規ID、作品ごとの表示名、登場作品、台詞数） |
| `GET /api/characters/{characterId}/voice?work=&scene=&limit=` | 作品・場面条件に一致する実測プロファイルとサンプル |
| `GET /api/search?q=&character=&work=&scene=&limit=&web=` | 台詞検索。`web=true` で RustXNG の結果を別枠に |

## 構成

| パッケージ | 役割 |
|---|---|
| `zenith.engine.chara` | 起動クラス |
| `config` | 設定（`chara.*`） |
| `model` | 索引の行と API の応答の型 |
| `corpus` | JSONL の読み込みと、characterId で束ねた索引・検索・声プロファイル |
| `search` | RustXNG クライアント（失敗しても空を返す） |
| `web` | REST コントローラ（`/api/health`、`/api/characters`、`/api/search`） |

検証：GitHub ActionsはJava 17で `mvn -B verify` を実行する。初回の起動は `mvn spring-boot:run` で確認すること。設計の判断は [`DESIGN.md`](DESIGN.md)。
