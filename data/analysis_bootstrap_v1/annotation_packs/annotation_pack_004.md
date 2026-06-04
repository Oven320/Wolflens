# WolfLens Bootstrap 标注包 004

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

### pending_analysis_boot_v1_006_12p_standard_wolf_win_P2 · P2

```json
{
  "task_id": "pending_analysis_boot_v1_006_12p_standard_wolf_win_P2",
  "game_id": "boot_v1_006_12p_standard_wolf_win",
  "selected_player": "P2",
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
      "actor": "P2",
      "speech_summary": "P2 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D1 第12位发言）",
      "evidence_ref": "D1:speech:P2"
    },
    {
      "phase_id": "D2",
      "actor": "P2",
      "speech_summary": "P2 讨论技能牌是否该跳，认为现在只有能改变轮次的信息才值得公开。（D2 第10位发言）",
      "evidence_ref": "D2:speech:P2"
    },
    {
      "phase_id": "D3",
      "actor": "P2",
      "speech_summary": "P2 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D3 第8位发言）",
      "evidence_ref": "D3:speech:P2"
    },
    {
      "phase_id": "D4",
      "actor": "P2",
      "speech_summary": "P2 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D4 第6位发言）",
      "evidence_ref": "D4:speech:P2"
    }
  ],
  "selected_player_votes": [
    {
      "phase_id": "D1",
      "voter": "P2",
      "target": "P6",
      "evidence_ref": "D1:vote:P2->P6"
    },
    {
      "phase_id": "D2",
      "voter": "P2",
      "target": "P1",
      "evidence_ref": "D2:vote:P2->P1"
    },
    {
      "phase_id": "D3",
      "voter": "P2",
      "target": "P10",
      "evidence_ref": "D3:vote:P2->P10"
    },
    {
      "phase_id": "D4",
      "voter": "P2",
      "target": "P11",
      "evidence_ref": "D4:vote:P2->P11"
    }
  ],
  "votes_against_selected_player": [
    {
      "phase_id": "D1",
      "voter": "P1",
      "target": "P2",
      "evidence_ref": "D1:vote:P1->P2"
    },
    {
      "phase_id": "D1",
      "voter": "P3",
      "target": "P2",
      "evidence_ref": "D1:vote:P3->P2"
    },
    {
      "phase_id": "D1",
      "voter": "P6",
      "target": "P2",
      "evidence_ref": "D1:vote:P6->P2"
    },
    {
      "phase_id": "D2",
      "voter": "P1",
      "target": "P2",
      "evidence_ref": "D2:vote:P1->P2"
    },
    {
      "phase_id": "D3",
      "voter": "P4",
      "target": "P2",
      "evidence_ref": "D3:vote:P4->P2"
    },
    {
      "phase_id": "D3",
      "voter": "P10",
      "target": "P2",
      "evidence_ref": "D3:vote:P10->P2"
    },
    {
      "phase_id": "D4",
      "voter": "P11",
      "target": "P2",
      "evidence_ref": "D4:vote:P11->P2"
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
      "actor": "P2",
      "speech_summary": "P2 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D1 第12位发言）",
      "evidence_ref": "D1:speech:P2"
    },
    {
      "phase_id": "D2",
      "actor": "P2",
      "speech_summary": "P2 讨论技能牌是否该跳，认为现在只有能改变轮次的信息才值得公开。（D2 第10位发言）",
      "evidence_ref": "D2:speech:P2"
    },
    {
      "phase_id": "D3",
      "actor": "P2",
      "speech_summary": "P2 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D3 第8位发言）",
      "evidence_ref": "D3:speech:P2"
    }
  ],
  "deaths_or_exiles_involving_selected_player": [
    {
      "phase_id": "N4",
      "type": "public_death",
      "death_type": "night_kill",
      "content": "夜里 P2 死亡。",
      "evidence_ref": "N4:death:P2"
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
        "player": "P6",
        "death_type": "day_exile",
        "phase_id": "D1"
      },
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
      "last_words": [
        {
          "player": "P6",
          "content": "P6 遗言说警长归票太快，要求后面看跟票最顺的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P4",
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
        "P4",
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
        "P4",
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
        "P4",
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
        "P4",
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
        "player": "P1",
        "death_type": "day_exile",
        "phase_id": "D2"
      },
      "votes": {
        "P1": "P2",
        "P2": "P1",
        "P4": "P1",
        "P5": "P1",
        "P7": "P1",
        "P8": "P1",
        "P9": "P1",
        "P10": "P1",
        "P11": "P1",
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
        "P4",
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
      "phase_id": "N2",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P4",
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
        "P2",
        "P4",
        "P5",
        "P8",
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
        "P2",
        "P4",
        "P5",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P4",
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
        "player": "P10",
        "death_type": "day_exile",
        "phase_id": "D3"
      },
      "votes": {
        "P2": "P10",
        "P4": "P2",
        "P5": "P10",
        "P8": "P10",
        "P9": "P10",
        "P10": "P2",
        "P11": "P10",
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
        "P4",
        "P5",
        "P8",
        "P9",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "N3",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P4",
        "P5",
        "P8",
        "P9",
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
        "P2",
        "P4",
        "P5",
        "P8",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "D4",
      "phase_type": "day",
      "alive_players_before": [
        "P2",
        "P4",
        "P5",
        "P8",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P4",
        "P5",
        "P8",
        "P11",
        "P12",
        "P2"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P11",
        "death_type": "day_exile",
        "phase_id": "D4"
      },
      "votes": {
        "P2": "P11",
        "P4": "P11",
        "P5": "P11",
        "P8": "P11",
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
        "P2",
        "P4",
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
        "P4",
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
        "P4",
        "P5",
        "P8",
        "P12"
      ]
    },
    {
      "phase_id": "END",
      "phase_type": "game_end",
      "alive_players_before": [
        "P4",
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
        "P4",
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
    }
  ],
  "evidence_refs": [
    "D1:speech:P2",
    "D1:vote:P1->P2",
    "D1:vote:P2->P6",
    "D1:vote:P3->P2",
    "D1:vote:P6->P2",
    "D2:speech:P2"
  ],
  "public_text_summary": "第零夜平安夜。 警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。 P1：P1 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D1 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D1 第2位发言） P4：P4 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D1 第3位发言） P5：P5 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D1 第4位发言） P6：P6 作为末置位收束：今天先处理 P6，明天优先检查谁在这个压力点上顺水推舟。（D1 第5位发言） P7：P7 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D1 第6位发言） P8：P8 追问 P6：你刚才只说别人像狼，但没有讲自己认哪边，这个缺口必须补。（D1 第7位发言） P9：P9 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D1 第8位发言） P10：P10 遗言式地补充自己的判断标准：先看身份声明是否自洽，再看票型有没有集体转向。（D1 第9位发言） P11：P11 接住前面的问题，明确说自己暂时站 公开起跳更完整的一边，理由是验人顺序和后续安排更连贯。（D1 第10位发言） P12：P12 讨论技能牌是否该跳，认为现在只有能改变轮次的信息才值得公开。（D1 第11位发言） P2：P2 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D1 第12位发言） 投票时 P1、P3、P6 投 P2；P2、P4、P5、P7、P8、P9、P10、P11、P12 投 P6。 P6 被放逐出局。 P6 遗言：P6 遗言说警长归票太快，要求后面看跟票最顺的人。 夜里 P3 死亡。 P1：P1 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D2 第1位发言） P4：P4 指出集体施压风险：如果末置位突然统一打 P1，明天要优先查这些态度的来路。（D2 第2位发言） P5：P5 先声明自己今天的目标：不急着定死身份，先要求 P1 解释上一轮为什么把压力转到别人身上。（D2 第3位发言） P7：P7 讨论技能牌是否该跳，认为现在只有能改变轮次的信息才值得公开。（D2 第4位发言） P8：P8 指出集体施压风险：如果末置位突然统一打 P1，明天要优先查这些态度的来路。（D2 第5位发言） P9：P9 先声明自己今天的目标：不急着定死身份，先要求 P1 解释上一轮为什么把压力转到别人身上。（D2 第6位发言） P10：P10 给出狼坑判断：P1 和刚才轻轻带过问题的位置不能同时放下。（D2 第7位发言） P11：P11 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D2 第8位发言） P12：P12 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D2 第9位发言） P2：P2 讨论技能牌是否该跳，认为现在只有能改变轮次的信息才值得公开。（D2 第10位发言） 投票时 P1 投 P2；P2、P4、P5、P7、P8、P9、P10、P11、P12 投 P1。 P1 被放逐出局。 P1 遗言：P1 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 夜里 P7 死亡。 P4：P4 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D3 第1位发言） P5：P5 遗言式地补充自己的判断标准：先看身份声明是否自洽，再看票型有没有集体转向。（D3 第2位发言） P8：P8 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D3 第3位发言） P9：P9 作为末置位收束：今天先处理 P10，明天优先检查谁在这个压力点上顺水推舟。（D3 第4位发言） P10：P10 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D3 第5位发言） P11：P11 追问 P10：你刚才只说别人像狼，但没有讲自己认哪边，这个缺口必须补。（D3 第6位发言） P12：P12 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D3 第7位发言） P2：P2...",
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

### pending_analysis_boot_v1_006_12p_standard_wolf_win_P4 · P4

```json
{
  "task_id": "pending_analysis_boot_v1_006_12p_standard_wolf_win_P4",
  "game_id": "boot_v1_006_12p_standard_wolf_win",
  "selected_player": "P4",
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
      "actor": "P4",
      "speech_summary": "P4 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D1 第3位发言）",
      "evidence_ref": "D1:speech:P4"
    },
    {
      "phase_id": "D2",
      "actor": "P4",
      "speech_summary": "P4 指出集体施压风险：如果末置位突然统一打 P1，明天要优先查这些态度的来路。（D2 第2位发言）",
      "evidence_ref": "D2:speech:P4"
    },
    {
      "phase_id": "D3",
      "actor": "P4",
      "speech_summary": "P4 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D3 第1位发言）",
      "evidence_ref": "D3:speech:P4"
    },
    {
      "phase_id": "D4",
      "actor": "P4",
      "speech_summary": "P4 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D4 第1位发言）",
      "evidence_ref": "D4:speech:P4"
    }
  ],
  "selected_player_votes": [
    {
      "phase_id": "D1",
      "voter": "P4",
      "target": "P6",
      "evidence_ref": "D1:vote:P4->P6"
    },
    {
      "phase_id": "D2",
      "voter": "P4",
      "target": "P1",
      "evidence_ref": "D2:vote:P4->P1"
    },
    {
      "phase_id": "D3",
      "voter": "P4",
      "target": "P2",
      "evidence_ref": "D3:vote:P4->P2"
    },
    {
      "phase_id": "D4",
      "voter": "P4",
      "target": "P11",
      "evidence_ref": "D4:vote:P4->P11"
    }
  ],
  "votes_against_selected_player": [],
  "identity_claims_involving_selected_player": [
    {
      "phase_id": "D1",
      "content": "警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。",
      "evidence_ref": "D1:public_event"
    },
    {
      "phase_id": "D1",
      "actor": "P4",
      "speech_summary": "P4 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D1 第3位发言）",
      "evidence_ref": "D1:speech:P4"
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
        "警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。"
      ],
      "public_deaths": [],
      "exile": {
        "player": "P6",
        "death_type": "day_exile",
        "phase_id": "D1"
      },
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
      "last_words": [
        {
          "player": "P6",
          "content": "P6 遗言说警长归票太快，要求后面看跟票最顺的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P4",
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
        "P4",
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
        "P4",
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
        "P4",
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
        "P4",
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
        "player": "P1",
        "death_type": "day_exile",
        "phase_id": "D2"
      },
      "votes": {
        "P1": "P2",
        "P2": "P1",
        "P4": "P1",
        "P5": "P1",
        "P7": "P1",
        "P8": "P1",
        "P9": "P1",
        "P10": "P1",
        "P11": "P1",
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
        "P4",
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
      "phase_id": "N2",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P4",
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
        "P2",
        "P4",
        "P5",
        "P8",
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
        "P2",
        "P4",
        "P5",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P4",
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
        "player": "P10",
        "death_type": "day_exile",
        "phase_id": "D3"
      },
      "votes": {
        "P2": "P10",
        "P4": "P2",
        "P5": "P10",
        "P8": "P10",
        "P9": "P10",
        "P10": "P2",
        "P11": "P10",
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
        "P4",
        "P5",
        "P8",
        "P9",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "N3",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P4",
        "P5",
        "P8",
        "P9",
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
        "P2",
        "P4",
        "P5",
        "P8",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "D4",
      "phase_type": "day",
      "alive_players_before": [
        "P2",
        "P4",
        "P5",
        "P8",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P4",
        "P5",
        "P8",
        "P11",
        "P12",
        "P2"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P11",
        "death_type": "day_exile",
        "phase_id": "D4"
      },
      "votes": {
        "P2": "P11",
        "P4": "P11",
        "P5": "P11",
        "P8": "P11",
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
        "P2",
        "P4",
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
        "P4",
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
        "P4",
        "P5",
        "P8",
        "P12"
      ]
    },
    {
      "phase_id": "END",
      "phase_type": "game_end",
      "alive_players_before": [
        "P4",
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
        "P4",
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
    }
  ],
  "evidence_refs": [
    "D1:speech:P4",
    "D1:vote:P4->P6",
    "D2:speech:P4",
    "D2:vote:P4->P1",
    "D3:speech:P4",
    "D3:vote:P4->P2"
  ],
  "public_text_summary": "第零夜平安夜。 警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。 P1：P1 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D1 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D1 第2位发言） P4：P4 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D1 第3位发言） P5：P5 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D1 第4位发言） P6：P6 作为末置位收束：今天先处理 P6，明天优先检查谁在这个压力点上顺水推舟。（D1 第5位发言） P7：P7 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D1 第6位发言） P8：P8 追问 P6：你刚才只说别人像狼，但没有讲自己认哪边，这个缺口必须补。（D1 第7位发言） P9：P9 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D1 第8位发言） P10：P10 遗言式地补充自己的判断标准：先看身份声明是否自洽，再看票型有没有集体转向。（D1 第9位发言） P11：P11 接住前面的问题，明确说自己暂时站 公开起跳更完整的一边，理由是验人顺序和后续安排更连贯。（D1 第10位发言） P12：P12 讨论技能牌是否该跳，认为现在只有能改变轮次的信息才值得公开。（D1 第11位发言） P2：P2 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D1 第12位发言） 投票时 P1、P3、P6 投 P2；P2、P4、P5、P7、P8、P9、P10、P11、P12 投 P6。 P6 被放逐出局。 P6 遗言：P6 遗言说警长归票太快，要求后面看跟票最顺的人。 夜里 P3 死亡。 P1：P1 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D2 第1位发言） P4：P4 指出集体施压风险：如果末置位突然统一打 P1，明天要优先查这些态度的来路。（D2 第2位发言） P5：P5 先声明自己今天的目标：不急着定死身份，先要求 P1 解释上一轮为什么把压力转到别人身上。（D2 第3位发言） P7：P7 讨论技能牌是否该跳，认为现在只有能改变轮次的信息才值得公开。（D2 第4位发言） P8：P8 指出集体施压风险：如果末置位突然统一打 P1，明天要优先查这些态度的来路。（D2 第5位发言） P9：P9 先声明自己今天的目标：不急着定死身份，先要求 P1 解释上一轮为什么把压力转到别人身上。（D2 第6位发言） P10：P10 给出狼坑判断：P1 和刚才轻轻带过问题的位置不能同时放下。（D2 第7位发言） P11：P11 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D2 第8位发言） P12：P12 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D2 第9位发言） P2：P2 讨论技能牌是否该跳，认为现在只有能改变轮次的信息才值得公开。（D2 第10位发言） 投票时 P1 投 P2；P2、P4、P5、P7、P8、P9、P10、P11、P12 投 P1。 P1 被放逐出局。 P1 遗言：P1 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 夜里 P7 死亡。 P4：P4 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D3 第1位发言） P5：P5 遗言式地补充自己的判断标准：先看身份声明是否自洽，再看票型有没有集体转向。（D3 第2位发言） P8：P8 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D3 第3位发言） P9：P9 作为末置位收束：今天先处理 P10，明天优先检查谁在这个压力点上顺水推舟。（D3 第4位发言） P10：P10 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D3 第5位发言） P11：P11 追问 P10：你刚才只说别人像狼，但没有讲自己认哪边，这个缺口必须补。（D3 第6位发言） P12：P12 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D3 第7位发言） P2：P2...",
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

### pending_analysis_boot_v1_006_12p_standard_wolf_win_P3 · P3

```json
{
  "task_id": "pending_analysis_boot_v1_006_12p_standard_wolf_win_P3",
  "game_id": "boot_v1_006_12p_standard_wolf_win",
  "selected_player": "P3",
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
      "actor": "P3",
      "speech_summary": "P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D1 第2位发言）",
      "evidence_ref": "D1:speech:P3"
    }
  ],
  "selected_player_votes": [
    {
      "phase_id": "D1",
      "voter": "P3",
      "target": "P2",
      "evidence_ref": "D1:vote:P3->P2"
    }
  ],
  "votes_against_selected_player": [],
  "identity_claims_involving_selected_player": [],
  "deaths_or_exiles_involving_selected_player": [
    {
      "phase_id": "N1",
      "type": "public_death",
      "death_type": "night_kill",
      "content": "夜里 P3 死亡。",
      "evidence_ref": "N1:death:P3"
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
        "player": "P6",
        "death_type": "day_exile",
        "phase_id": "D1"
      },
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
      "last_words": [
        {
          "player": "P6",
          "content": "P6 遗言说警长归票太快，要求后面看跟票最顺的人。"
        }
      ],
      "alive_players_after": [
        "P1",
        "P2",
        "P3",
        "P4",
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
        "P4",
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
        "P4",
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
        "P4",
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
        "P4",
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
        "player": "P1",
        "death_type": "day_exile",
        "phase_id": "D2"
      },
      "votes": {
        "P1": "P2",
        "P2": "P1",
        "P4": "P1",
        "P5": "P1",
        "P7": "P1",
        "P8": "P1",
        "P9": "P1",
        "P10": "P1",
        "P11": "P1",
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
        "P4",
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
      "phase_id": "N2",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P4",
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
        "P2",
        "P4",
        "P5",
        "P8",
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
        "P2",
        "P4",
        "P5",
        "P8",
        "P9",
        "P10",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P4",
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
        "player": "P10",
        "death_type": "day_exile",
        "phase_id": "D3"
      },
      "votes": {
        "P2": "P10",
        "P4": "P2",
        "P5": "P10",
        "P8": "P10",
        "P9": "P10",
        "P10": "P2",
        "P11": "P10",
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
        "P4",
        "P5",
        "P8",
        "P9",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "N3",
      "phase_type": "night",
      "alive_players_before": [
        "P2",
        "P4",
        "P5",
        "P8",
        "P9",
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
        "P2",
        "P4",
        "P5",
        "P8",
        "P11",
        "P12"
      ]
    },
    {
      "phase_id": "D4",
      "phase_type": "day",
      "alive_players_before": [
        "P2",
        "P4",
        "P5",
        "P8",
        "P11",
        "P12"
      ],
      "speech_order": [
        "P4",
        "P5",
        "P8",
        "P11",
        "P12",
        "P2"
      ],
      "public_events": [],
      "public_deaths": [],
      "exile": {
        "player": "P11",
        "death_type": "day_exile",
        "phase_id": "D4"
      },
      "votes": {
        "P2": "P11",
        "P4": "P11",
        "P5": "P11",
        "P8": "P11",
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
        "P2",
        "P4",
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
        "P4",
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
        "P4",
        "P5",
        "P8",
        "P12"
      ]
    },
    {
      "phase_id": "END",
      "phase_type": "game_end",
      "alive_players_before": [
        "P4",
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
        "P4",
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
    }
  ],
  "evidence_refs": [
    "D1:speech:P3",
    "D1:vote:P3->P2",
    "N1:death:P3"
  ],
  "public_text_summary": "第零夜平安夜。 警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。 P1：P1 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D1 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D1 第2位发言） P4：P4 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D1 第3位发言） P5：P5 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D1 第4位发言） P6：P6 作为末置位收束：今天先处理 P6，明天优先检查谁在这个压力点上顺水推舟。（D1 第5位发言） P7：P7 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D1 第6位发言） P8：P8 追问 P6：你刚才只说别人像狼，但没有讲自己认哪边，这个缺口必须补。（D1 第7位发言） P9：P9 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D1 第8位发言） P10：P10 遗言式地补充自己的判断标准：先看身份声明是否自洽，再看票型有没有集体转向。（D1 第9位发言） P11：P11 接住前面的问题，明确说自己暂时站 公开起跳更完整的一边，理由是验人顺序和后续安排更连贯。（D1 第10位发言） P12：P12 讨论技能牌是否该跳，认为现在只有能改变轮次的信息才值得公开。（D1 第11位发言） P2：P2 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D1 第12位发言） 投票时 P1、P3、P6 投 P2；P2、P4、P5、P7、P8、P9、P10、P11、P12 投 P6。 P6 被放逐出局。 P6 遗言：P6 遗言说警长归票太快，要求后面看跟票最顺的人。 夜里 P3 死亡。 P1：P1 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D2 第1位发言） P4：P4 指出集体施压风险：如果末置位突然统一打 P1，明天要优先查这些态度的来路。（D2 第2位发言） P5：P5 先声明自己今天的目标：不急着定死身份，先要求 P1 解释上一轮为什么把压力转到别人身上。（D2 第3位发言） P7：P7 讨论技能牌是否该跳，认为现在只有能改变轮次的信息才值得公开。（D2 第4位发言） P8：P8 指出集体施压风险：如果末置位突然统一打 P1，明天要优先查这些态度的来路。（D2 第5位发言） P9：P9 先声明自己今天的目标：不急着定死身份，先要求 P1 解释上一轮为什么把压力转到别人身上。（D2 第6位发言） P10：P10 给出狼坑判断：P1 和刚才轻轻带过问题的位置不能同时放下。（D2 第7位发言） P11：P11 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D2 第8位发言） P12：P12 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D2 第9位发言） P2：P2 讨论技能牌是否该跳，认为现在只有能改变轮次的信息才值得公开。（D2 第10位发言） 投票时 P1 投 P2；P2、P4、P5、P7、P8、P9、P10、P11、P12 投 P1。 P1 被放逐出局。 P1 遗言：P1 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 夜里 P7 死亡。 P4：P4 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D3 第1位发言） P5：P5 遗言式地补充自己的判断标准：先看身份声明是否自洽，再看票型有没有集体转向。（D3 第2位发言） P8：P8 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D3 第3位发言） P9：P9 作为末置位收束：今天先处理 P10，明天优先检查谁在这个压力点上顺水推舟。（D3 第4位发言） P10：P10 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D3 第5位发言） P11：P11 追问 P10：你刚才只说别人像狼，但没有讲自己认哪边，这个缺口必须补。（D3 第6位发言） P12：P12 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D3 第7位发言） P2：P2...",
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

### pending_analysis_boot_v1_007_12p_white_wolf_king_good_win_P3 · P3

```json
{
  "task_id": "pending_analysis_boot_v1_007_12p_white_wolf_king_good_win_P3",
  "game_id": "boot_v1_007_12p_white_wolf_king_good_win",
  "selected_player": "P3",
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
      "target": "P2",
      "evidence_ref": "D1:vote:P3->P2"
    },
    {
      "phase_id": "D2",
      "voter": "P3",
      "target": "P11",
      "evidence_ref": "D2:vote:P3->P11"
    }
  ],
  "votes_against_selected_player": [],
  "identity_claims_involving_selected_player": [],
  "deaths_or_exiles_involving_selected_player": [
    {
      "phase_id": "N2",
      "type": "public_death",
      "death_type": "night_kill",
      "content": "夜里 P3 死亡。",
      "evidence_ref": "N2:death:P3"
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
    "D1:vote:P3->P2",
    "D2:speech:P3",
    "D2:vote:P3->P11",
    "N2:death:P3"
  ],
  "public_text_summary": "第零夜平安夜。 警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。 本局白狼王规则公开说明：白狼王可自爆带人，被放逐不能带人。 P1：P1 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D1 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D1 第2位发言） P4：P4 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D1 第3位发言） P5：P5 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D1 第4位发言） P6：P6 作为末置位收束：今天先处理 P6，明天优先检查谁在这个压力点上顺水推舟。（D1 第5位发言） P7：P7 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D1 第6位发言） P8：P8 追问 P6：你刚才只说别人像狼，但没有讲自己认哪边，这个缺口必须补。（D1 第7位发言） P9：P9 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D1 第8位发言） P10：P10 遗言式地补充自己的判断标准：先看身份声明是否自洽，再看票型有没有集体转向。（D1 第9位发言） P11：P11 接住前面的问题，明确说自己暂时站 公开起跳更完整的一边，理由是验人顺序和后续安排更连贯。（D1 第10位发言） P12：P12 讨论技能牌是否该跳，认为现在只有能改变轮次的信息才值得公开。（D1 第11位发言） P2：P2 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D1 第12位发言） 投票时 P1、P3、P6 投 P2；P2、P4、P5、P7、P8、P9、P10、P11、P12 投 P6。 P6 白狼王自爆出局。 P6 自爆后发动技能带走 P4。 夜里 P7 死亡。 P1：P1 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D2 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D2 第2位发言） P5：P5 先声明自己今天的目标：不急着定死身份，先要求 P11 解释上一轮为什么把压力转到别人身上。（D2 第3位发言） P8：P8 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D2 第4位发言） P9：P9 遗言式地补充自己的判断标准：先看身份声明是否自洽，再看票型有没有集体转向。（D2 第5位发言） P10：P10 接住前面的问题，明确说自己暂时站 发言链条更完整的一边，理由是验人顺序和后续安排更连贯。（D2 第6位发言） P11：P11 讨论技能牌是否该跳，认为现在只有能改变轮次的信息才值得公开。（D2 第7位发言） P12：P12 指出集体施压风险：如果末置位突然统一打 P11，明天要优先查这些态度的来路。（D2 第8位发言） P2：P2 追问 P11：你刚才只说别人像狼，但没有讲自己认哪边，这个缺口必须补。（D2 第9位发言） 投票时 P1、P11 投 P2；P2、P3、P5、P8、P9、P10、P12 投 P11。 P11 被放逐出局。 P11 遗言：P11 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 夜里 P3 死亡。 P1：P1 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D3 第1位发言） P5：P5 遗言式地补充自己的判断标准：先看身份声明是否自洽，再看票型有没有集体转向。（D3 第2位发言） P8：P8 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D3 第3位发言） P9：P9 作为末置位收束：今天先处理 P1，明天优先检查谁在这个压力点上顺水推舟。（D3 第4位发言） P10：P10 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D3 第5位发言） P12：P12 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D3 第6位发言） P2：P2 指出集体施压风险：如果末置位突然统一打 P1，明天要优先查这些态度的来路。（D3 第7位发言） 投票时 P1 投 P2；P2、P5、P8、P...",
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

### pending_analysis_boot_v1_007_12p_white_wolf_king_good_win_P6 · P6

```json
{
  "task_id": "pending_analysis_boot_v1_007_12p_white_wolf_king_good_win_P6",
  "game_id": "boot_v1_007_12p_white_wolf_king_good_win",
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
      "speech_summary": "P6 作为末置位收束：今天先处理 P6，明天优先检查谁在这个压力点上顺水推舟。（D1 第5位发言）",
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
    "D1:speech:P6",
    "D1:speech:P8",
    "D1:vote:P2->P6",
    "D1:vote:P4->P6",
    "D1:vote:P5->P6",
    "D1:vote:P6->P2"
  ],
  "public_text_summary": "第零夜平安夜。 警上 P2 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 P2；随后 P2 当选警长。 本局白狼王规则公开说明：白狼王可自爆带人，被放逐不能带人。 P1：P1 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D1 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D1 第2位发言） P4：P4 吃到查杀后反问对方验人心路，并要求好人比较两边对后续轮次的安排。（D1 第3位发言） P5：P5 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D1 第4位发言） P6：P6 作为末置位收束：今天先处理 P6，明天优先检查谁在这个压力点上顺水推舟。（D1 第5位发言） P7：P7 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D1 第6位发言） P8：P8 追问 P6：你刚才只说别人像狼，但没有讲自己认哪边，这个缺口必须补。（D1 第7位发言） P9：P9 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D1 第8位发言） P10：P10 遗言式地补充自己的判断标准：先看身份声明是否自洽，再看票型有没有集体转向。（D1 第9位发言） P11：P11 接住前面的问题，明确说自己暂时站 公开起跳更完整的一边，理由是验人顺序和后续安排更连贯。（D1 第10位发言） P12：P12 讨论技能牌是否该跳，认为现在只有能改变轮次的信息才值得公开。（D1 第11位发言） P2：P2 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D1 第12位发言） 投票时 P1、P3、P6 投 P2；P2、P4、P5、P7、P8、P9、P10、P11、P12 投 P6。 P6 白狼王自爆出局。 P6 自爆后发动技能带走 P4。 夜里 P7 死亡。 P1：P1 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D2 第1位发言） P3：P3 做倒钩风险提醒：有人表面站真预，实际一直在替抗推位降低压力。（D2 第2位发言） P5：P5 先声明自己今天的目标：不急着定死身份，先要求 P11 解释上一轮为什么把压力转到别人身上。（D2 第3位发言） P8：P8 解释自己的怀疑倾向：先处理发言和行动不一致的人，再看公开死亡验证谁的视角。（D2 第4位发言） P9：P9 遗言式地补充自己的判断标准：先看身份声明是否自洽，再看票型有没有集体转向。（D2 第5位发言） P10：P10 接住前面的问题，明确说自己暂时站 发言链条更完整的一边，理由是验人顺序和后续安排更连贯。（D2 第6位发言） P11：P11 讨论技能牌是否该跳，认为现在只有能改变轮次的信息才值得公开。（D2 第7位发言） P12：P12 指出集体施压风险：如果末置位突然统一打 P11，明天要优先查这些态度的来路。（D2 第8位发言） P2：P2 追问 P11：你刚才只说别人像狼，但没有讲自己认哪边，这个缺口必须补。（D2 第9位发言） 投票时 P1、P11 投 P2；P2、P3、P5、P8、P9、P10、P12 投 P11。 P11 被放逐出局。 P11 遗言：P11 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。 夜里 P3 死亡。 P1：P1 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D3 第1位发言） P5：P5 遗言式地补充自己的判断标准：先看身份声明是否自洽，再看票型有没有集体转向。（D3 第2位发言） P8：P8 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D3 第3位发言） P9：P9 作为末置位收束：今天先处理 P1，明天优先检查谁在这个压力点上顺水推舟。（D3 第4位发言） P10：P10 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序。（D3 第5位发言） P12：P12 被点名后表水，说自己的判断来自刚才听到的发言，不是为了躲在场上多数意见后面。（D3 第6位发言） P2：P2 指出集体施压风险：如果末置位突然统一打 P1，明天要优先查这些态度的来路。（D3 第7位发言） 投票时 P1 投 P2；P2、P5、P8、P...",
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

