# WolfLens Bootstrap 标注包 002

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

### pending_analysis_boot_v1_002_6p_standard_wolf_win_P3 · P3

```json
{
  "task_id": "pending_analysis_boot_v1_002_6p_standard_wolf_win_P3",
  "game_id": "boot_v1_002_6p_standard_wolf_win",
  "selected_player": "P3",
  "board_config": "6人标准局：预言家、守卫、2狼人、2平民；屠边；无警长",
  "win_condition": "kill_side",
  "has_sheriff": false,
  "visible_until_phase": "END",
  "players": [
    "P1",
    "P2",
    "P3",
    "P4",
    "P5",
    "P6"
  ],
  "selected_player_speeches": [
    {
      "phase_id": "D1",
      "actor": "P3",
      "speech_summary": "P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D1 第2位发言）",
      "evidence_ref": "D1:speech:P3"
    },
    {
      "phase_id": "D2",
      "actor": "P3",
      "speech_summary": "P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D2 第2位发言）",
      "evidence_ref": "D2:speech:P3"
    }
  ],
  "selected_player_votes": [
    {
      "phase_id": "D1",
      "voter": "P3",
      "target": "P4",
      "evidence_ref": "D1:vote:P3->P4"
    },
    {
      "phase_id": "D2",
      "voter": "P3",
      "target": "P2",
      "evidence_ref": "D2:vote:P3->P2"
    }
  ],
  "votes_against_selected_player": [
    {
      "phase_id": "D2",
      "voter": "P2",
      "target": "P3",
      "evidence_ref": "D2:vote:P2->P3"
    },
    {
      "phase_id": "D2",
      "voter": "P5",
      "target": "P3",
      "evidence_ref": "D2:vote:P5->P3"
    },
    {
      "phase_id": "D2",
      "voter": "P6",
      "target": "P3",
      "evidence_ref": "D2:vote:P6->P3"
    }
  ],
  "identity_claims_involving_selected_player": [
    {
      "phase_id": "D2",
      "actor": "P5",
      "speech_summary": "P5 先声明自己今天的目标：不急着定死身份，先要求 P3 解释上一轮为什么把压力转到别人身上。（D2 第3位发言）",
      "evidence_ref": "D2:speech:P5"
    }
  ],
  "deaths_or_exiles_involving_selected_player": [
    {
      "phase_id": "D2",
      "type": "exile",
      "death_type": "day_exile",
      "evidence_ref": "D2:exile:P3"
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
        "P6"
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
        "P6"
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
        "P6"
      ],
      "speech_order": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P1"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P4",
        "death_type": "day_exile",
        "phase_id": "D1"
      },
      "votes": {
        "P1": "P2",
        "P2": "P4",
        "P3": "P4",
        "P4": "P2",
        "P5": "P4",
        "P6": "P4"
      },
      "last_words": [
        {
          "player": "P4",
          "content": "P4 遗言说 P2、P5 推自己太顺。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P5",
        "P6"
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
        "P6"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P1",
          "death_type": "night_kill",
          "content": "夜里 P1 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P2",
        "P3",
        "P5",
        "P6"
      ]
    },
    {
      "phase_id": "D2",
      "phase_type": "day",
      "alive_players_before": [
        "P2",
        "P3",
        "P5",
        "P6"
      ],
      "speech_order": [
        "P2",
        "P3",
        "P5",
        "P6"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P3",
        "death_type": "day_exile",
        "phase_id": "D2"
      },
      "votes": {
        "P2": "P3",
        "P3": "P2",
        "P5": "P3",
        "P6": "P3"
      },
      "last_words": [
        {
          "player": "P3",
          "content": "P3 遗言说 P5 一直在借 P2 的话收票。"
        }
      ],
      "alive_players_after": [
        "P2",
        "P5",
        "P6"
      ]
    },
    {
      "phase_id": "END",
      "phase_type": "game_end",
      "alive_players_before": [
        "P2",
        "P5",
        "P6"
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
        "P6"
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
    "D1:speech:P3",
    "D1:vote:P3->P4",
    "D2:speech:P2",
    "D2:speech:P3",
    "D2:speech:P5",
    "D2:speech:P6"
  ],
  "public_text_summary": "第零夜平安夜。 P2：P2 给出狼坑判断：P4 和刚才轻轻带过问题的位置不能同时放下。（D1 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D1 第2位发言） P4：P4 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D1 第3位发言） P5：P5 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D1 第4位发言） P6：P6 作为末置位收束：今天先处理 P4，明天优先检查谁在这个压力点上顺水推舟。（D1 第5位发言） P1：P1 讨论技能牌是否该跳，认为现在只有能改变轮次的信息才值得公开。（D1 第6位发言） 投票时 P1、P4 投 P2；P2、P3、P5、P6 投 P4。 P4 被放逐出局。 P4 遗言：P4 遗言说 P2、P5 推自己太顺。 夜里 P1 死亡。 P2：P2 给出狼坑判断：P3 和刚才轻轻带过问题的位置不能同时放下。（D2 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D2 第2位发言） P5：P5 先声明自己今天的目标：不急着定死身份，先要求 P3 解释上一轮为什么把压力转到别人身上。（D2 第3位发言） P6：P6 给出狼坑判断：P3 和刚才轻轻带过问题的位置不能同时放下。（D2 第4位发言） 投票时 P2、P5、P6 投 P3；P3 投 P2。 P3 被放逐出局。 P3 遗言：P3 遗言说 P5 一直在借 P2 的话收票。 游戏结束，狼人阵营获胜，原因是神职边被清空。",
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

### pending_analysis_boot_v1_003_9p_standard_good_win_P1 · P1

```json
{
  "task_id": "pending_analysis_boot_v1_003_9p_standard_good_win_P1",
  "game_id": "boot_v1_003_9p_standard_good_win",
  "selected_player": "P1",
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
      "actor": "P1",
      "speech_summary": "P1 接住前面的问题，明确说自己暂时站 公开起跳更完整的一边，理由是验人顺序和后续安排更连贯。（D1 第9位发言）",
      "evidence_ref": "D1:speech:P1"
    }
  ],
  "selected_player_votes": [
    {
      "phase_id": "D1",
      "voter": "P1",
      "target": "P7",
      "evidence_ref": "D1:vote:P1->P7"
    }
  ],
  "votes_against_selected_player": [
    {
      "phase_id": "D1",
      "voter": "P2",
      "target": "P1",
      "evidence_ref": "D1:vote:P2->P1"
    },
    {
      "phase_id": "D1",
      "voter": "P7",
      "target": "P1",
      "evidence_ref": "D1:vote:P7->P1"
    }
  ],
  "identity_claims_involving_selected_player": [
    {
      "phase_id": "D1",
      "content": "警上 P1 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P1；随后 P1 当选警长。",
      "evidence_ref": "D1:public_event"
    },
    {
      "phase_id": "D1",
      "actor": "P1",
      "speech_summary": "P1 接住前面的问题，明确说自己暂时站 公开起跳更完整的一边，理由是验人顺序和后续安排更连贯。（D1 第9位发言）",
      "evidence_ref": "D1:speech:P1"
    }
  ],
  "deaths_or_exiles_involving_selected_player": [
    {
      "phase_id": "N1",
      "type": "public_death",
      "death_type": "night_kill",
      "content": "夜里 P1 死亡，警徽移交 P6。",
      "evidence_ref": "N1:death:P1"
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
        "player": "P7",
        "death_type": "day_exile",
        "phase_id": "D1"
      },
      "votes": {
        "P1": "P7",
        "P2": "P1",
        "P3": "P7",
        "P4": "P7",
        "P5": "P7",
        "P6": "P7",
        "P7": "P1",
        "P8": "P7",
        "P9": "P7"
      },
      "last_words": [
        {
          "player": "P7",
          "content": "P7 遗言说警长归票太快，要求后面看跟票最顺的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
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
        "P3",
        "P4",
        "P5",
        "P6",
        "P8",
        "P9"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P1",
          "death_type": "night_kill",
          "content": "夜里 P1 死亡，警徽移交 P6。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P8",
        "P9"
      ]
    },
    {
      "phase_id": "D2",
      "phase_type": "day",
      "alive_players_before": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P8",
        "P9"
      ],
      "speech_order": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P8",
        "P9",
        "P6"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P8",
        "death_type": "day_exile",
        "phase_id": "D2"
      },
      "votes": {
        "P2": "P6",
        "P3": "P8",
        "P4": "P8",
        "P5": "P8",
        "P6": "P8",
        "P8": "P6",
        "P9": "P8"
      },
      "last_words": [
        {
          "player": "P8",
          "content": "P8 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P9"
      ]
    },
    {
      "phase_id": "N2",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P9"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P4",
          "death_type": "night_kill",
          "content": "夜里 P4 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P2",
        "P3",
        "P5",
        "P6",
        "P9"
      ]
    },
    {
      "phase_id": "D3",
      "phase_type": "day",
      "alive_players_before": [
        "P2",
        "P3",
        "P5",
        "P6",
        "P9"
      ],
      "speech_order": [
        "P2",
        "P3",
        "P5",
        "P9",
        "P6"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P2",
        "death_type": "day_exile",
        "phase_id": "D3"
      },
      "votes": {
        "P2": "P6",
        "P3": "P2",
        "P5": "P2",
        "P6": "P2",
        "P9": "P2"
      },
      "last_words": [
        {
          "player": "P2",
          "content": "P2 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P3",
        "P5",
        "P6",
        "P9"
      ]
    },
    {
      "phase_id": "END",
      "phase_type": "game_end",
      "alive_players_before": [
        "P3",
        "P5",
        "P6",
        "P9"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P3",
        "P5",
        "P6",
        "P9"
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
    }
  ],
  "evidence_refs": [
    "D1:speech:P1",
    "D1:vote:P1->P7",
    "D1:vote:P2->P1",
    "D1:vote:P7->P1",
    "N1:death:P1"
  ],
  "public_text_summary": "第零夜平安夜。 警上 P1 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P1；随后 P1 当选警长。 P2：P2 给出狼坑判断：P7 和刚才轻轻带过问题的位置不能同时放下。（D1 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D1 第2位发言） P4：P4 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D1 第3位发言） P5：P5 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D1 第4位发言） P6：P6 作为末置位收束：今天先处理 P7，明天优先检查谁在这个压力点上顺水推舟。（D1 第5位发言） P7：P7 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D1 第6位发言） P8：P8 追问 P7：你刚才只说别人像狼，但没有讲自己认哪边，这个缺口必须补。（D1 第7位发言） P9：P9 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D1 第8位发言） P1：P1 接住前面的问题，明确说自己暂时站 公开起跳更完整的一边，理由是验人顺序和后续安排更连贯。（D1 第9位发言） 投票时 P1、P3、P4、P5、P6、P8、P9 投 P7；P2、P7 投 P1。 P7 被放逐出局。 P7 遗言：P7 遗言说警长归票太快，要求后面看跟票最顺的人。 夜里 P1 死亡，警徽移交 P6。 P2：P2 给出狼坑判断：P8 和刚才轻轻带过问题的位置不能同时放下。（D2 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D2 第2位发言） P4：P4 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D2 第3位发言） P5：P5 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D2 第4位发言） P8：P8 指出集体施压风险：如果末置位突然统一打 P8，明天要优先查这些态度的来路。（D2 第5位发言） P9：P9 先声明自己今天的目标：不急着定死身份，先要求 P8 解释上一轮为什么把压力转到别人身上。（D2 第6位发言） P6：P6 先声明自己今天的目标：不急着定死身份，先要求 P8 解释上一轮为什么把压力转到别人身上。（D2 第7位发言） 投票时 P2、P8 投 P6；P3、P4、P5、P6、P9 投 P8。 P8 被放逐出局。 P8 遗言：P8 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 夜里 P4 死亡。 P2：P2 给出狼坑判断：P2 和刚才轻轻带过问题的位置不能同时放下。（D3 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D3 第2位发言） P5：P5 先声明自己今天的目标：不急着定死身份，先要求 P2 解释上一轮为什么把压力转到别人身上。（D3 第3位发言） P9：P9 作为末置位收束：今天先处理 P2，明天优先检查谁在这个压力点上顺水推舟。（D3 第4位发言） P6：P6 作为末置位收束：今天先处理 P2，明天优先检查谁在这个压力点上顺水推舟。（D3 第5位发言） 投票时 P2 投 P6；P3、P5、P6、P9 投 P2。 P2 被放逐出局。 P2 遗言：P2 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 游戏结束，好人阵营获胜，原因是狼人全部出局。",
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

### pending_analysis_boot_v1_003_9p_standard_good_win_P2 · P2

```json
{
  "task_id": "pending_analysis_boot_v1_003_9p_standard_good_win_P2",
  "game_id": "boot_v1_003_9p_standard_good_win",
  "selected_player": "P2",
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
      "actor": "P2",
      "speech_summary": "P2 给出狼坑判断：P7 和刚才轻轻带过问题的位置不能同时放下。（D1 第1位发言）",
      "evidence_ref": "D1:speech:P2"
    },
    {
      "phase_id": "D2",
      "actor": "P2",
      "speech_summary": "P2 给出狼坑判断：P8 和刚才轻轻带过问题的位置不能同时放下。（D2 第1位发言）",
      "evidence_ref": "D2:speech:P2"
    },
    {
      "phase_id": "D3",
      "actor": "P2",
      "speech_summary": "P2 给出狼坑判断：P2 和刚才轻轻带过问题的位置不能同时放下。（D3 第1位发言）",
      "evidence_ref": "D3:speech:P2"
    }
  ],
  "selected_player_votes": [
    {
      "phase_id": "D1",
      "voter": "P2",
      "target": "P1",
      "evidence_ref": "D1:vote:P2->P1"
    },
    {
      "phase_id": "D2",
      "voter": "P2",
      "target": "P6",
      "evidence_ref": "D2:vote:P2->P6"
    },
    {
      "phase_id": "D3",
      "voter": "P2",
      "target": "P6",
      "evidence_ref": "D3:vote:P2->P6"
    }
  ],
  "votes_against_selected_player": [
    {
      "phase_id": "D3",
      "voter": "P3",
      "target": "P2",
      "evidence_ref": "D3:vote:P3->P2"
    },
    {
      "phase_id": "D3",
      "voter": "P5",
      "target": "P2",
      "evidence_ref": "D3:vote:P5->P2"
    },
    {
      "phase_id": "D3",
      "voter": "P6",
      "target": "P2",
      "evidence_ref": "D3:vote:P6->P2"
    },
    {
      "phase_id": "D3",
      "voter": "P9",
      "target": "P2",
      "evidence_ref": "D3:vote:P9->P2"
    }
  ],
  "identity_claims_involving_selected_player": [
    {
      "phase_id": "D3",
      "actor": "P5",
      "speech_summary": "P5 先声明自己今天的目标：不急着定死身份，先要求 P2 解释上一轮为什么把压力转到别人身上。（D3 第3位发言）",
      "evidence_ref": "D3:speech:P5"
    }
  ],
  "deaths_or_exiles_involving_selected_player": [
    {
      "phase_id": "D3",
      "type": "exile",
      "death_type": "day_exile",
      "evidence_ref": "D3:exile:P2"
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
        "player": "P7",
        "death_type": "day_exile",
        "phase_id": "D1"
      },
      "votes": {
        "P1": "P7",
        "P2": "P1",
        "P3": "P7",
        "P4": "P7",
        "P5": "P7",
        "P6": "P7",
        "P7": "P1",
        "P8": "P7",
        "P9": "P7"
      },
      "last_words": [
        {
          "player": "P7",
          "content": "P7 遗言说警长归票太快，要求后面看跟票最顺的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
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
        "P3",
        "P4",
        "P5",
        "P6",
        "P8",
        "P9"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P1",
          "death_type": "night_kill",
          "content": "夜里 P1 死亡，警徽移交 P6。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P8",
        "P9"
      ]
    },
    {
      "phase_id": "D2",
      "phase_type": "day",
      "alive_players_before": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P8",
        "P9"
      ],
      "speech_order": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P8",
        "P9",
        "P6"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P8",
        "death_type": "day_exile",
        "phase_id": "D2"
      },
      "votes": {
        "P2": "P6",
        "P3": "P8",
        "P4": "P8",
        "P5": "P8",
        "P6": "P8",
        "P8": "P6",
        "P9": "P8"
      },
      "last_words": [
        {
          "player": "P8",
          "content": "P8 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P9"
      ]
    },
    {
      "phase_id": "N2",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P9"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P4",
          "death_type": "night_kill",
          "content": "夜里 P4 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P2",
        "P3",
        "P5",
        "P6",
        "P9"
      ]
    },
    {
      "phase_id": "D3",
      "phase_type": "day",
      "alive_players_before": [
        "P2",
        "P3",
        "P5",
        "P6",
        "P9"
      ],
      "speech_order": [
        "P2",
        "P3",
        "P5",
        "P9",
        "P6"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P2",
        "death_type": "day_exile",
        "phase_id": "D3"
      },
      "votes": {
        "P2": "P6",
        "P3": "P2",
        "P5": "P2",
        "P6": "P2",
        "P9": "P2"
      },
      "last_words": [
        {
          "player": "P2",
          "content": "P2 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P3",
        "P5",
        "P6",
        "P9"
      ]
    },
    {
      "phase_id": "END",
      "phase_type": "game_end",
      "alive_players_before": [
        "P3",
        "P5",
        "P6",
        "P9"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P3",
        "P5",
        "P6",
        "P9"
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
    }
  ],
  "evidence_refs": [
    "D1:speech:P2",
    "D1:vote:P2->P1",
    "D2:speech:P2",
    "D2:vote:P2->P6",
    "D3:speech:P2",
    "D3:speech:P5"
  ],
  "public_text_summary": "第零夜平安夜。 警上 P1 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P1；随后 P1 当选警长。 P2：P2 给出狼坑判断：P7 和刚才轻轻带过问题的位置不能同时放下。（D1 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D1 第2位发言） P4：P4 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D1 第3位发言） P5：P5 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D1 第4位发言） P6：P6 作为末置位收束：今天先处理 P7，明天优先检查谁在这个压力点上顺水推舟。（D1 第5位发言） P7：P7 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D1 第6位发言） P8：P8 追问 P7：你刚才只说别人像狼，但没有讲自己认哪边，这个缺口必须补。（D1 第7位发言） P9：P9 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D1 第8位发言） P1：P1 接住前面的问题，明确说自己暂时站 公开起跳更完整的一边，理由是验人顺序和后续安排更连贯。（D1 第9位发言） 投票时 P1、P3、P4、P5、P6、P8、P9 投 P7；P2、P7 投 P1。 P7 被放逐出局。 P7 遗言：P7 遗言说警长归票太快，要求后面看跟票最顺的人。 夜里 P1 死亡，警徽移交 P6。 P2：P2 给出狼坑判断：P8 和刚才轻轻带过问题的位置不能同时放下。（D2 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D2 第2位发言） P4：P4 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D2 第3位发言） P5：P5 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D2 第4位发言） P8：P8 指出集体施压风险：如果末置位突然统一打 P8，明天要优先查这些态度的来路。（D2 第5位发言） P9：P9 先声明自己今天的目标：不急着定死身份，先要求 P8 解释上一轮为什么把压力转到别人身上。（D2 第6位发言） P6：P6 先声明自己今天的目标：不急着定死身份，先要求 P8 解释上一轮为什么把压力转到别人身上。（D2 第7位发言） 投票时 P2、P8 投 P6；P3、P4、P5、P6、P9 投 P8。 P8 被放逐出局。 P8 遗言：P8 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 夜里 P4 死亡。 P2：P2 给出狼坑判断：P2 和刚才轻轻带过问题的位置不能同时放下。（D3 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D3 第2位发言） P5：P5 先声明自己今天的目标：不急着定死身份，先要求 P2 解释上一轮为什么把压力转到别人身上。（D3 第3位发言） P9：P9 作为末置位收束：今天先处理 P2，明天优先检查谁在这个压力点上顺水推舟。（D3 第4位发言） P6：P6 作为末置位收束：今天先处理 P2，明天优先检查谁在这个压力点上顺水推舟。（D3 第5位发言） 投票时 P2 投 P6；P3、P5、P6、P9 投 P2。 P2 被放逐出局。 P2 遗言：P2 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 游戏结束，好人阵营获胜，原因是狼人全部出局。",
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

### pending_analysis_boot_v1_003_9p_standard_good_win_P5 · P5

```json
{
  "task_id": "pending_analysis_boot_v1_003_9p_standard_good_win_P5",
  "game_id": "boot_v1_003_9p_standard_good_win",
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
      "speech_summary": "P5 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D1 第4位发言）",
      "evidence_ref": "D1:speech:P5"
    },
    {
      "phase_id": "D2",
      "actor": "P5",
      "speech_summary": "P5 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D2 第4位发言）",
      "evidence_ref": "D2:speech:P5"
    },
    {
      "phase_id": "D3",
      "actor": "P5",
      "speech_summary": "P5 先声明自己今天的目标：不急着定死身份，先要求 P2 解释上一轮为什么把压力转到别人身上。（D3 第3位发言）",
      "evidence_ref": "D3:speech:P5"
    }
  ],
  "selected_player_votes": [
    {
      "phase_id": "D1",
      "voter": "P5",
      "target": "P7",
      "evidence_ref": "D1:vote:P5->P7"
    },
    {
      "phase_id": "D2",
      "voter": "P5",
      "target": "P8",
      "evidence_ref": "D2:vote:P5->P8"
    },
    {
      "phase_id": "D3",
      "voter": "P5",
      "target": "P2",
      "evidence_ref": "D3:vote:P5->P2"
    }
  ],
  "votes_against_selected_player": [],
  "identity_claims_involving_selected_player": [
    {
      "phase_id": "D1",
      "content": "警上 P1 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P1；随后 P1 当选警长。",
      "evidence_ref": "D1:public_event"
    },
    {
      "phase_id": "D1",
      "actor": "P5",
      "speech_summary": "P5 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D1 第4位发言）",
      "evidence_ref": "D1:speech:P5"
    },
    {
      "phase_id": "D2",
      "actor": "P5",
      "speech_summary": "P5 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D2 第4位发言）",
      "evidence_ref": "D2:speech:P5"
    },
    {
      "phase_id": "D3",
      "actor": "P5",
      "speech_summary": "P5 先声明自己今天的目标：不急着定死身份，先要求 P2 解释上一轮为什么把压力转到别人身上。（D3 第3位发言）",
      "evidence_ref": "D3:speech:P5"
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
        "player": "P7",
        "death_type": "day_exile",
        "phase_id": "D1"
      },
      "votes": {
        "P1": "P7",
        "P2": "P1",
        "P3": "P7",
        "P4": "P7",
        "P5": "P7",
        "P6": "P7",
        "P7": "P1",
        "P8": "P7",
        "P9": "P7"
      },
      "last_words": [
        {
          "player": "P7",
          "content": "P7 遗言说警长归票太快，要求后面看跟票最顺的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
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
        "P3",
        "P4",
        "P5",
        "P6",
        "P8",
        "P9"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P1",
          "death_type": "night_kill",
          "content": "夜里 P1 死亡，警徽移交 P6。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P8",
        "P9"
      ]
    },
    {
      "phase_id": "D2",
      "phase_type": "day",
      "alive_players_before": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P8",
        "P9"
      ],
      "speech_order": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P8",
        "P9",
        "P6"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P8",
        "death_type": "day_exile",
        "phase_id": "D2"
      },
      "votes": {
        "P2": "P6",
        "P3": "P8",
        "P4": "P8",
        "P5": "P8",
        "P6": "P8",
        "P8": "P6",
        "P9": "P8"
      },
      "last_words": [
        {
          "player": "P8",
          "content": "P8 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P9"
      ]
    },
    {
      "phase_id": "N2",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P3",
        "P4",
        "P5",
        "P6",
        "P9"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [
        {
          "player": "P4",
          "death_type": "night_kill",
          "content": "夜里 P4 死亡。"
        }
      ],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P2",
        "P3",
        "P5",
        "P6",
        "P9"
      ]
    },
    {
      "phase_id": "D3",
      "phase_type": "day",
      "alive_players_before": [
        "P2",
        "P3",
        "P5",
        "P6",
        "P9"
      ],
      "speech_order": [
        "P2",
        "P3",
        "P5",
        "P9",
        "P6"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P2",
        "death_type": "day_exile",
        "phase_id": "D3"
      },
      "votes": {
        "P2": "P6",
        "P3": "P2",
        "P5": "P2",
        "P6": "P2",
        "P9": "P2"
      },
      "last_words": [
        {
          "player": "P2",
          "content": "P2 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"
        }
      ],
      "alive_players_after": [
        "P3",
        "P5",
        "P6",
        "P9"
      ]
    },
    {
      "phase_id": "END",
      "phase_type": "game_end",
      "alive_players_before": [
        "P3",
        "P5",
        "P6",
        "P9"
      ],
      "speech_order": [],
      "public_events": [],
      "public_deaths": [],
      "exile": null,
      "votes": {},
      "last_words": [],
      "alive_players_after": [
        "P3",
        "P5",
        "P6",
        "P9"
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
    }
  ],
  "evidence_refs": [
    "D1:speech:P5",
    "D1:vote:P5->P7",
    "D2:speech:P5",
    "D2:vote:P5->P8",
    "D3:speech:P5",
    "D3:vote:P5->P2"
  ],
  "public_text_summary": "第零夜平安夜。 警上 P1 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P1；随后 P1 当选警长。 P2：P2 给出狼坑判断：P7 和刚才轻轻带过问题的位置不能同时放下。（D1 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D1 第2位发言） P4：P4 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D1 第3位发言） P5：P5 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D1 第4位发言） P6：P6 作为末置位收束：今天先处理 P7，明天优先检查谁在这个压力点上顺水推舟。（D1 第5位发言） P7：P7 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D1 第6位发言） P8：P8 追问 P7：你刚才只说别人像狼，但没有讲自己认哪边，这个缺口必须补。（D1 第7位发言） P9：P9 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D1 第8位发言） P1：P1 接住前面的问题，明确说自己暂时站 公开起跳更完整的一边，理由是验人顺序和后续安排更连贯。（D1 第9位发言） 投票时 P1、P3、P4、P5、P6、P8、P9 投 P7；P2、P7 投 P1。 P7 被放逐出局。 P7 遗言：P7 遗言说警长归票太快，要求后面看跟票最顺的人。 夜里 P1 死亡，警徽移交 P6。 P2：P2 给出狼坑判断：P8 和刚才轻轻带过问题的位置不能同时放下。（D2 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D2 第2位发言） P4：P4 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D2 第3位发言） P5：P5 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D2 第4位发言） P8：P8 指出集体施压风险：如果末置位突然统一打 P8，明天要优先查这些态度的来路。（D2 第5位发言） P9：P9 先声明自己今天的目标：不急着定死身份，先要求 P8 解释上一轮为什么把压力转到别人身上。（D2 第6位发言） P6：P6 先声明自己今天的目标：不急着定死身份，先要求 P8 解释上一轮为什么把压力转到别人身上。（D2 第7位发言） 投票时 P2、P8 投 P6；P3、P4、P5、P6、P9 投 P8。 P8 被放逐出局。 P8 遗言：P8 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 夜里 P4 死亡。 P2：P2 给出狼坑判断：P2 和刚才轻轻带过问题的位置不能同时放下。（D3 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D3 第2位发言） P5：P5 先声明自己今天的目标：不急着定死身份，先要求 P2 解释上一轮为什么把压力转到别人身上。（D3 第3位发言） P9：P9 作为末置位收束：今天先处理 P2，明天优先检查谁在这个压力点上顺水推舟。（D3 第4位发言） P6：P6 作为末置位收束：今天先处理 P2，明天优先检查谁在这个压力点上顺水推舟。（D3 第5位发言） 投票时 P2 投 P6；P3、P5、P6、P9 投 P2。 P2 被放逐出局。 P2 遗言：P2 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 游戏结束，好人阵营获胜，原因是狼人全部出局。",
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

### pending_analysis_boot_v1_004_9p_standard_wolf_win_P1 · P1

```json
{
  "task_id": "pending_analysis_boot_v1_004_9p_standard_wolf_win_P1",
  "game_id": "boot_v1_004_9p_standard_wolf_win",
  "selected_player": "P1",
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
      "actor": "P1",
      "speech_summary": "P1 接住前面的问题，明确说自己暂时站 公开起跳更完整的一边，理由是验人顺序和后续安排更连贯。（D1 第9位发言）",
      "evidence_ref": "D1:speech:P1"
    }
  ],
  "selected_player_votes": [
    {
      "phase_id": "D1",
      "voter": "P1",
      "target": "P3",
      "evidence_ref": "D1:vote:P1->P3"
    }
  ],
  "votes_against_selected_player": [
    {
      "phase_id": "D1",
      "voter": "P2",
      "target": "P1",
      "evidence_ref": "D1:vote:P2->P1"
    },
    {
      "phase_id": "D1",
      "voter": "P3",
      "target": "P1",
      "evidence_ref": "D1:vote:P3->P1"
    }
  ],
  "identity_claims_involving_selected_player": [
    {
      "phase_id": "D1",
      "content": "警上 P1 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P1；随后 P1 当选警长。",
      "evidence_ref": "D1:public_event"
    },
    {
      "phase_id": "D1",
      "actor": "P1",
      "speech_summary": "P1 接住前面的问题，明确说自己暂时站 公开起跳更完整的一边，理由是验人顺序和后续安排更连贯。（D1 第9位发言）",
      "evidence_ref": "D1:speech:P1"
    }
  ],
  "deaths_or_exiles_involving_selected_player": [
    {
      "phase_id": "N1",
      "type": "public_death",
      "death_type": "night_kill",
      "content": "夜里 P1 死亡，警徽移交 P8。",
      "evidence_ref": "N1:death:P1"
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
    "D1:speech:P1",
    "D1:vote:P1->P3",
    "D1:vote:P2->P1",
    "D1:vote:P3->P1",
    "N1:death:P1"
  ],
  "public_text_summary": "第零夜平安夜。 警上 P1 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P1；随后 P1 当选警长。 P2：P2 给出狼坑判断：P3 和刚才轻轻带过问题的位置不能同时放下。（D1 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D1 第2位发言） P4：P4 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D1 第3位发言） P5：P5 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D1 第4位发言） P6：P6 作为末置位收束：今天先处理 P3，明天优先检查谁在这个压力点上顺水推舟。（D1 第5位发言） P7：P7 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D1 第6位发言） P8：P8 追问 P3：你刚才只说别人像狼，但没有讲自己认哪边，这个缺口必须补。（D1 第7位发言） P9：P9 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D1 第8位发言） P1：P1 接住前面的问题，明确说自己暂时站 公开起跳更完整的一边，理由是验人顺序和后续安排更连贯。（D1 第9位发言） 投票时 P1、P4、P5、P6、P7、P8、P9 投 P3；P2、P3 投 P1。 P3 被放逐出局。 P3 遗言：P3 遗言说警长归票太快，要求后面看跟票最顺的人。 夜里 P1 死亡，警徽移交 P8。 P6 出局后警徽移交 P2。 P2：P2 给出狼坑判断：P6 和刚才轻轻带过问题的位置不能同时放下。（D2 第1位发言） P4：P4 指出集体施压风险：如果末置位突然统一打 P6，明天要优先查这些态度的来路。（D2 第2位发言） P5：P5 先声明自己今天的目标：不急着定死身份，先要求 P6 解释上一轮为什么把压力转到别人身上。（D2 第3位发言） P6：P6 给出狼坑判断：P6 和刚才轻轻带过问题的位置不能同时放下。（D2 第4位发言） P7：P7 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D2 第5位发言） P9：P9 先声明自己今天的目标：不急着定死身份，先要求 P6 解释上一轮为什么把压力转到别人身上。（D2 第6位发言） P8：P8 追问 P6：你刚才只说别人像狼，但没有讲自己认哪边，这个缺口必须补。（D2 第7位发言） 投票时 P2、P4、P5、P6、P7、P8、P9 投 P6。 P6 被放逐出局。 P6 遗言：P6 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 夜里 P5 死亡。 P2：P2 给出狼坑判断：P9 和刚才轻轻带过问题的位置不能同时放下。（D3 第1位发言） P4：P4 指出集体施压风险：如果末置位突然统一打 P9，明天要优先查这些态度的来路。（D3 第2位发言） P7：P7 追问 P9：你刚才只说别人像狼，但没有讲自己认哪边，这个缺口必须补。（D3 第3位发言） P9：P9 作为末置位收束：今天先处理 P9，明天优先检查谁在这个压力点上顺水推舟。（D3 第4位发言） P8：P8 指出集体施压风险：如果末置位突然统一打 P9，明天要优先查这些态度的来路。（D3 第5位发言） 投票时 P2、P4、P7、P8 投 P9；P9 投 P2。 P9 被放逐出局。 P9 遗言：P9 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 游戏结束，狼人阵营获胜，原因是平民边被清空。",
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

