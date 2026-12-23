# ZENITH Novel

Standalone preview 0.1.0 of the publicly released ZEYIN Novel engine (upstream tag `zeyin-novel-v1.0.0`, commit `b54ad0c1e2360eca2204c127e517720e3b0e03be`). This is a new port of the public source, not a recovery of the earlier unpublished ZIP. Original MIT copyright notices are preserved.

Python 3.10+; no AI API calls are made. From the repository directory:

```sh
python -m zenith_novel init scene.json
python -m zenith_novel plan scene.json --format prompt
python -m zenith_novel inspect scene.json draft.txt
python -m zenith_novel bundle integrations
python -m unittest discover -s tests -v
```

For the `zenith-novel` command, install with `python -m pip install .`; for binding optional local YAML manifests use `python -m pip install '.[bind]'`. Host bundles are generated for Claude Code, Codex, Gemini, OpenClaw and Hermes; live recognition by those applications has not been verified. No host is automatically installed.

Features: source/edition/branch-specific scene planning, POV and character knowledge boundaries, action and stock checks, manuscript review, blind comparison packaging, data-only import, read-only engine binding, and generated host skills. The prompt renderer preserves all validated evidence and fails on budget overflow; original Z7 compression and public RustXNG execution are not included. Search only previews terms. Private settings, credentials and manuscripts are not included. Literary quality and blind preference wins have not been measured.

45 tests passed in the standalone port; the public-search test was replaced with an explicit unavailable-path test. The original source is [here](https://github.com/nanamarukanata-hub/zeyin-agent/releases/tag/zeyin-novel-v1.0.0).
