# WolfLens Bootstrap 标注包 009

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

### pending_analysis_boot_v2_004_9p_standard_wolf_win_P5 · P5

```json
{
  "task_id": "pending_analysis_boot_v2_004_9p_standard_wolf_win_P5",
  "game_id": "boot_v2_004_9p_standard_wolf_win",
  "selected_player": "P5",
  "board_config": "9人预女猎：预言家、女巫、猎人、3狼人、3平民；屠边；有警长",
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
    "P9"
  ],
  "selected_player_speeches": [
    {
      "phase_id": "D1",
      "actor": "P5",
      "speech_summary": "P5 做一轮收束：今天先处理解释最卡的位置，明天再回头看谁借这个点带节奏。（第1天第4位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D1:speech:P5"
    },
    {
      "phase_id": "D2",
      "actor": "P5",
      "speech_summary": "P5 最后收束：今天先压住最难自洽的位置，剩下的人明天按上一轮互动继续排。（第2天第3位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D2:speech:P5"
    }
  ],
  "selected_player_votes": [
    {
      "phase_id": "D1",
      "voter": "P5",
      "target": "P3",
      "evidence_ref": "D1:vote:P5->P3"
    },
    {
      "phase_id": "D2",
      "voter": "P5",
      "target": "P6",
      "evidence_ref": "D2:vote:P5->P6"
    }
  ],
  "votes_against_selected_player": [],
  "identity_claims_involving_selected_player": [
    {
      "phase_id": "D1",
      "content": "警上 P1 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P1；随后 P1 当选警长。",
      "evidence_ref": "D1:public_event"
    }
  ],
  "deaths_or_exiles_involving_selected_player": [
    {
      "phase_id": "N2",
      "type": "public_death",
      "death_type": "night_kill",
      "content": "夜里 P5 死亡。",
      "evidence_ref": "N2:death:P5"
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
        "P9"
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
        "P9"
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
        "P9"
      ],
      "speech_order": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9",
        "P1"
      ],
      "public_events": [
        "警上 P1 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P1；随后 P1 当选警长。"
      ],
      "public_deaths": [],
      "exile": {
        "player": "P3",
        "death_type": "day_exile",
        "phase_id": "D1"
      },
      "votes": {
        "P1": "P3",
        "P2": "P1",
        "P3": "P1",
        "P4": "P3",
        "P5": "P3",
        "P6": "P3",
        "P7": "P3",
        "P8": "P3",
        "P9": "P3"
      },
      "last_words": [
        {
          "player": "P3",
          "content": "P3 遗言说警长归票太快，要求后面看跟票最顺的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9"
      ]
    },
    {
      "phase_id": "N1",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P1",
          "death_type": "night_kill",
          "content": "夜里 P1 死亡，警徽移交 P8。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P2",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9"
      ]
    },
    {
      "phase_id": "D2",
      "phase_type": "day",
      "alive_players_before": [
        "P2",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9"
      ],
      "speech_order": [
        "P2",
        "P4",
        "P5",
        "P6",
        "P7",
        "P9",
        "P8"
      ],
      "public_events": [
        "P6 出局后警徽移交 P2。"
      ],
      "public_deaths": [],
      "exile": {
        "player": "P6",
        "death_type": "day_exile",
        "phase_id": "D2"
      },
      "votes": {
        "P2": "P6",
        "P4": "P6",
        "P5": "P6",
        "P6": "P6",
        "P7": "P6",
        "P8": "P6",
        "P9": "P6"
      },
      "last_words": [
        {
          "player": "P6",
          "content": "P6 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P2",
        "P4",
        "P5",
        "P7",
        "P8",
        "P9"
      ]
    },
    {
      "phase_id": "N2",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P4",
        "P5",
        "P7",
        "P8",
        "P9"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P5",
          "death_type": "night_kill",
          "content": "夜里 P5 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P2",
        "P4",
        "P7",
        "P8",
        "P9"
      ]
    },
    {
      "phase_id": "D3",
      "phase_type": "day",
      "alive_players_before": [
        "P2",
        "P4",
        "P7",
        "P8",
        "P9"
      ],
      "speech_order": [
        "P2",
        "P4",
        "P7",
        "P9",
        "P8"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P9",
        "death_type": "day_exile",
        "phase_id": "D3"
      },
      "votes": {
        "P2": "P9",
        "P4": "P9",
        "P7": "P9",
        "P8": "P9",
        "P9": "P2"
      },
      "last_words": [
        {
          "player": "P9",
          "content": "P9 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P2",
        "P4",
        "P7",
        "P8"
      ]
    },
    {
      "phase_id": "END",
      "phase_type": "game_end",
      "alive_players_before": [
        "P2",
        "P4",
        "P7",
        "P8"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P2",
        "P4",
        "P7",
        "P8"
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
      "content": "警上 P1 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P1；随后 P1 当选警长。",
      "evidence_ref": "D1:public_event"
    },
    {
      "phase_id": "D2",
      "content": "P6 出局后警徽移交 P2。",
      "evidence_ref": "D2:public_event"
    }
  ],
  "evidence_refs": [
    "D1:speech:P5",
    "D1:vote:P5->P3",
    "D2:speech:P5",
    "D2:vote:P5->P6",
    "N2:death:P5"
  ],
  "public_text_summary": "第零夜平安夜。 警上 P1 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P1；随后 P1 当选警长。 P2：P2 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第1位，这轮先把自己的理由留清楚。） P3：P3 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。（第1天第2位，这轮先把自己的理由留清楚。） P4：P4 说自己暂时把压力放在 P3 身上，理由是这个位置的回应比别人更绕。（第1天第3位，这轮先把自己的理由留清楚。） P5：P5 做一轮收束：今天先处理解释最卡的位置，明天再回头看谁借这个点带节奏。（第1天第4位，这轮先把自己的理由留清楚。） P6：P6 说自己不急着抢结论，先看前置位有没有主动解释上一轮压力从哪里来的。（第1天第5位，这轮先把自己的理由留清楚。） P7：P7 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第6位，这轮先把自己的理由留清楚。） P8：P8 接着 P7 的话追问 P3：如果你觉得自己能站住，先说下一轮准备打谁。（第1天第7位，这轮先把自己的理由留清楚。） P9：P9 说自己暂时把压力放在 P3 身上，理由是这个位置的回应比别人更绕。（第1天第8位，这轮先把自己的理由留清楚。） P1：P1 作为警长把话说短：前面真正给出理由的人不多，P3 必须先承担这一轮压力。（第1天第9位，这轮先把自己的理由留清楚。） 投票时 P1、P4、P5、P6、P7、P8、P9 投 P3；P2、P3 投 P1。 P3 被放逐出局。 P3 遗言：P3 遗言说警长归票太快，要求后面看跟票最顺的人。 夜里 P1 死亡，警徽移交 P8。 P6 出局后警徽移交 P2。 P2：P2 解释自己的上一轮选择：当时更相信发言连续的人，现在会重点查谁在事后补理由。（第2天第1位，这轮先把自己的理由留清楚。） P4：P4 说自己不怕被反打，但反打的人要拿出具体句子，不能只说“感觉不好”。（第2天第2位，这轮先把自己的理由留清楚。） P5：P5 最后收束：今天先压住最难自洽的位置，剩下的人明天按上一轮互动继续排。（第2天第3位，这轮先把自己的理由留清楚。） P6：P6 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。（第2天第4位，这轮先把自己的理由留清楚。） P7：P7 反打 P6：你上一轮只说别人像狼，但没有解释为什么自己这票更干净。（第2天第5位，这轮先把自己的理由留清楚。） P9：P9 把今天的任务说清楚：先让 P6 交代前后判断变化，再决定要不要换目标。（第2天第6位，这轮先把自己的理由留清楚。） P8：P8 作为警长收束：我不要求大家绝对定身份，但今天的主压力先放在 P6，明天回看跟随位。（第2天第7位，这轮先把自己的理由留清楚。） 投票时 P2、P4、P5、P6、P7、P8、P9 投 P6。 P6 被放逐出局。 P6 遗言：P6 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 夜里 P5 死亡。 P2：P2 说 前置位 这段话有一点成立，但还缺对 P9 的直接追问，不能让焦点散掉。（第3天第1位，这轮先把自己的理由留清楚。） P4：P4 认为好人这轮要少听口号，多听谁愿意把前一天的选择重新解释一遍。（第3天第2位，这轮先把自己的理由留清楚。） P7：P7 接着 P4 的问题补充：别只看谁投到结果上，也要看谁在白天一直推不出理由。（第3天第3位，这轮先把自己的理由留清楚。） P9：P9 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。（第3天第4位，这轮先把自己的理由留清楚。） P8：P8 作为警长把话说短：前面真正给出理由的人不多，P9 必须先承担这一轮压力。（第3天第5位，这轮先把自己的理由留清楚。） 投票时 P2、P4、P7、P8 投 P9；P9 投 P2。 P9 被放逐出局。 P9 遗言：P9 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 游戏结束，狼人阵营获胜，原因是平民边被清空。",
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

### pending_analysis_boot_v2_004_9p_standard_wolf_win_P3 · P3

```json
{
  "task_id": "pending_analysis_boot_v2_004_9p_standard_wolf_win_P3",
  "game_id": "boot_v2_004_9p_standard_wolf_win",
  "selected_player": "P3",
  "board_config": "9人预女猎：预言家、女巫、猎人、3狼人、3平民；屠边；有警长",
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
    "P9"
  ],
  "selected_player_speeches": [
    {
      "phase_id": "D1",
      "actor": "P3",
      "speech_summary": "P3 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。（第1天第2位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D1:speech:P3"
    }
  ],
  "selected_player_votes": [
    {
      "phase_id": "D1",
      "voter": "P3",
      "target": "P1",
      "evidence_ref": "D1:vote:P3->P1"
    }
  ],
  "votes_against_selected_player": [
    {
      "phase_id": "D1",
      "voter": "P1",
      "target": "P3",
      "evidence_ref": "D1:vote:P1->P3"
    },
    {
      "phase_id": "D1",
      "voter": "P4",
      "target": "P3",
      "evidence_ref": "D1:vote:P4->P3"
    },
    {
      "phase_id": "D1",
      "voter": "P5",
      "target": "P3",
      "evidence_ref": "D1:vote:P5->P3"
    },
    {
      "phase_id": "D1",
      "voter": "P6",
      "target": "P3",
      "evidence_ref": "D1:vote:P6->P3"
    },
    {
      "phase_id": "D1",
      "voter": "P7",
      "target": "P3",
      "evidence_ref": "D1:vote:P7->P3"
    },
    {
      "phase_id": "D1",
      "voter": "P8",
      "target": "P3",
      "evidence_ref": "D1:vote:P8->P3"
    },
    {
      "phase_id": "D1",
      "voter": "P9",
      "target": "P3",
      "evidence_ref": "D1:vote:P9->P3"
    }
  ],
  "identity_claims_involving_selected_player": [
    {
      "phase_id": "D1",
      "actor": "P3",
      "speech_summary": "P3 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。（第1天第2位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D1:speech:P3"
    }
  ],
  "deaths_or_exiles_involving_selected_player": [
    {
      "phase_id": "D1",
      "type": "exile",
      "death_type": "day_exile",
      "evidence_ref": "D1:exile:P3"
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
        "P9"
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
        "P9"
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
        "P9"
      ],
      "speech_order": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9",
        "P1"
      ],
      "public_events": [
        "警上 P1 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P1；随后 P1 当选警长。"
      ],
      "public_deaths": [],
      "exile": {
        "player": "P3",
        "death_type": "day_exile",
        "phase_id": "D1"
      },
      "votes": {
        "P1": "P3",
        "P2": "P1",
        "P3": "P1",
        "P4": "P3",
        "P5": "P3",
        "P6": "P3",
        "P7": "P3",
        "P8": "P3",
        "P9": "P3"
      },
      "last_words": [
        {
          "player": "P3",
          "content": "P3 遗言说警长归票太快，要求后面看跟票最顺的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9"
      ]
    },
    {
      "phase_id": "N1",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P1",
          "death_type": "night_kill",
          "content": "夜里 P1 死亡，警徽移交 P8。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P2",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9"
      ]
    },
    {
      "phase_id": "D2",
      "phase_type": "day",
      "alive_players_before": [
        "P2",
        "P4",
        "P5",
        "P6",
        "P7",
        "P8",
        "P9"
      ],
      "speech_order": [
        "P2",
        "P4",
        "P5",
        "P6",
        "P7",
        "P9",
        "P8"
      ],
      "public_events": [
        "P6 出局后警徽移交 P2。"
      ],
      "public_deaths": [],
      "exile": {
        "player": "P6",
        "death_type": "day_exile",
        "phase_id": "D2"
      },
      "votes": {
        "P2": "P6",
        "P4": "P6",
        "P5": "P6",
        "P6": "P6",
        "P7": "P6",
        "P8": "P6",
        "P9": "P6"
      },
      "last_words": [
        {
          "player": "P6",
          "content": "P6 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P2",
        "P4",
        "P5",
        "P7",
        "P8",
        "P9"
      ]
    },
    {
      "phase_id": "N2",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P4",
        "P5",
        "P7",
        "P8",
        "P9"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P5",
          "death_type": "night_kill",
          "content": "夜里 P5 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P2",
        "P4",
        "P7",
        "P8",
        "P9"
      ]
    },
    {
      "phase_id": "D3",
      "phase_type": "day",
      "alive_players_before": [
        "P2",
        "P4",
        "P7",
        "P8",
        "P9"
      ],
      "speech_order": [
        "P2",
        "P4",
        "P7",
        "P9",
        "P8"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P9",
        "death_type": "day_exile",
        "phase_id": "D3"
      },
      "votes": {
        "P2": "P9",
        "P4": "P9",
        "P7": "P9",
        "P8": "P9",
        "P9": "P2"
      },
      "last_words": [
        {
          "player": "P9",
          "content": "P9 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P2",
        "P4",
        "P7",
        "P8"
      ]
    },
    {
      "phase_id": "END",
      "phase_type": "game_end",
      "alive_players_before": [
        "P2",
        "P4",
        "P7",
        "P8"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P2",
        "P4",
        "P7",
        "P8"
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
      "content": "警上 P1 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P1；随后 P1 当选警长。",
      "evidence_ref": "D1:public_event"
    },
    {
      "phase_id": "D2",
      "content": "P6 出局后警徽移交 P2。",
      "evidence_ref": "D2:public_event"
    }
  ],
  "evidence_refs": [
    "D1:speech:P3",
    "D1:speech:P4",
    "D1:speech:P8",
    "D1:speech:P9",
    "D1:speech:P1",
    "D1:vote:P1->P3",
    "D1:vote:P3->P1",
    "D1:vote:P4->P3",
    "D1:vote:P5->P3",
    "D1:vote:P6->P3"
  ],
  "public_text_summary": "第零夜平安夜。 警上 P1 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P1；随后 P1 当选警长。 P2：P2 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第1位，这轮先把自己的理由留清楚。） P3：P3 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。（第1天第2位，这轮先把自己的理由留清楚。） P4：P4 说自己暂时把压力放在 P3 身上，理由是这个位置的回应比别人更绕。（第1天第3位，这轮先把自己的理由留清楚。） P5：P5 做一轮收束：今天先处理解释最卡的位置，明天再回头看谁借这个点带节奏。（第1天第4位，这轮先把自己的理由留清楚。） P6：P6 说自己不急着抢结论，先看前置位有没有主动解释上一轮压力从哪里来的。（第1天第5位，这轮先把自己的理由留清楚。） P7：P7 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第6位，这轮先把自己的理由留清楚。） P8：P8 接着 P7 的话追问 P3：如果你觉得自己能站住，先说下一轮准备打谁。（第1天第7位，这轮先把自己的理由留清楚。） P9：P9 说自己暂时把压力放在 P3 身上，理由是这个位置的回应比别人更绕。（第1天第8位，这轮先把自己的理由留清楚。） P1：P1 作为警长把话说短：前面真正给出理由的人不多，P3 必须先承担这一轮压力。（第1天第9位，这轮先把自己的理由留清楚。） 投票时 P1、P4、P5、P6、P7、P8、P9 投 P3；P2、P3 投 P1。 P3 被放逐出局。 P3 遗言：P3 遗言说警长归票太快，要求后面看跟票最顺的人。 夜里 P1 死亡，警徽移交 P8。 P6 出局后警徽移交 P2。 P2：P2 解释自己的上一轮选择：当时更相信发言连续的人，现在会重点查谁在事后补理由。（第2天第1位，这轮先把自己的理由留清楚。） P4：P4 说自己不怕被反打，但反打的人要拿出具体句子，不能只说“感觉不好”。（第2天第2位，这轮先把自己的理由留清楚。） P5：P5 最后收束：今天先压住最难自洽的位置，剩下的人明天按上一轮互动继续排。（第2天第3位，这轮先把自己的理由留清楚。） P6：P6 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。（第2天第4位，这轮先把自己的理由留清楚。） P7：P7 反打 P6：你上一轮只说别人像狼，但没有解释为什么自己这票更干净。（第2天第5位，这轮先把自己的理由留清楚。） P9：P9 把今天的任务说清楚：先让 P6 交代前后判断变化，再决定要不要换目标。（第2天第6位，这轮先把自己的理由留清楚。） P8：P8 作为警长收束：我不要求大家绝对定身份，但今天的主压力先放在 P6，明天回看跟随位。（第2天第7位，这轮先把自己的理由留清楚。） 投票时 P2、P4、P5、P6、P7、P8、P9 投 P6。 P6 被放逐出局。 P6 遗言：P6 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 夜里 P5 死亡。 P2：P2 说 前置位 这段话有一点成立，但还缺对 P9 的直接追问，不能让焦点散掉。（第3天第1位，这轮先把自己的理由留清楚。） P4：P4 认为好人这轮要少听口号，多听谁愿意把前一天的选择重新解释一遍。（第3天第2位，这轮先把自己的理由留清楚。） P7：P7 接着 P4 的问题补充：别只看谁投到结果上，也要看谁在白天一直推不出理由。（第3天第3位，这轮先把自己的理由留清楚。） P9：P9 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。（第3天第4位，这轮先把自己的理由留清楚。） P8：P8 作为警长把话说短：前面真正给出理由的人不多，P9 必须先承担这一轮压力。（第3天第5位，这轮先把自己的理由留清楚。） 投票时 P2、P4、P7、P8 投 P9；P9 投 P2。 P9 被放逐出局。 P9 遗言：P9 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 游戏结束，狼人阵营获胜，原因是平民边被清空。",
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

### pending_analysis_boot_v2_005_12p_standard_good_win_P12 · P12

```json
{
  "task_id": "pending_analysis_boot_v2_005_12p_standard_good_win_P12",
  "game_id": "boot_v2_005_12p_standard_good_win",
  "selected_player": "P12",
  "board_config": "12人标准局：预言家、女巫、猎人、守卫、4狼人、4平民；屠边；有警长",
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
      "speech_summary": "P12 接着 P11 的问题补充：别只看谁投到结果上，也要看谁在白天一直推不出理由。（第2天第9位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D2:speech:P12"
    },
    {
      "phase_id": "D3",
      "actor": "P12",
      "speech_summary": "P12 说昨晚公开死亡让场上少了一个能拉票型的人，今天更要把每个人上一轮的理由摊开。（第3天第7位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D3:speech:P12"
    },
    {
      "phase_id": "D4",
      "actor": "P12",
      "speech_summary": "P12 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。（第4天第5位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D4:speech:P12"
    }
  ],
  "selected_player_votes": [
    {
      "phase_id": "D1",
      "voter": "P12",
      "target": "P5",
      "evidence_ref": "D1:vote:P12->P5"
    },
    {
      "phase_id": "D2",
      "voter": "P12",
      "target": "P8",
      "evidence_ref": "D2:vote:P12->P8"
    },
    {
      "phase_id": "D3",
      "voter": "P12",
      "target": "P4",
      "evidence_ref": "D3:vote:P12->P4"
    },
    {
      "phase_id": "D4",
      "voter": "P12",
      "target": "P2",
      "evidence_ref": "D4:vote:P12->P2"
    }
  ],
  "votes_against_selected_player": [
    {
      "phase_id": "D4",
      "voter": "P2",
      "target": "P12",
      "evidence_ref": "D4:vote:P2->P12"
    },
    {
      "phase_id": "D4",
      "voter": "P6",
      "target": "P12",
      "evidence_ref": "D4:vote:P6->P12"
    },
    {
      "phase_id": "D4",
      "voter": "P10",
      "target": "P12",
      "evidence_ref": "D4:vote:P10->P12"
    },
    {
      "phase_id": "D4",
      "voter": "P11",
      "target": "P12",
      "evidence_ref": "D4:vote:P11->P12"
    }
  ],
  "identity_claims_involving_selected_player": [
    {
      "phase_id": "D1",
      "actor": "P12",
      "speech_summary": "P12 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第11位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D1:speech:P12"
    }
  ],
  "deaths_or_exiles_involving_selected_player": [
    {
      "phase_id": "D4",
      "type": "exile",
      "death_type": "day_exile",
      "evidence_ref": "D4:exile:P12"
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
        "警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。"
      ],
      "public_deaths": [],
      "exile": {
        "player": "P5",
        "death_type": "day_exile",
        "phase_id": "D1"
      },
      "votes": {
        "P1": "P2",
        "P2": "P5",
        "P3": "P2",
        "P4": "P5",
        "P5": "P2",
        "P6": "P5",
        "P7": "P5",
        "P8": "P5",
        "P9": "P5",
        "P10": "P5",
        "P11": "P5",
        "P12": "P5"
      },
      "last_words": [
        {
          "player": "P5",
          "content": "P5 遗言说警长归票太快，要求后面看跟票最顺的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P4",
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
      "phase_id": "N1",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P6",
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
        "P4",
        "P6",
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
        "P4",
        "P6",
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
        "P6",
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
        "player": "P8",
        "death_type": "day_exile",
        "phase_id": "D2"
      },
      "votes": {
        "P1": "P2",
        "P2": "P8",
        "P3": "P8",
        "P4": "P8",
        "P6": "P8",
        "P8": "P2",
        "P9": "P8",
        "P10": "P8",
        "P11": "P8",
        "P12": "P8"
      },
      "last_words": [
        {
          "player": "P8",
          "content": "P8 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P6",
        "P9",
        "P10",
        "P11",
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
        "P4",
        "P6",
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
        "P4",
        "P6",
        "P9",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "D3",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P4",
        "P6",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P1",
        "P4",
        "P6",
        "P9",
        "P10",
        "P11",
        "P12",
        "P2"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P4",
        "death_type": "day_exile",
        "phase_id": "D3"
      },
      "votes": {
        "P1": "P2",
        "P2": "P4",
        "P4": "P2",
        "P6": "P4",
        "P9": "P4",
        "P10": "P4",
        "P11": "P4",
        "P12": "P4"
      },
      "last_words": [
        {
          "player": "P4",
          "content": "P4 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P6",
        "P9",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "N3",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P6",
        "P9",
        "P10",
        "P11",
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
        "P1",
        "P2",
        "P6",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "D4",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P6",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P1",
        "P6",
        "P10",
        "P11",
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
        "P1": "P2",
        "P2": "P12",
        "P6": "P12",
        "P10": "P12",
        "P11": "P12",
        "P12": "P2"
      },
      "last_words": [
        {
          "player": "P12",
          "content": "P12 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P6",
        "P10",
        "P11"
      ]
    },
    {
      "phase_id": "END",
      "phase_type": "game_end",
      "alive_players_before": [
        "P1",
        "P2",
        "P6",
        "P10",
        "P11"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P6",
        "P10",
        "P11"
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
    }
  ],
  "evidence_refs": [
    "D1:speech:P12",
    "D1:vote:P12->P5",
    "D2:speech:P12",
    "D2:vote:P12->P8",
    "D3:speech:P12",
    "D3:vote:P12->P4",
    "D4:speech:P1",
    "D4:speech:P10",
    "D4:speech:P12",
    "D4:speech:P2"
  ],
  "public_text_summary": "第零夜平安夜。 警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。 P1：P1 提醒大家先分清两件事：谁在给理由，谁只是在顺着场上声音接话。（第1天第1位，这轮先把自己的理由留清楚。） P3：P3 接着 P1 的话追问 P5：如果你觉得自己能站住，先说下一轮准备打谁。（第1天第2位，这轮先把自己的理由留清楚。） P4：P4 说自己暂时把压力放在 P5 身上，理由是这个位置的回应比别人更绕。（第1天第3位，这轮先把自己的理由留清楚。） P5：P5 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。（第1天第4位，这轮先把自己的理由留清楚。） P6：P6 说自己不急着抢结论，先看前置位有没有主动解释上一轮压力从哪里来的。（第1天第5位，这轮先把自己的理由留清楚。） P7：P7 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第6位，这轮先把自己的理由留清楚。） P8：P8 接着 P7 的话追问 P5：如果你觉得自己能站住，先说下一轮准备打谁。（第1天第7位，这轮先把自己的理由留清楚。） P9：P9 说自己暂时把压力放在 P5 身上，理由是这个位置的回应比别人更绕。（第1天第8位，这轮先把自己的理由留清楚。） P10：P10 做一轮收束：今天先处理解释最卡的位置，明天再回头看谁借这个点带节奏。（第1天第9位，这轮先把自己的理由留清楚。） P11：P11 说自己不急着抢结论，先看前置位有没有主动解释上一轮压力从哪里来的。（第1天第10位，这轮先把自己的理由留清楚。） P12：P12 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第11位，这轮先把自己的理由留清楚。） P2：P2 作为警长最后发言：今天先压 P5，理由是这个位置的解释最晚、也最没有把前后顺序接上。（第1天第12位，这轮先把自己的理由留清楚。） 投票时 P1、P3、P5 投 P2；P2、P4、P6、P7、P8、P9、P10、P11、P12 投 P5。 P5 被放逐出局。 P5 遗言：P5 遗言说警长归票太快，要求后面看跟票最顺的人。 夜里 P7 死亡。 P1：P1 反打 P8：你上一轮只说别人像狼，但没有解释为什么自己这票更干净。（第2天第1位，这轮先把自己的理由留清楚。） P3：P3 把今天的任务说清楚：先让 P8 交代前后判断变化，再决定要不要换目标。（第2天第2位，这轮先把自己的理由留清楚。） P4：P4 认为好人这轮要少听口号，多听谁愿意把前一天的选择重新解释一遍。（第2天第3位，这轮先把自己的理由留清楚。） P6：P6 说昨晚公开死亡让场上少了一个能拉票型的人，今天更要把每个人上一轮的理由摊开。（第2天第4位，这轮先把自己的理由留清楚。） P8：P8 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。（第2天第5位，这轮先把自己的理由留清楚。） P9：P9 把今天的任务说清楚：先让 P8 交代前后判断变化，再决定要不要换目标。（第2天第6位，这轮先把自己的理由留清楚。） P10：P10 认为好人这轮要少听口号，多听谁愿意把前一天的选择重新解释一遍。（第2天第7位，这轮先把自己的理由留清楚。） P11：P11 先回头看上一轮：自己当时的判断主要听发言完整度，现在要补看谁在压力起来后突然改口。（第2天第8位，这轮先把自己的理由留清楚。） P12：P12 接着 P11 的问题补充：别只看谁投到结果上，也要看谁在白天一直推不出理由。（第2天第9位，这轮先把自己的理由留清楚。） P2：P2 作为警长收束：我不要求大家绝对定身份，但今天的主压力先放在 P8，明天回看跟随位。（第2天第10位，这轮先把自己的理由留清楚。） 投票时 P1、P8 投 P2；P2、P3、P4、P6、P9、P10、P11、P12 投 P8。 P8 被放逐出局。 P8 遗言：P8 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 夜里 P3 死亡。 P1：P1 解释自己的上一轮选择：当时更相信发言连续的人，现在会重点查谁在事后补理由。（第3天第1位，这轮先把自己的理由留清楚。） P4：P4 回应上一轮压力：自己当时选择不...",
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

### pending_analysis_boot_v2_005_12p_standard_good_win_P7 · P7

```json
{
  "task_id": "pending_analysis_boot_v2_005_12p_standard_good_win_P7",
  "game_id": "boot_v2_005_12p_standard_good_win",
  "selected_player": "P7",
  "board_config": "12人标准局：预言家、女巫、猎人、守卫、4狼人、4平民；屠边；有警长",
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
      "actor": "P7",
      "speech_summary": "P7 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第6位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D1:speech:P7"
    }
  ],
  "selected_player_votes": [
    {
      "phase_id": "D1",
      "voter": "P7",
      "target": "P5",
      "evidence_ref": "D1:vote:P7->P5"
    }
  ],
  "votes_against_selected_player": [],
  "identity_claims_involving_selected_player": [
    {
      "phase_id": "D1",
      "actor": "P7",
      "speech_summary": "P7 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第6位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D1:speech:P7"
    }
  ],
  "deaths_or_exiles_involving_selected_player": [
    {
      "phase_id": "N1",
      "type": "public_death",
      "death_type": "night_kill",
      "content": "夜里 P7 死亡。",
      "evidence_ref": "N1:death:P7"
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
        "警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。"
      ],
      "public_deaths": [],
      "exile": {
        "player": "P5",
        "death_type": "day_exile",
        "phase_id": "D1"
      },
      "votes": {
        "P1": "P2",
        "P2": "P5",
        "P3": "P2",
        "P4": "P5",
        "P5": "P2",
        "P6": "P5",
        "P7": "P5",
        "P8": "P5",
        "P9": "P5",
        "P10": "P5",
        "P11": "P5",
        "P12": "P5"
      },
      "last_words": [
        {
          "player": "P5",
          "content": "P5 遗言说警长归票太快，要求后面看跟票最顺的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P4",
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
      "phase_id": "N1",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P6",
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
        "P4",
        "P6",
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
        "P4",
        "P6",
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
        "P6",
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
        "player": "P8",
        "death_type": "day_exile",
        "phase_id": "D2"
      },
      "votes": {
        "P1": "P2",
        "P2": "P8",
        "P3": "P8",
        "P4": "P8",
        "P6": "P8",
        "P8": "P2",
        "P9": "P8",
        "P10": "P8",
        "P11": "P8",
        "P12": "P8"
      },
      "last_words": [
        {
          "player": "P8",
          "content": "P8 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P6",
        "P9",
        "P10",
        "P11",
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
        "P4",
        "P6",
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
        "P4",
        "P6",
        "P9",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "D3",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P4",
        "P6",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P1",
        "P4",
        "P6",
        "P9",
        "P10",
        "P11",
        "P12",
        "P2"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P4",
        "death_type": "day_exile",
        "phase_id": "D3"
      },
      "votes": {
        "P1": "P2",
        "P2": "P4",
        "P4": "P2",
        "P6": "P4",
        "P9": "P4",
        "P10": "P4",
        "P11": "P4",
        "P12": "P4"
      },
      "last_words": [
        {
          "player": "P4",
          "content": "P4 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P6",
        "P9",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "N3",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P6",
        "P9",
        "P10",
        "P11",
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
        "P1",
        "P2",
        "P6",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "D4",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P6",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P1",
        "P6",
        "P10",
        "P11",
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
        "P1": "P2",
        "P2": "P12",
        "P6": "P12",
        "P10": "P12",
        "P11": "P12",
        "P12": "P2"
      },
      "last_words": [
        {
          "player": "P12",
          "content": "P12 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P6",
        "P10",
        "P11"
      ]
    },
    {
      "phase_id": "END",
      "phase_type": "game_end",
      "alive_players_before": [
        "P1",
        "P2",
        "P6",
        "P10",
        "P11"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P6",
        "P10",
        "P11"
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
    }
  ],
  "evidence_refs": [
    "D1:speech:P7",
    "D1:speech:P8",
    "D1:vote:P7->P5",
    "N1:death:P7"
  ],
  "public_text_summary": "第零夜平安夜。 警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。 P1：P1 提醒大家先分清两件事：谁在给理由，谁只是在顺着场上声音接话。（第1天第1位，这轮先把自己的理由留清楚。） P3：P3 接着 P1 的话追问 P5：如果你觉得自己能站住，先说下一轮准备打谁。（第1天第2位，这轮先把自己的理由留清楚。） P4：P4 说自己暂时把压力放在 P5 身上，理由是这个位置的回应比别人更绕。（第1天第3位，这轮先把自己的理由留清楚。） P5：P5 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。（第1天第4位，这轮先把自己的理由留清楚。） P6：P6 说自己不急着抢结论，先看前置位有没有主动解释上一轮压力从哪里来的。（第1天第5位，这轮先把自己的理由留清楚。） P7：P7 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第6位，这轮先把自己的理由留清楚。） P8：P8 接着 P7 的话追问 P5：如果你觉得自己能站住，先说下一轮准备打谁。（第1天第7位，这轮先把自己的理由留清楚。） P9：P9 说自己暂时把压力放在 P5 身上，理由是这个位置的回应比别人更绕。（第1天第8位，这轮先把自己的理由留清楚。） P10：P10 做一轮收束：今天先处理解释最卡的位置，明天再回头看谁借这个点带节奏。（第1天第9位，这轮先把自己的理由留清楚。） P11：P11 说自己不急着抢结论，先看前置位有没有主动解释上一轮压力从哪里来的。（第1天第10位，这轮先把自己的理由留清楚。） P12：P12 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第11位，这轮先把自己的理由留清楚。） P2：P2 作为警长最后发言：今天先压 P5，理由是这个位置的解释最晚、也最没有把前后顺序接上。（第1天第12位，这轮先把自己的理由留清楚。） 投票时 P1、P3、P5 投 P2；P2、P4、P6、P7、P8、P9、P10、P11、P12 投 P5。 P5 被放逐出局。 P5 遗言：P5 遗言说警长归票太快，要求后面看跟票最顺的人。 夜里 P7 死亡。 P1：P1 反打 P8：你上一轮只说别人像狼，但没有解释为什么自己这票更干净。（第2天第1位，这轮先把自己的理由留清楚。） P3：P3 把今天的任务说清楚：先让 P8 交代前后判断变化，再决定要不要换目标。（第2天第2位，这轮先把自己的理由留清楚。） P4：P4 认为好人这轮要少听口号，多听谁愿意把前一天的选择重新解释一遍。（第2天第3位，这轮先把自己的理由留清楚。） P6：P6 说昨晚公开死亡让场上少了一个能拉票型的人，今天更要把每个人上一轮的理由摊开。（第2天第4位，这轮先把自己的理由留清楚。） P8：P8 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。（第2天第5位，这轮先把自己的理由留清楚。） P9：P9 把今天的任务说清楚：先让 P8 交代前后判断变化，再决定要不要换目标。（第2天第6位，这轮先把自己的理由留清楚。） P10：P10 认为好人这轮要少听口号，多听谁愿意把前一天的选择重新解释一遍。（第2天第7位，这轮先把自己的理由留清楚。） P11：P11 先回头看上一轮：自己当时的判断主要听发言完整度，现在要补看谁在压力起来后突然改口。（第2天第8位，这轮先把自己的理由留清楚。） P12：P12 接着 P11 的问题补充：别只看谁投到结果上，也要看谁在白天一直推不出理由。（第2天第9位，这轮先把自己的理由留清楚。） P2：P2 作为警长收束：我不要求大家绝对定身份，但今天的主压力先放在 P8，明天回看跟随位。（第2天第10位，这轮先把自己的理由留清楚。） 投票时 P1、P8 投 P2；P2、P3、P4、P6、P9、P10、P11、P12 投 P8。 P8 被放逐出局。 P8 遗言：P8 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 夜里 P3 死亡。 P1：P1 解释自己的上一轮选择：当时更相信发言连续的人，现在会重点查谁在事后补理由。（第3天第1位，这轮先把自己的理由留清楚。） P4：P4 回应上一轮压力：自己当时选择不...",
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

### pending_analysis_boot_v2_005_12p_standard_good_win_P5 · P5

```json
{
  "task_id": "pending_analysis_boot_v2_005_12p_standard_good_win_P5",
  "game_id": "boot_v2_005_12p_standard_good_win",
  "selected_player": "P5",
  "board_config": "12人标准局：预言家、女巫、猎人、守卫、4狼人、4平民；屠边；有警长",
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
      "actor": "P5",
      "speech_summary": "P5 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。（第1天第4位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D1:speech:P5"
    }
  ],
  "selected_player_votes": [
    {
      "phase_id": "D1",
      "voter": "P5",
      "target": "P2",
      "evidence_ref": "D1:vote:P5->P2"
    }
  ],
  "votes_against_selected_player": [
    {
      "phase_id": "D1",
      "voter": "P2",
      "target": "P5",
      "evidence_ref": "D1:vote:P2->P5"
    },
    {
      "phase_id": "D1",
      "voter": "P4",
      "target": "P5",
      "evidence_ref": "D1:vote:P4->P5"
    },
    {
      "phase_id": "D1",
      "voter": "P6",
      "target": "P5",
      "evidence_ref": "D1:vote:P6->P5"
    },
    {
      "phase_id": "D1",
      "voter": "P7",
      "target": "P5",
      "evidence_ref": "D1:vote:P7->P5"
    },
    {
      "phase_id": "D1",
      "voter": "P8",
      "target": "P5",
      "evidence_ref": "D1:vote:P8->P5"
    },
    {
      "phase_id": "D1",
      "voter": "P9",
      "target": "P5",
      "evidence_ref": "D1:vote:P9->P5"
    },
    {
      "phase_id": "D1",
      "voter": "P10",
      "target": "P5",
      "evidence_ref": "D1:vote:P10->P5"
    },
    {
      "phase_id": "D1",
      "voter": "P11",
      "target": "P5",
      "evidence_ref": "D1:vote:P11->P5"
    },
    {
      "phase_id": "D1",
      "voter": "P12",
      "target": "P5",
      "evidence_ref": "D1:vote:P12->P5"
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
      "actor": "P5",
      "speech_summary": "P5 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。（第1天第4位，这轮先把自己的理由留清楚。）",
      "evidence_ref": "D1:speech:P5"
    }
  ],
  "deaths_or_exiles_involving_selected_player": [
    {
      "phase_id": "D1",
      "type": "exile",
      "death_type": "day_exile",
      "evidence_ref": "D1:exile:P5"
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
        "警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。"
      ],
      "public_deaths": [],
      "exile": {
        "player": "P5",
        "death_type": "day_exile",
        "phase_id": "D1"
      },
      "votes": {
        "P1": "P2",
        "P2": "P5",
        "P3": "P2",
        "P4": "P5",
        "P5": "P2",
        "P6": "P5",
        "P7": "P5",
        "P8": "P5",
        "P9": "P5",
        "P10": "P5",
        "P11": "P5",
        "P12": "P5"
      },
      "last_words": [
        {
          "player": "P5",
          "content": "P5 遗言说警长归票太快，要求后面看跟票最顺的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P4",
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
      "phase_id": "N1",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P6",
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
        "P4",
        "P6",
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
        "P4",
        "P6",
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
        "P6",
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
        "player": "P8",
        "death_type": "day_exile",
        "phase_id": "D2"
      },
      "votes": {
        "P1": "P2",
        "P2": "P8",
        "P3": "P8",
        "P4": "P8",
        "P6": "P8",
        "P8": "P2",
        "P9": "P8",
        "P10": "P8",
        "P11": "P8",
        "P12": "P8"
      },
      "last_words": [
        {
          "player": "P8",
          "content": "P8 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P6",
        "P9",
        "P10",
        "P11",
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
        "P4",
        "P6",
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
        "P4",
        "P6",
        "P9",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "D3",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P4",
        "P6",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P1",
        "P4",
        "P6",
        "P9",
        "P10",
        "P11",
        "P12",
        "P2"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P4",
        "death_type": "day_exile",
        "phase_id": "D3"
      },
      "votes": {
        "P1": "P2",
        "P2": "P4",
        "P4": "P2",
        "P6": "P4",
        "P9": "P4",
        "P10": "P4",
        "P11": "P4",
        "P12": "P4"
      },
      "last_words": [
        {
          "player": "P4",
          "content": "P4 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P6",
        "P9",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "N3",
      "phase_type": "night",
      "alive_players_before": [
        "P1",
        "P2",
        "P6",
        "P9",
        "P10",
        "P11",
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
        "P1",
        "P2",
        "P6",
        "P10",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "D4",
      "phase_type": "day",
      "alive_players_before": [
        "P1",
        "P2",
        "P6",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P1",
        "P6",
        "P10",
        "P11",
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
        "P1": "P2",
        "P2": "P12",
        "P6": "P12",
        "P10": "P12",
        "P11": "P12",
        "P12": "P2"
      },
      "last_words": [
        {
          "player": "P12",
          "content": "P12 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P6",
        "P10",
        "P11"
      ]
    },
    {
      "phase_id": "END",
      "phase_type": "game_end",
      "alive_players_before": [
        "P1",
        "P2",
        "P6",
        "P10",
        "P11"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P1",
        "P2",
        "P6",
        "P10",
        "P11"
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
    }
  ],
  "evidence_refs": [
    "D1:speech:P3",
    "D1:speech:P4",
    "D1:speech:P5",
    "D1:speech:P8",
    "D1:speech:P9",
    "D1:speech:P2",
    "D1:vote:P2->P5",
    "D1:vote:P4->P5",
    "D1:vote:P5->P2",
    "D1:vote:P6->P5"
  ],
  "public_text_summary": "第零夜平安夜。 警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。 P1：P1 提醒大家先分清两件事：谁在给理由，谁只是在顺着场上声音接话。（第1天第1位，这轮先把自己的理由留清楚。） P3：P3 接着 P1 的话追问 P5：如果你觉得自己能站住，先说下一轮准备打谁。（第1天第2位，这轮先把自己的理由留清楚。） P4：P4 说自己暂时把压力放在 P5 身上，理由是这个位置的回应比别人更绕。（第1天第3位，这轮先把自己的理由留清楚。） P5：P5 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。（第1天第4位，这轮先把自己的理由留清楚。） P6：P6 说自己不急着抢结论，先看前置位有没有主动解释上一轮压力从哪里来的。（第1天第5位，这轮先把自己的理由留清楚。） P7：P7 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第6位，这轮先把自己的理由留清楚。） P8：P8 接着 P7 的话追问 P5：如果你觉得自己能站住，先说下一轮准备打谁。（第1天第7位，这轮先把自己的理由留清楚。） P9：P9 说自己暂时把压力放在 P5 身上，理由是这个位置的回应比别人更绕。（第1天第8位，这轮先把自己的理由留清楚。） P10：P10 做一轮收束：今天先处理解释最卡的位置，明天再回头看谁借这个点带节奏。（第1天第9位，这轮先把自己的理由留清楚。） P11：P11 说自己不急着抢结论，先看前置位有没有主动解释上一轮压力从哪里来的。（第1天第10位，这轮先把自己的理由留清楚。） P12：P12 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。（第1天第11位，这轮先把自己的理由留清楚。） P2：P2 作为警长最后发言：今天先压 P5，理由是这个位置的解释最晚、也最没有把前后顺序接上。（第1天第12位，这轮先把自己的理由留清楚。） 投票时 P1、P3、P5 投 P2；P2、P4、P6、P7、P8、P9、P10、P11、P12 投 P5。 P5 被放逐出局。 P5 遗言：P5 遗言说警长归票太快，要求后面看跟票最顺的人。 夜里 P7 死亡。 P1：P1 反打 P8：你上一轮只说别人像狼，但没有解释为什么自己这票更干净。（第2天第1位，这轮先把自己的理由留清楚。） P3：P3 把今天的任务说清楚：先让 P8 交代前后判断变化，再决定要不要换目标。（第2天第2位，这轮先把自己的理由留清楚。） P4：P4 认为好人这轮要少听口号，多听谁愿意把前一天的选择重新解释一遍。（第2天第3位，这轮先把自己的理由留清楚。） P6：P6 说昨晚公开死亡让场上少了一个能拉票型的人，今天更要把每个人上一轮的理由摊开。（第2天第4位，这轮先把自己的理由留清楚。） P8：P8 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。（第2天第5位，这轮先把自己的理由留清楚。） P9：P9 把今天的任务说清楚：先让 P8 交代前后判断变化，再决定要不要换目标。（第2天第6位，这轮先把自己的理由留清楚。） P10：P10 认为好人这轮要少听口号，多听谁愿意把前一天的选择重新解释一遍。（第2天第7位，这轮先把自己的理由留清楚。） P11：P11 先回头看上一轮：自己当时的判断主要听发言完整度，现在要补看谁在压力起来后突然改口。（第2天第8位，这轮先把自己的理由留清楚。） P12：P12 接着 P11 的问题补充：别只看谁投到结果上，也要看谁在白天一直推不出理由。（第2天第9位，这轮先把自己的理由留清楚。） P2：P2 作为警长收束：我不要求大家绝对定身份，但今天的主压力先放在 P8，明天回看跟随位。（第2天第10位，这轮先把自己的理由留清楚。） 投票时 P1、P8 投 P2；P2、P3、P4、P6、P9、P10、P11、P12 投 P8。 P8 被放逐出局。 P8 遗言：P8 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 夜里 P3 死亡。 P1：P1 解释自己的上一轮选择：当时更相信发言连续的人，现在会重点查谁在事后补理由。（第3天第1位，这轮先把自己的理由留清楚。） P4：P4 回应上一轮压力：自己当时选择不...",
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

