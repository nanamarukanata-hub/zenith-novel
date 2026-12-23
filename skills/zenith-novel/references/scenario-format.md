# 台本ファイル（script.json）

分岐、秘密、字数を機械で確かめ、読み合わせ用のMarkdownと、収録・翻訳用のCSVを出すための形。人が読むだけなら、JSONにせず普通の台本で渡してよい。

```json
{
  "schema": 1,
  "title": "四分遅れ",
  "start": "shop",
  "box_limit": 60,
  "nodes": [
    {
      "id": "shop",
      "place": "時計店、閉店後",
      "lines": [
        {"stage": "看板の灯だけが消えている。扉は開いている。"},
        {"who": "haru", "text": "四分遅刻。", "voice": "手元を見たまま。責めていない", "face": "伏し目"},
        {"text": "壁の時計は、どれも同じ時刻を指していない。"}
      ],
      "choices": [
        {"text": "時計を渡す", "next": "repair", "set": ["gave_watch"],
         "reply": [{"who": "haru", "text": "……重いね、これ。"}]},
        {"text": "遅れた理由を話す", "next": "repair",
         "reply": [{"who": "haru", "text": "理由は聞いてない。時計を出して。"}]}
      ]
    },
    {"id": "repair", "lines": [{"who": "haru", "text": "止まってたのは、たぶん時計じゃないよ。"}], "end": "修理の依頼"}
  ]
}
```

| 項目 | 意味 |
|---|---|
| `nodes[].id` | 場面のID。英数字と `_ . -`、48字まで |
| `lines[]` | `who` と `text` で台詞、`text` だけで地の文の枠、`stage` だけで演出の行 |
| `voice`、`face`、`stage` | 台詞に添える指示。任意 |
| `set`／`assumes` | 場面に付ける。`set` はその場面を通ると立つ印、`assumes` はその場面に着く全員が持っているはずの印。どちらも任意 |
| `choices[]` | `text`、行き先 `next`。直後の反応 `reply`、立てる印 `set`、出現条件 `needs` は任意 |
| `next`／`end` | 選択肢がない場面は、行き先か結末名のどちらか1つ |
| `box_limit` | 1枠の上限字数。省くと60 |

`who` は scene.json の `cast` のIDと一致させる。プレイヤーが話すなら `cast` に入れる。

## 検査の読み方

`script check` は次を `errors` にする。

- `unknown_speaker`、`unknown_target`、`unreachable`、`no_ending`：話者、行き先、到達、結末の誤り
- `path_missing`：`assumes` の印を持たずに着く道がある。その道を `path` に示す
- `stuck`：条件を満たす選択肢が1つもない状態で着く道がある。その道を `path` に示す
- `never_offered`：印は立つが、その場面へ着く前に立つ道がない
- `flag_never_set`：どこでも立たない印を条件にしている
- `sealed_literal`：視点人物にまだ伏せている語が出ている
- `speaker_knowledge`：話者が知らないはずの事実を口にしている
- `marker`：scene.json で約束した行動の語が、台本のどこにもない

`findings` は、読んで判断する。

- `box_length`：1枠が長い
- `monologue`：同じ人の枠が4つ以上続く
- `flat_choice`：選んでも、行き先も直後の反応も同じ
- `duplicate_choice`：選択肢の文が同じ
- `voice`：その人物が使わない語
- `unused_flag`：立てた印を、どこでも使っていない
- `conditional_only`：すべての選択肢に条件がある（道が多すぎて全部を調べられない時だけ出る）
- `sealed_direction`：演出の指示に、伏せた語がある

`joins` は、複数の道が集まる場面と、その入口の一覧（`shop#2` は、shop の2番目の選択肢から来る道）。ここを来た道ごとに読む。

合流の矛盾は、印を付ければ機械で確かめられる。ある話を聞かせる場面か選択肢に `"set": ["heard_name"]`、その話を前提に話す場面に `"assumes": ["heard_name"]` と書く。

秘密の検査は、登録した語の一致で見る。言い換えた秘密、印を付けていない矛盾、選択の重みは、全経路を読んで確かめる。
