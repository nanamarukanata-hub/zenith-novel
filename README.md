# ZENITH Novel

ZENITH Novel は、[**ZENITH Engine**](https://github.com/nanamarukanata-hub/zenith-engine) へ移った。小説を書く機能は、全部そちらにある。このリポジトリに残っているのは、案内だけ。

*English: ZENITH Novel has moved to [ZENITH Engine](https://github.com/nanamarukanata-hub/zenith-engine). This repository only points there.*

## 乗り換え

| 使っている物 | すること |
|---|---|
| Claude Code | `/plugin marketplace update zenith-novel` → `/plugin install zenith-engine@zenith-novel` の後、開き直す |
| Codex | `codex plugin marketplace upgrade zenith-novel` → `codex plugin add zenith-engine@zenith-novel` |
| Hermes Agent | `hermes plugins install nanamarukanata-hub/zenith-engine` → `hermes plugins enable zenith-engine` |
| そのほか | [ZENITH Engine の導入](https://github.com/nanamarukanata-hub/zenith-engine#導入) |

1.x で作った `scene`・`threads`・`chronicle`・`turns` は、`zenith migrate` で作品フォルダへ移せる。

古い版は、[コミット `69782d5`](https://github.com/nanamarukanata-hub/zenith-novel/tree/69782d5)（1.7.0）で見られる。

MIT License。
