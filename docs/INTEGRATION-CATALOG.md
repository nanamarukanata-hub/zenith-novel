# ZENITH integration inventory

Scope: candidates from the Japanese fiction / RP / canon research. A reference is not an installed dependency. Only the audit checklist is adapted from text with a confirmed license; other changes are independent implementations using existing ZENITH APIs. No models, copyrighted corpora, proprietary applications or executable third-party extensions are bundled. Names below are provenance, not runtime routing instructions.

## Implemented or existing equivalent

| Candidate | ZENITH disposition |
|---|---|
| [novel2agent-jp](https://github.com/kgmkm/novel2agent-jp) | MIT confirmed; existing scene validator + new Recall, avoid TOML/JSON parallel truth |
| [light-novel-skill](https://github.com/SilentMalachite/light-novel-skill) | Apache-2.0 confirmed; independent JP rubric; avoid mandatory ratios, duplicate files |
| [fiction-prose-jp](https://github.com/MetamoL/fiction-prose-jp) | license not retrieved; existing prose checker and independent JP guidance, no copying |
| [story-skills](https://github.com/danjdewhurst/story-skills) | MIT confirmed; existing scene/threads equivalent in part; explicit state transition checker implemented; free-text inference pending |
| [novel-hint](https://github.com/chianglianglin/novel-hint) | MIT confirmed; seven-category audit adapted; notice retained |
| [SillyTavern](https://github.com/SillyTavern/SillyTavern), World Info, Chat Vectorization | independent keyword recall; optional character bigram retrieval added; semantic vectors pending |
| [RisuAI](https://github.com/kwaroran/RisuAI) | independent recall and user-controlled RP; long-term summarization pending |
| [Character Card V3](https://github.com/kwaroran/character-card-spec-v3) | data-only JSON V3 import, no executable extensions |
| CharacterVault, Silly Tavern Explorer | existing data-only ingest; no GUI replacement |
| [Yarn Spinner](https://github.com/YarnSpinnerTool), [Ink](https://github.com/inkle/ink), Twine, Ren'Py | existing branch checker; four restricted static format adapters added; full compatibility pending |

## Further review (not integrated)

| Areas | Candidates |
|---|---|
| JP writing | [novel-pipeline](https://github.com/yama-kiyo/novel-pipeline), [ja-writing-tools](https://github.com/finelagusaz/ja-writing-tools), [japanese-proofreading](https://github.com/gishohaku/japanese-proofreading), [general-novel-style-ja](https://github.com/io-monad/textlint-rule-general-novel-style-ja), [story-long-write](https://agent-skills.jp/skill/story-long-write), [novel-ai-assistant](https://marketplace.visualstudio.com/items?itemName=nonahisa.novel-ai-assistant), [Novel Studio](https://github.com/yamasoo/novel-studio) |
| Writing pipeline | [Storywright](https://github.com/AdrianMastronardi/storywright), [Fictionist Skill](https://github.com/mou-fang/fictionist-skill), [Creative Writing Skills](https://github.com/haowjy/creative-writing-skills) (Apache-2.0 confirmed), [Calliope](https://github.com/Calliope-Editor/writing-skills), [InkOS](https://github.com/Narcooo/inkos), [novel-writing](https://github.com/wgwtest/novel-writing) |
| RP systems | [RPG-Diary](https://github.com/tavern-rpg-suite/RPG-Diary), [NarrativeConversation](https://github.com/gpsnmeajp/NarrativeConversation), AIのべりすと, NovelAI, AI Dungeon |
| Evaluation / models | [Japanese-RP-Bench](https://github.com/Aratako/Japanese-RP-Bench), [Shisa JP RP Bench](https://github.com/shisa-ai/shisa-jp-rp-bench), [Local Novel LLM Project](https://huggingface.co/Local-Novel-LLM-project), Aratako Japanese Role-playing Models (Qwen3-8B-RP, Amaterasu-123B), PersonaCast-JA, [Japanese LLM Roleplay Benchmark](https://github.com/oshizo/japanese-llm-roleplay-benchmark) |
| Source adapters | [MediaWiki MCP](https://github.com/ProfessionalWiki/MediaWiki-MCP-Server), [Fandom Wiki MCP](https://github.com/dotnetrule/mcp-fandomwiki), [AniList MCP](https://github.com/yuna0x0/anilist-mcp), [Bangumi MCP](https://github.com/etherwindy/Bangumi-MCP), [BangumiMCP](https://github.com/Ukenn2112/BangumiMCP), VNDB MCP, [mcp-waifu](https://github.com/zhoukuncheng/mcp-waifu) |
| Knowledge lookup | MADB, ピクシブ百科事典, アニヲタWiki, ニコニコ大百科, WIKIWIKI, Fandom, wiki.gg, AniList, VNDB, Bangumi, なろうデベロッパー, あにむめも |
| Game sources | [game-text-data](https://github.com/caca2331/game-text-data), [hoyo-story-extractor](https://github.com/3aKHP/hoyo-story-extractor), [hakushin-py](https://github.com/seriaati/hakushin-py), [HomDGCat](https://github.com/Quaternijkon/HomDGCat) — authorized user-owned sources only; no data bundled |
| Search | [Japanese-RAG](https://github.com/xubujie/Japanese-RAG), [LightRAG](https://github.com/HKUDS/LightRAG), [RAG with Sudachi](https://github.com/Beginnersguide138/rag-with-sudachi) |

Next gate: confirm licenses for actual files, compare with existing functions, implement only tested increments; do not claim full compatibility. Services and models remain optional connections; no provider is required. For NotebookLM use source instructions only, not code execution.

## Initial measurement

Synthetic starter scene plus 1,000 optional facts, query matching one. Full compact scene 216,488 UTF-8 bytes; Recall 3,407 bytes (3 facts, including both required). Median of 9 alternated calls: full 37.66 ms, Recall 36.32 ms in this environment. Different information coverage, not lossless compression; no claim of model token savings or writing quality. Five new tests passed. Full existing test suite and live host recognition pending.

## Second implementation batch

- Chronicle: the structured cross-chapter state checks cover the state-audit aspects of Story Skills, Storywright, Fictionist Skill and RPG-Diary. It does not replace authored canon, nor infer states from prose.
- Knowledge: 15 provider categories, authorized local JSON only. AniList GraphQL media, list envelopes and MediaWiki search entries have explicit parsing; other providers use the documented normalized metadata shape. No live MCP/API connection is implemented.
- Branch: basic static subsets of Twee, Yarn, Ink and Ren'Py convert to the existing native graph checker. Dynamic constructs are refused.
- Measure: paired mechanical constraints on supplied outputs; not a reimplementation of the named RP research benchmarks, and no inference execution.
- Japanese search: opt-in NFKC and character bigram ranking, not morphological search or vector RAG.
- Windows CI failure in prior PR was caused by a missing UTF-8 test fixture encoding. Fixed. New local tests 15/15. Full CI pending.

## Third batch: connectivity and memory

- Four public metadata adapters (AniList, Bangumi, Narou, Japanese Wikipedia) with explicit opt-in. Official documentation: https://docs.anilist.co/guide/graphql/ ; https://bangumi.github.io/api/ ; https://dev.syosetu.com/man/api/ ; https://www.mediawiki.org/wiki/API:Search . All four response formats tested with fixtures; live requests from this environment returned URLError. No API access claim.
- Local MCP 2026-07-28 stateless JSON-only, read-only annotated tools; https://modelcontextprotocol.io/specification/2026-07-28/changelog . Stub protocol checks only. Legacy MCP, SSE and stdio pending.
- Optional local OpenAI-compatible model and paired generation with same model and output limit, HTTP loopback tested with stub. No actual model server on tested ports. Codex CLI evaluation attempted but failed before inference on read-only state DB. No real-model ranking.
- Approved-turn fact-slot memory and optional sparse Japanese bigram cosine ranking; not semantic embeddings, not a full external RAG runtime. Existing required facts and visibility gates preserved.
- Prior CI for second batch: 5/5 jobs, 114 Python tests across matrix. Third batch local tests: 24/24 (15 prior + 9 new). Full CI pending.
- All listed SS/S/A candidates are tracked. Their specific proprietary interfaces, model weights, licensed corpora, full API compatibility, full script interpreter and research benchmarks are not copied or asserted integrated.
