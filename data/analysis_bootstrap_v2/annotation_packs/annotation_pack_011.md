# WolfLens Bootstrap 标注包 011

本包包含 5 个任务。请按任务逐条输出 JSONL：一行一个完整 AnalysisRecord JSON 对象。

## 标注规则

- 只能基于任务中的公开信息和 evidence_refs，禁止使用 hidden_truth 或现实人格推断。
- selected_player_advice 必须写到 selected_player 编号，且要引用该玩家自己的发言、投票、被投、被打、出局或死亡证据。
- 如果该玩家信息不足，明确写“发言/行动信息不足”，不要套通用建议。
- good_faction_advice 和 wolf_faction_advice 必须视角不同，不能互相改几个词。
- 字段只允许 phenomenon / analysis / advice；禁止 cause 字段。
- 无警长局禁止出现“上警、警下、警徽流、警长归票”。
- 不要写“某某一定是狼”这类绝对身份定论。

## 输出 JSON Schema 示例

```json
{
  "record_type": "AnalysisRecord",
  "analysis_id": "analysis_<task_id>",
  "task_id": "<task_id>",
  "game_id": "<game_id>",
  "selected_player": "<P?>",
  "schema_version": "wolflens_analysis_v1",
  "evidence_refs": [
    "<refs from task evidence_refs only>"
  ],
  "selected_player_advice": {
    "phenomenon": "",
    "analysis": "",
    "advice": ""
  },
  "good_faction_advice": {
    "phenomenon": "",
    "analysis": "",
    "advice": ""
  },
  "wolf_faction_advice": {
    "phenomenon": "",
    "analysis": "",
    "advice": ""
  },
  "review_summary": {
    "phenomenon": "",
    "analysis": "",
    "advice": ""
  },
  "quality": {
    "evidence_grounded": true,
    "manual_labeled": true,
    "chatgpt_web_labeled": true,
    "human_reviewed": false,
    "critic_passed": false,
    "bootstrap_usable_for_sft": false
  }
}
```

## 任务

### pending_analysis_boot_v2_007_12p_white_wolf_king_good_win_P6 · P6

```json
{
  "task_id": "pending_analysis_boot_v2_007_12p_white_wolf_king_good_win_P6",
  "game_id": "boot_v2_007_12p_white_wolf_king_good_win",
  "selected_player": "P6",
  "board_config": "12人白狼王守卫：预言家、女巫、猎人、守卫、白狼王、3狼人、4平民；屠边；有警长",
  "win_condition": "kill_side",
  "has_sheriff": true,
  "visible_until_phase": "END",
  "players": [
    "P1",
    "P2",
    "P3",
    "P4",
    "P5",
    "P6",
    "P7",
    "P8",
    "P9",
    "P10",
    "P11",
    "P12"
  ],
  "selected_player_speeches": [
    {
      "phase_id": "D1",
      "actor": "P6",
      "speech_summary": "P6 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。（第1天第5位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D1:speech:P6"
    }
  ],
  "selected_player_votes": [
    {
      "phase_id": "D1",
      "voter": "P6",
      "target": "P2",
      "evidence_ref": "D1:vote:P6->P2"
    }
  ],
  "votes_against_selected_player": [
    {
      "phase_id": "D1",
      "voter": "P2",
      "target": "P6",
      "evidence_ref": "D1:vote:P2->P6"
    },
    {
      "phase_id": "D1",
      "voter": "P4",
      "target": "P6",
      "evidence_ref": "D1:vote:P4->P6"
    },
    {
      "phase_id": "D1",
      "voter": "P5",
      "target": "P6",
      "evidence_ref": "D1:vote:P5->P6"
    },
    {
      "phase_id": "D1",
      "voter": "P7",
      "target": "P6",
      "evidence_ref": "D1:vote:P7->P6"
    },
    {
      "phase_id": "D1",
      "voter": "P8",
      "target": "P6",
      "evidence_ref": "D1:vote:P8->P6"
    },
    {
      "phase_id": "D1",
      "voter": "P9",
      "target": "P6",
      "evidence_ref": "D1:vote:P9->P6"
    },
    {
      "phase_id": "D1",
      "voter": "P10",
      "target": "P6",
      "evidence_ref": "D1:vote:P10->P6"
    },
    {
      "phase_id": "D1",
      "voter": "P11",
      "target": "P6",
      "evidence_ref": "D1:vote:P11->P6"
    },
    {
      "phase_id": "D1",
      "voter": "P12",
      "target": "P6",
      "evidence_ref": "D1:vote:P12->P6"
    }
  ],
  "identity_claims_involving_selected_player": [
    {
      "phase_id": "D1",
      "content": "警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。",
      "evidence_ref": "D1:public_event"
    },
    {
      "phase_id": "D1",
      "actor": "P6",
      "speech_summary": "P6 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。（第1天第5位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D1:speech:P6"
    }
  ],
  "deaths_or_exiles_involving_selected_player": [
    {
      "phase_id": "D1",
      "type": "public_death",
      "death_type": "other",
      "content": "P6 白狼王自爆出局。",
      "evidence_ref": "D1:death:P6"
    }
  ],
  "phase_summary": [
    {
      "phase_id": "N0",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [],
      "public_events": [
        "第零夜平安夜。"
      ],
      "public_deaths": [],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "D1",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P1",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12",
        "P2"
      ],
      "public_events": [
        "警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。",
        "本局白狼王规则公开说明：白狼王可自爆带人，被放逐不能带人。"
      ],
      "public_deaths": [
        {
          "player": "P6",
          "death_type": "other",
          "content": "P6 白狼王自爆出局。"
        },
        {
          "player": "P4",
          "death_type": "wolf_king_take",
          "content": "P6 自爆后发动技能带走 P4。"
        }
      ],
      "exile": null,
      "votes": {
        "P1": "P2",
        "P2": "P6",
        "P3": "P2",
        "P4": "P6",
        "P5": "P6",
        "P6": "P2",
        "P7": "P6",
        "P8": "P6",
        "P9": "P6",
        "P10": "P6",
        "P11": "P6",
        "P12": "P6"
      },
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "N1",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P7",
          "death_type": "night_kill",
          "content": "夜里 P7 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P5",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "D2",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P5",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P1",
        "P3",
        "P5",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12",
        "P2"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P11",
        "death_type": "day_exile",
        "phase_id": "D2"
      },
      "votes": {
        "P1": "P2",
        "P2": "P11",
        "P3": "P11",
        "P5": "P11",
        "P8": "P11",
        "P9": "P11",
        "P10": "P11",
        "P11": "P2",
        "P12": "P11"
      },
      "last_words": [
        {
          "player": "P11",
          "content": "P11 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12"
      ]
    },
    {
      "phase_id": "N2",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P3",
          "death_type": "night_kill",
          "content": "夜里 P3 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12"
      ]
    },
    {
      "phase_id": "D3",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12"
      ],
      "speech_order": [
        "P1",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12",
        "P2"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P1",
        "death_type": "day_exile",
        "phase_id": "D3"
      },
      "votes": {
        "P1": "P2",
        "P2": "P1",
        "P5": "P1",
        "P8": "P1",
        "P9": "P1",
        "P10": "P1",
        "P12": "P1"
      },
      "last_words": [
        {
          "player": "P1",
          "content": "P1 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P2",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12"
      ]
    },
    {
      "phase_id": "N3",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P9",
          "death_type": "night_kill",
          "content": "夜里 P9 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P2",
        "P5",
        "P8",
        "P10",
        "P12"
      ]
    },
    {
      "phase_id": "D4",
      "phase_type": "day",
      "alive_players_before": [
        "P2",
        "P5",
        "P8",
        "P10",
        "P12"
      ],
      "speech_order": [
        "P5",
        "P8",
        "P10",
        "P12",
        "P2"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P12",
        "death_type": "day_exile",
        "phase_id": "D4"
      },
      "votes": {
        "P2": "P12",
        "P5": "P12",
        "P8": "P12",
        "P10": "P12",
        "P12": "P2"
      },
      "last_words": [
        {
          "player": "P12",
          "content": "P12 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P2",
        "P5",
        "P8",
        "P10"
      ]
    },
    {
      "phase_id": "END",
      "phase_type": "game_end",
      "alive_players_before": [
        "P2",
        "P5",
        "P8",
        "P10"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P2",
        "P5",
        "P8",
        "P10"
      ]
    }
  ],
  "key_public_events": [
    {
      "phase_id": "N0",
      "content": "第零夜平安夜。",
      "evidence_ref": "N0:public_event"
    },
    {
      "phase_id": "D1",
      "content": "警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。",
      "evidence_ref": "D1:public_event"
    },
    {
      "phase_id": "D1",
      "content": "本局白狼王规则公开说明：白狼王可自爆带人，被放逐不能带人。",
      "evidence_ref": "D1:public_event"
    }
  ],
  "evidence_refs": [
    "D1:speech:P3",
    "D1:speech:P4",
    "D1:speech:P6",
    "D1:speech:P8",
    "D1:speech:P9",
    "D1:speech:P2",
    "D1:vote:P2->P6",
    "D1:vote:P4->P6",
    "D1:vote:P5->P6",
    "D1:vote:P6->P2"
  ],
  "public_text_summary": "第零夜平安夜。 警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。 本局白狼王规则公开说明：白狼王可自爆带人，被放逐不能带人。 P1：P1 提醒大家先分清两件事：谁在给理由，谁只是在顺着场上声音接话。（第1天第1位，这轮先把自己的理由留清楚。） P3：P3 接着 P1 的话追问 P6：如果你觉得自己能站住，先说下一轮准备打谁。（第1天第2位，这轮先把自己的理由留清楚。） P4：P4 说自己暂时把压力放在 P6 身上，理由是这个位置的回应比别人更绕。（第1天第3位，这轮先把自己的理由留清楚。） P5：P5 做一轮收束：今天先处理解释最卡的位置，明天再回头看谁借这个点带节奏。（第1天第4位，这轮先把自己的理由留清楚。） P6：P6 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。（第1天第5位，这轮先把自己的理由留清楚。） P7：P7 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第6位，这轮先把自己的理由留清楚。） P8：P8 接着 P7 的话追问 P6：如果你觉得自己能站住，先说下一轮准备打谁。（第1天第7位，这轮先把自己的理由留清楚。） P9：P9 说自己暂时把压力放在 P6 身上，理由是这个位置的回应比别人更绕。（第1天第8位，这轮先把自己的理由留清楚。） P10：P10 做一轮收束：今天先处理解释最卡的位置，明天再回头看谁借这个点带节奏。（第1天第9位，这轮先把自己的理由留清楚。） P11：P11 说自己不急着抢结论，先看前置位有没有主动解释上一轮压力从哪里来的。（第1天第10位，这轮先把自己的理由留清楚。） P12：P12 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第11位，这轮先把自己的理由留清楚。） P2：P2 作为警长最后发言：今天先压 P6，理由是这个位置的解释最晚、也最没有把前后顺序接上。（第1天第12位，这轮先把自己的理由留清楚。） 投票时 P1、P3、P6 投 P2；P2、P4、P5、P7、P8、P9、P10、P11、P12 投 P6。 P6 白狼王自爆出局。 P6 自爆后发动技能带走 P4。 夜里 P7 死亡。 P1：P1 反打 P11：你上一轮只说别人像狼，但没有解释为什么自己这票更干净。（第2天第1位，这轮先把自己的理由留清楚。） P3：P3 把今天的任务说清楚：先让 P11 交代前后判断变化，再决定要不要换目标。（第2天第2位，这轮先把自己的理由留清楚。） P5：P5 最后收束：今天先压住最难自洽的位置，剩下的人明天按上一轮互动继续排。（第2天第3位，这轮先把自己的理由留清楚。） P8：P8 反打 P11：你上一轮只说别人像狼，但没有解释为什么自己这票更干净。（第2天第4位，这轮先把自己的理由留清楚。） P9：P9 说 P8 这段话有一点成立，但还缺对 P11 的直接追问，不能让焦点散掉。（第2天第5位，这轮先把自己的理由留清楚。） P10：P10 说自己不怕被反打，但反打的人要拿出具体句子，不能只说“感觉不好”。（第2天第6位，这轮先把自己的理由留清楚。） P11：P11 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。（第2天第7位，这轮先把自己的理由留清楚。） P12：P12 说昨晚公开死亡让场上少了一个能拉票型的人，今天更要把每个人上一轮的理由摊开。（第2天第8位，这轮先把自己的理由留清楚。） P2：P2 作为警长收束：我不要求大家绝对定身份，但今天的主压力先放在 P11，明天回看跟随位。（第2天第9位，这轮先把自己的理由留清楚。） 投票时 P1、P11 投 P2；P2、P3、P5、P8、P9、P10、P12 投 P11。 P11 被放逐出局。 P11 遗言：P11 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 夜里 P3 死亡。 P1：P1 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。（第3天第1位，这轮先把自己的理由留清楚。） P5：P5 最后收束：今天先压住最难自洽的位置，剩下的人明天按上一轮互动继续排。（第3天第2位，这轮先把自己的理由留清楚。）...",
  "hidden_truth_warning": "不要读取、猜测或引用 hidden_truth；只允许使用本任务给出的公开信息和 evidence_refs。",
  "quality_defaults": {
    "evidence_grounded": true,
    "manual_labeled": true,
    "chatgpt_web_labeled": true,
    "human_reviewed": false,
    "critic_passed": false,
    "bootstrap_usable_for_sft": false
  }
}
```

### pending_analysis_boot_v2_008_12p_white_wolf_king_wolf_win_P12 · P12

```json
{
  "task_id": "pending_analysis_boot_v2_008_12p_white_wolf_king_wolf_win_P12",
  "game_id": "boot_v2_008_12p_white_wolf_king_wolf_win",
  "selected_player": "P12",
  "board_config": "12人白狼王守卫：预言家、女巫、猎人、守卫、白狼王、3狼人、4平民；屠边；有警长",
  "win_condition": "kill_side",
  "has_sheriff": true,
  "visible_until_phase": "END",
  "players": [
    "P1",
    "P2",
    "P3",
    "P4",
    "P5",
    "P6",
    "P7",
    "P8",
    "P9",
    "P10",
    "P11",
    "P12"
  ],
  "selected_player_speeches": [
    {
      "phase_id": "D1",
      "actor": "P12",
      "speech_summary": "P12 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第11位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D1:speech:P12"
    },
    {
      "phase_id": "D2",
      "actor": "P12",
      "speech_summary": "P12 说昨晚公开死亡让场上少了一个能拉票型的人，今天更要把每个人上一轮的理由摊开。（第2天第8位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D2:speech:P12"
    },
    {
      "phase_id": "D3",
      "actor": "P12",
      "speech_summary": "P12 先回头看上一轮：自己当时的判断主要听发言完整度，现在要补看谁在压力起来后突然改口。（第3天第6位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D3:speech:P12"
    },
    {
      "phase_id": "D4",
      "actor": "P12",
      "speech_summary": "P12 最后收束：今天先压住最难自洽的位置，剩下的人明天按上一轮互动继续排。（第4天第4位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D4:speech:P12"
    }
  ],
  "selected_player_votes": [
    {
      "phase_id": "D1",
      "voter": "P12",
      "target": "P6",
      "evidence_ref": "D1:vote:P12->P6"
    },
    {
      "phase_id": "D2",
      "voter": "P12",
      "target": "P11",
      "evidence_ref": "D2:vote:P12->P11"
    },
    {
      "phase_id": "D3",
      "voter": "P12",
      "target": "P1",
      "evidence_ref": "D3:vote:P12->P1"
    },
    {
      "phase_id": "D4",
      "voter": "P12",
      "target": "P10",
      "evidence_ref": "D4:vote:P12->P10"
    }
  ],
  "votes_against_selected_player": [],
  "identity_claims_involving_selected_player": [
    {
      "phase_id": "D1",
      "actor": "P12",
      "speech_summary": "P12 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第11位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D1:speech:P12"
    }
  ],
  "deaths_or_exiles_involving_selected_player": [],
  "phase_summary": [
    {
      "phase_id": "N0",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [],
      "public_events": [
        "第零夜平安夜。"
      ],
      "public_deaths": [],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "D1",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P1",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12",
        "P2"
      ],
      "public_events": [
        "警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。",
        "本局白狼王规则公开说明：白狼王可自爆带人，被放逐不能带人。"
      ],
      "public_deaths": [
        {
          "player": "P6",
          "death_type": "other",
          "content": "P6 白狼王自爆出局。"
        },
        {
          "player": "P4",
          "death_type": "wolf_king_take",
          "content": "P6 自爆后发动技能带走 P4。"
        }
      ],
      "exile": null,
      "votes": {
        "P1": "P2",
        "P2": "P6",
        "P3": "P2",
        "P4": "P6",
        "P5": "P6",
        "P6": "P2",
        "P7": "P6",
        "P8": "P6",
        "P9": "P6",
        "P10": "P6",
        "P11": "P6",
        "P12": "P6"
      },
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "N1",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P3",
          "death_type": "night_kill",
          "content": "夜里 P3 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "D2",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P1",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12",
        "P2"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P11",
        "death_type": "day_exile",
        "phase_id": "D2"
      },
      "votes": {
        "P1": "P2",
        "P2": "P11",
        "P5": "P11",
        "P7": "P11",
        "P8": "P11",
        "P9": "P11",
        "P10": "P11",
        "P11": "P2",
        "P12": "P11"
      },
      "last_words": [
        {
          "player": "P11",
          "content": "P11 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P12"
      ]
    },
    {
      "phase_id": "N2",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P12"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P7",
          "death_type": "night_kill",
          "content": "夜里 P7 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12"
      ]
    },
    {
      "phase_id": "D3",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12"
      ],
      "speech_order": [
        "P1",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12",
        "P2"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P1",
        "death_type": "day_exile",
        "phase_id": "D3"
      },
      "votes": {
        "P1": "P2",
        "P2": "P1",
        "P5": "P1",
        "P8": "P1",
        "P9": "P1",
        "P10": "P1",
        "P12": "P1"
      },
      "last_words": [
        {
          "player": "P1",
          "content": "P1 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P2",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12"
      ]
    },
    {
      "phase_id": "N3",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P9",
          "death_type": "night_kill",
          "content": "夜里 P9 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P2",
        "P5",
        "P8",
        "P10",
        "P12"
      ]
    },
    {
      "phase_id": "D4",
      "phase_type": "day",
      "alive_players_before": [
        "P2",
        "P5",
        "P8",
        "P10",
        "P12"
      ],
      "speech_order": [
        "P5",
        "P8",
        "P10",
        "P12",
        "P2"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P10",
        "death_type": "day_exile",
        "phase_id": "D4"
      },
      "votes": {
        "P2": "P10",
        "P5": "P10",
        "P8": "P10",
        "P10": "P2",
        "P12": "P10"
      },
      "last_words": [
        {
          "player": "P10",
          "content": "P10 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P2",
        "P5",
        "P8",
        "P12"
      ]
    },
    {
      "phase_id": "N4",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P5",
        "P8",
        "P12"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P2",
          "death_type": "night_kill",
          "content": "夜里 P2 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P5",
        "P8",
        "P12"
      ]
    },
    {
      "phase_id": "END",
      "phase_type": "game_end",
      "alive_players_before": [
        "P5",
        "P8",
        "P12"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P5",
        "P8",
        "P12"
      ]
    }
  ],
  "key_public_events": [
    {
      "phase_id": "N0",
      "content": "第零夜平安夜。",
      "evidence_ref": "N0:public_event"
    },
    {
      "phase_id": "D1",
      "content": "警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。",
      "evidence_ref": "D1:public_event"
    },
    {
      "phase_id": "D1",
      "content": "本局白狼王规则公开说明：白狼王可自爆带人，被放逐不能带人。",
      "evidence_ref": "D1:public_event"
    }
  ],
  "evidence_refs": [
    "D1:speech:P12",
    "D1:vote:P12->P6",
    "D2:speech:P12",
    "D2:vote:P12->P11",
    "D3:speech:P12",
    "D3:vote:P12->P1",
    "D4:speech:P12",
    "D4:vote:P12->P10"
  ],
  "public_text_summary": "第零夜平安夜。 警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。 本局白狼王规则公开说明：白狼王可自爆带人，被放逐不能带人。 P1：P1 提醒大家先分清两件事：谁在给理由，谁只是在顺着场上声音接话。（第1天第1位，这轮先把自己的理由留清楚。） P3：P3 接着 P1 的话追问 P6：如果你觉得自己能站住，先说下一轮准备打谁。（第1天第2位，这轮先把自己的理由留清楚。） P4：P4 说自己暂时把压力放在 P6 身上，理由是这个位置的回应比别人更绕。（第1天第3位，这轮先把自己的理由留清楚。） P5：P5 做一轮收束：今天先处理解释最卡的位置，明天再回头看谁借这个点带节奏。（第1天第4位，这轮先把自己的理由留清楚。） P6：P6 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。（第1天第5位，这轮先把自己的理由留清楚。） P7：P7 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第6位，这轮先把自己的理由留清楚。） P8：P8 接着 P7 的话追问 P6：如果你觉得自己能站住，先说下一轮准备打谁。（第1天第7位，这轮先把自己的理由留清楚。） P9：P9 说自己暂时把压力放在 P6 身上，理由是这个位置的回应比别人更绕。（第1天第8位，这轮先把自己的理由留清楚。） P10：P10 做一轮收束：今天先处理解释最卡的位置，明天再回头看谁借这个点带节奏。（第1天第9位，这轮先把自己的理由留清楚。） P11：P11 说自己不急着抢结论，先看前置位有没有主动解释上一轮压力从哪里来的。（第1天第10位，这轮先把自己的理由留清楚。） P12：P12 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第11位，这轮先把自己的理由留清楚。） P2：P2 作为警长最后发言：今天先压 P6，理由是这个位置的解释最晚、也最没有把前后顺序接上。（第1天第12位，这轮先把自己的理由留清楚。） 投票时 P1、P3、P6 投 P2；P2、P4、P5、P7、P8、P9、P10、P11、P12 投 P6。 P6 白狼王自爆出局。 P6 自爆后发动技能带走 P4。 夜里 P3 死亡。 P1：P1 反打 P11：你上一轮只说别人像狼，但没有解释为什么自己这票更干净。（第2天第1位，这轮先把自己的理由留清楚。） P5：P5 认为好人这轮要少听口号，多听谁愿意把前一天的选择重新解释一遍。（第2天第2位，这轮先把自己的理由留清楚。） P7：P7 说昨晚公开死亡让场上少了一个能拉票型的人，今天更要把每个人上一轮的理由摊开。（第2天第3位，这轮先把自己的理由留清楚。） P8：P8 反打 P11：你上一轮只说别人像狼，但没有解释为什么自己这票更干净。（第2天第4位，这轮先把自己的理由留清楚。） P9：P9 说 P8 这段话有一点成立，但还缺对 P11 的直接追问，不能让焦点散掉。（第2天第5位，这轮先把自己的理由留清楚。） P10：P10 说自己不怕被反打，但反打的人要拿出具体句子，不能只说“感觉不好”。（第2天第6位，这轮先把自己的理由留清楚。） P11：P11 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。（第2天第7位，这轮先把自己的理由留清楚。） P12：P12 说昨晚公开死亡让场上少了一个能拉票型的人，今天更要把每个人上一轮的理由摊开。（第2天第8位，这轮先把自己的理由留清楚。） P2：P2 作为警长收束：我不要求大家绝对定身份，但今天的主压力先放在 P11，明天回看跟随位。（第2天第9位，这轮先把自己的理由留清楚。） 投票时 P1、P11 投 P2；P2、P5、P7、P8、P9、P10、P12 投 P11。 P11 被放逐出局。 P11 遗言：P11 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 夜里 P7 死亡。 P1：P1 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。（第3天第1位，这轮先把自己的理由留清楚。） P5：P5 最后收束：今天先压住最难自洽的位置，剩下的人明天按上一轮互动继续排。（第3天第2位，这轮先把自己的理由留清楚。）...",
  "hidden_truth_warning": "不要读取、猜测或引用 hidden_truth；只允许使用本任务给出的公开信息和 evidence_refs。",
  "quality_defaults": {
    "evidence_grounded": true,
    "manual_labeled": true,
    "chatgpt_web_labeled": true,
    "human_reviewed": false,
    "critic_passed": false,
    "bootstrap_usable_for_sft": false
  }
}
```

### pending_analysis_boot_v2_008_12p_white_wolf_king_wolf_win_P4 · P4

```json
{
  "task_id": "pending_analysis_boot_v2_008_12p_white_wolf_king_wolf_win_P4",
  "game_id": "boot_v2_008_12p_white_wolf_king_wolf_win",
  "selected_player": "P4",
  "board_config": "12人白狼王守卫：预言家、女巫、猎人、守卫、白狼王、3狼人、4平民；屠边；有警长",
  "win_condition": "kill_side",
  "has_sheriff": true,
  "visible_until_phase": "END",
  "players": [
    "P1",
    "P2",
    "P3",
    "P4",
    "P5",
    "P6",
    "P7",
    "P8",
    "P9",
    "P10",
    "P11",
    "P12"
  ],
  "selected_player_speeches": [
    {
      "phase_id": "D1",
      "actor": "P4",
      "speech_summary": "P4 说自己暂时把压力放在 P6 身上，理由是这个位置的回应比别人更绕。（第1天第3位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D1:speech:P4"
    }
  ],
  "selected_player_votes": [
    {
      "phase_id": "D1",
      "voter": "P4",
      "target": "P6",
      "evidence_ref": "D1:vote:P4->P6"
    }
  ],
  "votes_against_selected_player": [],
  "identity_claims_involving_selected_player": [
    {
      "phase_id": "D1",
      "content": "警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。",
      "evidence_ref": "D1:public_event"
    }
  ],
  "deaths_or_exiles_involving_selected_player": [
    {
      "phase_id": "D1",
      "type": "public_death",
      "death_type": "wolf_king_take",
      "content": "P6 自爆后发动技能带走 P4。",
      "evidence_ref": "D1:death:P4"
    }
  ],
  "phase_summary": [
    {
      "phase_id": "N0",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [],
      "public_events": [
        "第零夜平安夜。"
      ],
      "public_deaths": [],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "D1",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P1",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12",
        "P2"
      ],
      "public_events": [
        "警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。",
        "本局白狼王规则公开说明：白狼王可自爆带人，被放逐不能带人。"
      ],
      "public_deaths": [
        {
          "player": "P6",
          "death_type": "other",
          "content": "P6 白狼王自爆出局。"
        },
        {
          "player": "P4",
          "death_type": "wolf_king_take",
          "content": "P6 自爆后发动技能带走 P4。"
        }
      ],
      "exile": null,
      "votes": {
        "P1": "P2",
        "P2": "P6",
        "P3": "P2",
        "P4": "P6",
        "P5": "P6",
        "P6": "P2",
        "P7": "P6",
        "P8": "P6",
        "P9": "P6",
        "P10": "P6",
        "P11": "P6",
        "P12": "P6"
      },
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "N1",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P3",
          "death_type": "night_kill",
          "content": "夜里 P3 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "D2",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P1",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12",
        "P2"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P11",
        "death_type": "day_exile",
        "phase_id": "D2"
      },
      "votes": {
        "P1": "P2",
        "P2": "P11",
        "P5": "P11",
        "P7": "P11",
        "P8": "P11",
        "P9": "P11",
        "P10": "P11",
        "P11": "P2",
        "P12": "P11"
      },
      "last_words": [
        {
          "player": "P11",
          "content": "P11 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P12"
      ]
    },
    {
      "phase_id": "N2",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P12"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P7",
          "death_type": "night_kill",
          "content": "夜里 P7 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12"
      ]
    },
    {
      "phase_id": "D3",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12"
      ],
      "speech_order": [
        "P1",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12",
        "P2"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P1",
        "death_type": "day_exile",
        "phase_id": "D3"
      },
      "votes": {
        "P1": "P2",
        "P2": "P1",
        "P5": "P1",
        "P8": "P1",
        "P9": "P1",
        "P10": "P1",
        "P12": "P1"
      },
      "last_words": [
        {
          "player": "P1",
          "content": "P1 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P2",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12"
      ]
    },
    {
      "phase_id": "N3",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P9",
          "death_type": "night_kill",
          "content": "夜里 P9 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P2",
        "P5",
        "P8",
        "P10",
        "P12"
      ]
    },
    {
      "phase_id": "D4",
      "phase_type": "day",
      "alive_players_before": [
        "P2",
        "P5",
        "P8",
        "P10",
        "P12"
      ],
      "speech_order": [
        "P5",
        "P8",
        "P10",
        "P12",
        "P2"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P10",
        "death_type": "day_exile",
        "phase_id": "D4"
      },
      "votes": {
        "P2": "P10",
        "P5": "P10",
        "P8": "P10",
        "P10": "P2",
        "P12": "P10"
      },
      "last_words": [
        {
          "player": "P10",
          "content": "P10 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P2",
        "P5",
        "P8",
        "P12"
      ]
    },
    {
      "phase_id": "N4",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P5",
        "P8",
        "P12"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P2",
          "death_type": "night_kill",
          "content": "夜里 P2 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P5",
        "P8",
        "P12"
      ]
    },
    {
      "phase_id": "END",
      "phase_type": "game_end",
      "alive_players_before": [
        "P5",
        "P8",
        "P12"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P5",
        "P8",
        "P12"
      ]
    }
  ],
  "key_public_events": [
    {
      "phase_id": "N0",
      "content": "第零夜平安夜。",
      "evidence_ref": "N0:public_event"
    },
    {
      "phase_id": "D1",
      "content": "警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。",
      "evidence_ref": "D1:public_event"
    },
    {
      "phase_id": "D1",
      "content": "本局白狼王规则公开说明：白狼王可自爆带人，被放逐不能带人。",
      "evidence_ref": "D1:public_event"
    }
  ],
  "evidence_refs": [
    "D1:speech:P4",
    "D1:vote:P4->P6",
    "D1:death:P4"
  ],
  "public_text_summary": "第零夜平安夜。 警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。 本局白狼王规则公开说明：白狼王可自爆带人，被放逐不能带人。 P1：P1 提醒大家先分清两件事：谁在给理由，谁只是在顺着场上声音接话。（第1天第1位，这轮先把自己的理由留清楚。） P3：P3 接着 P1 的话追问 P6：如果你觉得自己能站住，先说下一轮准备打谁。（第1天第2位，这轮先把自己的理由留清楚。） P4：P4 说自己暂时把压力放在 P6 身上，理由是这个位置的回应比别人更绕。（第1天第3位，这轮先把自己的理由留清楚。） P5：P5 做一轮收束：今天先处理解释最卡的位置，明天再回头看谁借这个点带节奏。（第1天第4位，这轮先把自己的理由留清楚。） P6：P6 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。（第1天第5位，这轮先把自己的理由留清楚。） P7：P7 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第6位，这轮先把自己的理由留清楚。） P8：P8 接着 P7 的话追问 P6：如果你觉得自己能站住，先说下一轮准备打谁。（第1天第7位，这轮先把自己的理由留清楚。） P9：P9 说自己暂时把压力放在 P6 身上，理由是这个位置的回应比别人更绕。（第1天第8位，这轮先把自己的理由留清楚。） P10：P10 做一轮收束：今天先处理解释最卡的位置，明天再回头看谁借这个点带节奏。（第1天第9位，这轮先把自己的理由留清楚。） P11：P11 说自己不急着抢结论，先看前置位有没有主动解释上一轮压力从哪里来的。（第1天第10位，这轮先把自己的理由留清楚。） P12：P12 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第11位，这轮先把自己的理由留清楚。） P2：P2 作为警长最后发言：今天先压 P6，理由是这个位置的解释最晚、也最没有把前后顺序接上。（第1天第12位，这轮先把自己的理由留清楚。） 投票时 P1、P3、P6 投 P2；P2、P4、P5、P7、P8、P9、P10、P11、P12 投 P6。 P6 白狼王自爆出局。 P6 自爆后发动技能带走 P4。 夜里 P3 死亡。 P1：P1 反打 P11：你上一轮只说别人像狼，但没有解释为什么自己这票更干净。（第2天第1位，这轮先把自己的理由留清楚。） P5：P5 认为好人这轮要少听口号，多听谁愿意把前一天的选择重新解释一遍。（第2天第2位，这轮先把自己的理由留清楚。） P7：P7 说昨晚公开死亡让场上少了一个能拉票型的人，今天更要把每个人上一轮的理由摊开。（第2天第3位，这轮先把自己的理由留清楚。） P8：P8 反打 P11：你上一轮只说别人像狼，但没有解释为什么自己这票更干净。（第2天第4位，这轮先把自己的理由留清楚。） P9：P9 说 P8 这段话有一点成立，但还缺对 P11 的直接追问，不能让焦点散掉。（第2天第5位，这轮先把自己的理由留清楚。） P10：P10 说自己不怕被反打，但反打的人要拿出具体句子，不能只说“感觉不好”。（第2天第6位，这轮先把自己的理由留清楚。） P11：P11 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。（第2天第7位，这轮先把自己的理由留清楚。） P12：P12 说昨晚公开死亡让场上少了一个能拉票型的人，今天更要把每个人上一轮的理由摊开。（第2天第8位，这轮先把自己的理由留清楚。） P2：P2 作为警长收束：我不要求大家绝对定身份，但今天的主压力先放在 P11，明天回看跟随位。（第2天第9位，这轮先把自己的理由留清楚。） 投票时 P1、P11 投 P2；P2、P5、P7、P8、P9、P10、P12 投 P11。 P11 被放逐出局。 P11 遗言：P11 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 夜里 P7 死亡。 P1：P1 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。（第3天第1位，这轮先把自己的理由留清楚。） P5：P5 最后收束：今天先压住最难自洽的位置，剩下的人明天按上一轮互动继续排。（第3天第2位，这轮先把自己的理由留清楚。）...",
  "hidden_truth_warning": "不要读取、猜测或引用 hidden_truth；只允许使用本任务给出的公开信息和 evidence_refs。",
  "quality_defaults": {
    "evidence_grounded": true,
    "manual_labeled": true,
    "chatgpt_web_labeled": true,
    "human_reviewed": false,
    "critic_passed": false,
    "bootstrap_usable_for_sft": false
  }
}
```

### pending_analysis_boot_v2_008_12p_white_wolf_king_wolf_win_P6 · P6

```json
{
  "task_id": "pending_analysis_boot_v2_008_12p_white_wolf_king_wolf_win_P6",
  "game_id": "boot_v2_008_12p_white_wolf_king_wolf_win",
  "selected_player": "P6",
  "board_config": "12人白狼王守卫：预言家、女巫、猎人、守卫、白狼王、3狼人、4平民；屠边；有警长",
  "win_condition": "kill_side",
  "has_sheriff": true,
  "visible_until_phase": "END",
  "players": [
    "P1",
    "P2",
    "P3",
    "P4",
    "P5",
    "P6",
    "P7",
    "P8",
    "P9",
    "P10",
    "P11",
    "P12"
  ],
  "selected_player_speeches": [
    {
      "phase_id": "D1",
      "actor": "P6",
      "speech_summary": "P6 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。（第1天第5位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D1:speech:P6"
    }
  ],
  "selected_player_votes": [
    {
      "phase_id": "D1",
      "voter": "P6",
      "target": "P2",
      "evidence_ref": "D1:vote:P6->P2"
    }
  ],
  "votes_against_selected_player": [
    {
      "phase_id": "D1",
      "voter": "P2",
      "target": "P6",
      "evidence_ref": "D1:vote:P2->P6"
    },
    {
      "phase_id": "D1",
      "voter": "P4",
      "target": "P6",
      "evidence_ref": "D1:vote:P4->P6"
    },
    {
      "phase_id": "D1",
      "voter": "P5",
      "target": "P6",
      "evidence_ref": "D1:vote:P5->P6"
    },
    {
      "phase_id": "D1",
      "voter": "P7",
      "target": "P6",
      "evidence_ref": "D1:vote:P7->P6"
    },
    {
      "phase_id": "D1",
      "voter": "P8",
      "target": "P6",
      "evidence_ref": "D1:vote:P8->P6"
    },
    {
      "phase_id": "D1",
      "voter": "P9",
      "target": "P6",
      "evidence_ref": "D1:vote:P9->P6"
    },
    {
      "phase_id": "D1",
      "voter": "P10",
      "target": "P6",
      "evidence_ref": "D1:vote:P10->P6"
    },
    {
      "phase_id": "D1",
      "voter": "P11",
      "target": "P6",
      "evidence_ref": "D1:vote:P11->P6"
    },
    {
      "phase_id": "D1",
      "voter": "P12",
      "target": "P6",
      "evidence_ref": "D1:vote:P12->P6"
    }
  ],
  "identity_claims_involving_selected_player": [
    {
      "phase_id": "D1",
      "content": "警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。",
      "evidence_ref": "D1:public_event"
    },
    {
      "phase_id": "D1",
      "actor": "P6",
      "speech_summary": "P6 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。（第1天第5位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D1:speech:P6"
    }
  ],
  "deaths_or_exiles_involving_selected_player": [
    {
      "phase_id": "D1",
      "type": "public_death",
      "death_type": "other",
      "content": "P6 白狼王自爆出局。",
      "evidence_ref": "D1:death:P6"
    }
  ],
  "phase_summary": [
    {
      "phase_id": "N0",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [],
      "public_events": [
        "第零夜平安夜。"
      ],
      "public_deaths": [],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "D1",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P1",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12",
        "P2"
      ],
      "public_events": [
        "警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。",
        "本局白狼王规则公开说明：白狼王可自爆带人，被放逐不能带人。"
      ],
      "public_deaths": [
        {
          "player": "P6",
          "death_type": "other",
          "content": "P6 白狼王自爆出局。"
        },
        {
          "player": "P4",
          "death_type": "wolf_king_take",
          "content": "P6 自爆后发动技能带走 P4。"
        }
      ],
      "exile": null,
      "votes": {
        "P1": "P2",
        "P2": "P6",
        "P3": "P2",
        "P4": "P6",
        "P5": "P6",
        "P6": "P2",
        "P7": "P6",
        "P8": "P6",
        "P9": "P6",
        "P10": "P6",
        "P11": "P6",
        "P12": "P6"
      },
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "N1",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P3",
          "death_type": "night_kill",
          "content": "夜里 P3 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "D2",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P1",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12",
        "P2"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P11",
        "death_type": "day_exile",
        "phase_id": "D2"
      },
      "votes": {
        "P1": "P2",
        "P2": "P11",
        "P5": "P11",
        "P7": "P11",
        "P8": "P11",
        "P9": "P11",
        "P10": "P11",
        "P11": "P2",
        "P12": "P11"
      },
      "last_words": [
        {
          "player": "P11",
          "content": "P11 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P12"
      ]
    },
    {
      "phase_id": "N2",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P5",
        "P7",
        "P8",
        "P9",
        "P10",
        "P12"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P7",
          "death_type": "night_kill",
          "content": "夜里 P7 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12"
      ]
    },
    {
      "phase_id": "D3",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12"
      ],
      "speech_order": [
        "P1",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12",
        "P2"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P1",
        "death_type": "day_exile",
        "phase_id": "D3"
      },
      "votes": {
        "P1": "P2",
        "P2": "P1",
        "P5": "P1",
        "P8": "P1",
        "P9": "P1",
        "P10": "P1",
        "P12": "P1"
      },
      "last_words": [
        {
          "player": "P1",
          "content": "P1 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P2",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12"
      ]
    },
    {
      "phase_id": "N3",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P5",
        "P8",
        "P9",
        "P10",
        "P12"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P9",
          "death_type": "night_kill",
          "content": "夜里 P9 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P2",
        "P5",
        "P8",
        "P10",
        "P12"
      ]
    },
    {
      "phase_id": "D4",
      "phase_type": "day",
      "alive_players_before": [
        "P2",
        "P5",
        "P8",
        "P10",
        "P12"
      ],
      "speech_order": [
        "P5",
        "P8",
        "P10",
        "P12",
        "P2"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P10",
        "death_type": "day_exile",
        "phase_id": "D4"
      },
      "votes": {
        "P2": "P10",
        "P5": "P10",
        "P8": "P10",
        "P10": "P2",
        "P12": "P10"
      },
      "last_words": [
        {
          "player": "P10",
          "content": "P10 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P2",
        "P5",
        "P8",
        "P12"
      ]
    },
    {
      "phase_id": "N4",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P5",
        "P8",
        "P12"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P2",
          "death_type": "night_kill",
          "content": "夜里 P2 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P5",
        "P8",
        "P12"
      ]
    },
    {
      "phase_id": "END",
      "phase_type": "game_end",
      "alive_players_before": [
        "P5",
        "P8",
        "P12"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P5",
        "P8",
        "P12"
      ]
    }
  ],
  "key_public_events": [
    {
      "phase_id": "N0",
      "content": "第零夜平安夜。",
      "evidence_ref": "N0:public_event"
    },
    {
      "phase_id": "D1",
      "content": "警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。",
      "evidence_ref": "D1:public_event"
    },
    {
      "phase_id": "D1",
      "content": "本局白狼王规则公开说明：白狼王可自爆带人，被放逐不能带人。",
      "evidence_ref": "D1:public_event"
    }
  ],
  "evidence_refs": [
    "D1:speech:P3",
    "D1:speech:P4",
    "D1:speech:P6",
    "D1:speech:P8",
    "D1:speech:P9",
    "D1:speech:P2",
    "D1:vote:P2->P6",
    "D1:vote:P4->P6",
    "D1:vote:P5->P6",
    "D1:vote:P6->P2"
  ],
  "public_text_summary": "第零夜平安夜。 警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。 本局白狼王规则公开说明：白狼王可自爆带人，被放逐不能带人。 P1：P1 提醒大家先分清两件事：谁在给理由，谁只是在顺着场上声音接话。（第1天第1位，这轮先把自己的理由留清楚。） P3：P3 接着 P1 的话追问 P6：如果你觉得自己能站住，先说下一轮准备打谁。（第1天第2位，这轮先把自己的理由留清楚。） P4：P4 说自己暂时把压力放在 P6 身上，理由是这个位置的回应比别人更绕。（第1天第3位，这轮先把自己的理由留清楚。） P5：P5 做一轮收束：今天先处理解释最卡的位置，明天再回头看谁借这个点带节奏。（第1天第4位，这轮先把自己的理由留清楚。） P6：P6 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。（第1天第5位，这轮先把自己的理由留清楚。） P7：P7 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第6位，这轮先把自己的理由留清楚。） P8：P8 接着 P7 的话追问 P6：如果你觉得自己能站住，先说下一轮准备打谁。（第1天第7位，这轮先把自己的理由留清楚。） P9：P9 说自己暂时把压力放在 P6 身上，理由是这个位置的回应比别人更绕。（第1天第8位，这轮先把自己的理由留清楚。） P10：P10 做一轮收束：今天先处理解释最卡的位置，明天再回头看谁借这个点带节奏。（第1天第9位，这轮先把自己的理由留清楚。） P11：P11 说自己不急着抢结论，先看前置位有没有主动解释上一轮压力从哪里来的。（第1天第10位，这轮先把自己的理由留清楚。） P12：P12 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第11位，这轮先把自己的理由留清楚。） P2：P2 作为警长最后发言：今天先压 P6，理由是这个位置的解释最晚、也最没有把前后顺序接上。（第1天第12位，这轮先把自己的理由留清楚。） 投票时 P1、P3、P6 投 P2；P2、P4、P5、P7、P8、P9、P10、P11、P12 投 P6。 P6 白狼王自爆出局。 P6 自爆后发动技能带走 P4。 夜里 P3 死亡。 P1：P1 反打 P11：你上一轮只说别人像狼，但没有解释为什么自己这票更干净。（第2天第1位，这轮先把自己的理由留清楚。） P5：P5 认为好人这轮要少听口号，多听谁愿意把前一天的选择重新解释一遍。（第2天第2位，这轮先把自己的理由留清楚。） P7：P7 说昨晚公开死亡让场上少了一个能拉票型的人，今天更要把每个人上一轮的理由摊开。（第2天第3位，这轮先把自己的理由留清楚。） P8：P8 反打 P11：你上一轮只说别人像狼，但没有解释为什么自己这票更干净。（第2天第4位，这轮先把自己的理由留清楚。） P9：P9 说 P8 这段话有一点成立，但还缺对 P11 的直接追问，不能让焦点散掉。（第2天第5位，这轮先把自己的理由留清楚。） P10：P10 说自己不怕被反打，但反打的人要拿出具体句子，不能只说“感觉不好”。（第2天第6位，这轮先把自己的理由留清楚。） P11：P11 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。（第2天第7位，这轮先把自己的理由留清楚。） P12：P12 说昨晚公开死亡让场上少了一个能拉票型的人，今天更要把每个人上一轮的理由摊开。（第2天第8位，这轮先把自己的理由留清楚。） P2：P2 作为警长收束：我不要求大家绝对定身份，但今天的主压力先放在 P11，明天回看跟随位。（第2天第9位，这轮先把自己的理由留清楚。） 投票时 P1、P11 投 P2；P2、P5、P7、P8、P9、P10、P12 投 P11。 P11 被放逐出局。 P11 遗言：P11 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 夜里 P7 死亡。 P1：P1 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。（第3天第1位，这轮先把自己的理由留清楚。） P5：P5 最后收束：今天先压住最难自洽的位置，剩下的人明天按上一轮互动继续排。（第3天第2位，这轮先把自己的理由留清楚。）...",
  "hidden_truth_warning": "不要读取、猜测或引用 hidden_truth；只允许使用本任务给出的公开信息和 evidence_refs。",
  "quality_defaults": {
    "evidence_grounded": true,
    "manual_labeled": true,
    "chatgpt_web_labeled": true,
    "human_reviewed": false,
    "critic_passed": false,
    "bootstrap_usable_for_sft": false
  }
}
```

### pending_analysis_boot_v2_009_8p_kill_all_good_win_P7 · P7

```json
{
  "task_id": "pending_analysis_boot_v2_009_8p_kill_all_good_win_P7",
  "game_id": "boot_v2_009_8p_kill_all_good_win",
  "selected_player": "P7",
  "board_config": "8人屠城娱乐局：预言家、女巫、猎人、2狼人、3平民；屠城；无警长",
  "win_condition": "kill_all",
  "has_sheriff": false,
  "visible_until_phase": "END",
  "players": [
    "P1",
    "P2",
    "P3",
    "P4",
    "P5",
    "P6",
    "P7",
    "P8"
  ],
  "selected_player_speeches": [
    {
      "phase_id": "D1",
      "actor": "P7",
      "speech_summary": "P7 说今天要多问 P1，因为这个位置被点到后一直没有把怀疑顺序排出来。（第1天第7位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D1:speech:P7"
    },
    {
      "phase_id": "D2",
      "actor": "P7",
      "speech_summary": "P7 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。（第2天第5位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D2:speech:P7"
    }
  ],
  "selected_player_votes": [
    {
      "phase_id": "D1",
      "voter": "P7",
      "target": "P1",
      "evidence_ref": "D1:vote:P7->P1"
    },
    {
      "phase_id": "D2",
      "voter": "P7",
      "target": "P3",
      "evidence_ref": "D2:vote:P7->P3"
    }
  ],
  "votes_against_selected_player": [
    {
      "phase_id": "D2",
      "voter": "P3",
      "target": "P7",
      "evidence_ref": "D2:vote:P3->P7"
    },
    {
      "phase_id": "D2",
      "voter": "P4",
      "target": "P7",
      "evidence_ref": "D2:vote:P4->P7"
    },
    {
      "phase_id": "D2",
      "voter": "P5",
      "target": "P7",
      "evidence_ref": "D2:vote:P5->P7"
    },
    {
      "phase_id": "D2",
      "voter": "P6",
      "target": "P7",
      "evidence_ref": "D2:vote:P6->P7"
    },
    {
      "phase_id": "D2",
      "voter": "P8",
      "target": "P7",
      "evidence_ref": "D2:vote:P8->P7"
    }
  ],
  "identity_claims_involving_selected_player": [],
  "deaths_or_exiles_involving_selected_player": [
    {
      "phase_id": "D2",
      "type": "exile",
      "death_type": "day_exile",
      "evidence_ref": "D2:exile:P7"
    }
  ],
  "phase_summary": [
    {
      "phase_id": "N0",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8"
      ],
      "speech_order": [],
      "public_events": [
        "第零夜平安夜。"
      ],
      "public_deaths": [],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8"
      ]
    },
    {
      "phase_id": "D1",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8"
      ],
      "speech_order": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P1",
        "death_type": "day_exile",
        "phase_id": "D1"
      },
      "votes": {
        "P1": "P2",
        "P2": "P1",
        "P3": "P1",
        "P4": "P1",
        "P5": "P1",
        "P6": "P1",
        "P7": "P1",
        "P8": "P1"
      },
      "last_words": [
        {
          "player": "P1",
          "content": "P1 遗言说屠城局更要算轮次，不要只听谁声音大。"
        }
      ],
      "alive_players_after": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8"
      ]
    },
    {
      "phase_id": "N1",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P2",
          "death_type": "night_kill",
          "content": "夜里 P2 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8"
      ]
    },
    {
      "phase_id": "D2",
      "phase_type": "day",
      "alive_players_before": [
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8"
      ],
      "speech_order": [
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P7",
        "death_type": "day_exile",
        "phase_id": "D2"
      },
      "votes": {
        "P3": "P7",
        "P4": "P7",
        "P5": "P7",
        "P6": "P7",
        "P7": "P3",
        "P8": "P7"
      },
      "last_words": [
        {
          "player": "P7",
          "content": "P7 遗言说屠城局更要算轮次，不要只听谁声音大。"
        }
      ],
      "alive_players_after": [
        "P3",
        "P4",
        "P5",
        "P6",
        "P8"
      ]
    },
    {
      "phase_id": "END",
      "phase_type": "game_end",
      "alive_players_before": [
        "P3",
        "P4",
        "P5",
        "P6",
        "P8"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P3",
        "P4",
        "P5",
        "P6",
        "P8"
      ]
    }
  ],
  "key_public_events": [
    {
      "phase_id": "N0",
      "content": "第零夜平安夜。",
      "evidence_ref": "N0:public_event"
    }
  ],
  "evidence_refs": [
    "D1:speech:P7",
    "D1:vote:P7->P1",
    "D2:speech:P3",
    "D2:speech:P7",
    "D2:speech:P8",
    "D2:vote:P3->P7",
    "D2:vote:P4->P7",
    "D2:vote:P5->P7",
    "D2:vote:P6->P7",
    "D2:vote:P7->P3"
  ],
  "public_text_summary": "第零夜平安夜。 P1：P1 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。（第1天第1位，这轮先把自己的理由留清楚。） P2：P2 说今天要多问 P1，因为这个位置被点到后一直没有把怀疑顺序排出来。（第1天第2位，这轮先把自己的理由留清楚。） P3：P3 认为 P2 的提醒有用，但不能只听态度，还要看每个人有没有补出具体理由。（第1天第3位，这轮先把自己的理由留清楚。） P4：P4 要求后置位别只重复前面观点，至少说明自己保谁、怀疑谁、为什么。（第1天第4位，这轮先把自己的理由留清楚。） P5：P5 先把自己的听感放低一点：昨晚公开结果不复杂，今天重点听谁能把怀疑顺序讲清楚。（第1天第5位，这轮先把自己的理由留清楚。） P6：P6 提醒大家先分清两件事：谁在给理由，谁只是在顺着场上声音接话。（第1天第6位，这轮先把自己的理由留清楚。） P7：P7 说今天要多问 P1，因为这个位置被点到后一直没有把怀疑顺序排出来。（第1天第7位，这轮先把自己的理由留清楚。） P8：P8 末置位收束：今天别散票，先处理 P1 这个最难把话说圆的位置。（第1天第8位，这轮先把自己的理由留清楚。） 投票时 P1 投 P2；P2、P3、P4、P5、P6、P7、P8 投 P1。 P1 被放逐出局。 P1 遗言：P1 遗言说屠城局更要算轮次，不要只听谁声音大。 夜里 P2 死亡。 P3：P3 说 前置位 这段话有一点成立，但还缺对 P7 的直接追问，不能让焦点散掉。（第2天第1位，这轮先把自己的理由留清楚。） P4：P4 说自己不怕被反打，但反打的人要拿出具体句子，不能只说“感觉不好”。（第2天第2位，这轮先把自己的理由留清楚。） P5：P5 最后收束：今天先压住最难自洽的位置，剩下的人明天按上一轮互动继续排。（第2天第3位，这轮先把自己的理由留清楚。） P6：P6 说昨晚公开死亡让场上少了一个能拉票型的人，今天更要把每个人上一轮的理由摊开。（第2天第4位，这轮先把自己的理由留清楚。） P7：P7 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。（第2天第5位，这轮先把自己的理由留清楚。） P8：P8 最后补一句：我会先压 P7，明天重点回看谁在这个压力点上突然变顺。（第2天第6位，这轮先把自己的理由留清楚。） 投票时 P3、P4、P5、P6、P8 投 P7；P7 投 P3。 P7 被放逐出局。 P7 遗言：P7 遗言说屠城局更要算轮次，不要只听谁声音大。 游戏结束，好人阵营获胜，原因是狼人全部出局。",
  "hidden_truth_warning": "不要读取、猜测或引用 hidden_truth；只允许使用本任务给出的公开信息和 evidence_refs。",
  "quality_defaults": {
    "evidence_grounded": true,
    "manual_labeled": true,
    "chatgpt_web_labeled": true,
    "human_reviewed": false,
    "critic_passed": false,
    "bootstrap_usable_for_sft": false
  }
}
```

