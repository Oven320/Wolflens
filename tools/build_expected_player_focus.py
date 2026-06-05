from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "eval_cases_human_style_v1"


FOCUS: dict[str, dict[str, dict[str, object]]] = {
    "case_6p_standard": {
        "P1": {
            "focus_type": ["单边预言家位", "第一夜死亡位"],
            "core_actions": ["D1 跳预言家查杀 P5", "D1 投 P5", "N1 死亡"],
            "good_points": ["敢在 D1 给出查杀并留下倒牌信息"],
            "risks": ["起跳略干，验人心路和倒牌后路线不够完整"],
            "should_not_say": ["下一轮 P1 怎么说"],
            "advice_focus": "评价其生前查杀、验人心路和夜死后留给好人的执行顺序。",
            "human_tone_reference": "P1 这张预言家牌重点不是继续发言，而是查杀和夜死有没有把 P2/P4/P6 的回看顺序留清楚。",
        },
        "P2": {
            "focus_type": ["反投预言家位", "第二天抗推位"],
            "core_actions": ["D1 投 P1", "D2 先打 P6", "D2 被放逐"],
            "good_points": ["敢质疑 P1 起跳干"],
            "risks": ["P1 夜死后先转打 P6，像躲自己的 P1 票"],
            "should_not_say": [],
            "advice_focus": "先解释 D1 为什么投 P1，再决定是否反打 P6。",
            "human_tone_reference": "P2 最大断点是 P1 死后没先处理自己那张 P1 票。",
        },
        "P3": {
            "focus_type": ["首置规则位", "回查票型位"],
            "core_actions": ["D1 要求预言家补查验路线", "D1 投 P5", "D2 投 P2"],
            "good_points": ["能从 P1 夜死回查 P2 的反预言家票"],
            "risks": ["力度太满时容易被说成带票过快"],
            "should_not_say": [],
            "advice_focus": "继续先问票再定人，给被打位解释窗口。",
            "human_tone_reference": "P3 要把 P2 放进焦点，但别一开口就说死。",
        },
        "P4": {
            "focus_type": ["跟查杀票位", "第二天回压 P2 位"],
            "core_actions": ["D1 投 P5", "D2 要 P2 解释投 P1", "D2 投 P2"],
            "good_points": ["能接住 P1 夜死后的信息变化"],
            "risks": ["D1 轻点 P3 和跟 P5 票可能被遗言绑定"],
            "should_not_say": [],
            "advice_focus": "补清投 P5 是因为单边预加 P5 表水不过，而不是无脑站边。",
            "human_tone_reference": "P4 要拆掉 P5 遗言里把他和 P6 绑在一起的说法。",
        },
        "P5": {
            "focus_type": ["接查杀放逐位", "遗言反打位"],
            "core_actions": ["D1 轻踩 P4", "D1 接 P1 查杀", "D1 被放逐", "遗言点 P4/P6"],
            "good_points": ["遗言能制造后续回看点"],
            "risks": ["白天表水没有解释为什么铺面宽"],
            "should_not_say": [],
            "advice_focus": "接查杀时先解释自己前置发言，再反打 P1 验人心路。",
            "human_tone_reference": "P5 不能只靠遗言撒狼坑，白天就要把自己为什么点 P4 讲透。",
        },
        "P6": {
            "focus_type": ["跟查杀票位", "被 P2 转打位"],
            "core_actions": ["D1 早踩 P5", "D1 投 P5", "D2 被 P2 打", "D2 投 P2"],
            "good_points": ["能抓住 P2 转移焦点的问题"],
            "risks": ["D1 踩 P5 早，容易被说提前站位"],
            "should_not_say": [],
            "advice_focus": "补清自己踩 P5 早于查杀，不是顺着 P1 票走。",
            "human_tone_reference": "P6 的反打要先处理自己的 P5 票，才有底气打 P2 转焦点。",
        },
    },
    "case_9p_standard": {
        "P1": {
            "focus_type": ["后期警长裁决位", "长线顺主线位"],
            "core_actions": ["D1 投 P6", "D2 投 P8", "D3 投 P2", "D4 投 P9"],
            "good_points": ["最后能抓 P9 补票倒钩问题"],
            "risks": ["前几天独立判断留得少"],
            "should_not_say": [],
            "advice_focus": "每轮补自己的第一理由，避免最后像临时拍脑袋。",
            "human_tone_reference": "P1 后期裁决要解释为什么 P9 比 P5 更像倒钩。",
        },
        "P2": {
            "focus_type": ["预言家对跳位", "悍跳嫌疑位", "第三天放逐位"],
            "core_actions": ["警上给 P6 查杀", "D2 报 P5 查杀", "D3 被放逐"],
            "good_points": ["查杀力度强"],
            "risks": ["解释不了 P7 夜死和警徽给 P3"],
            "should_not_say": [],
            "advice_focus": "先解释警徽流和 P7 夜死，再报新查杀。",
            "human_tone_reference": "P2 不能只报 P5 查杀，那会像在 P8 快出局时补新抗推。",
        },
        "P3": {
            "focus_type": ["金水接警徽位", "警徽流执行位", "夜死信息位"],
            "core_actions": ["接 P7 金水", "N1 接 P7 警徽", "D2 归票 P8", "N2 死亡后给 P4 警徽"],
            "good_points": ["没有把 P7 的遗留信息聊散"],
            "risks": ["只靠警徽流归票会被 P8 反打机械"],
            "should_not_say": ["P3 投 P7 是压力票"],
            "advice_focus": "执行警徽流时同时指出 P8 自己表水的问题。",
            "human_tone_reference": "P3 要说清不是只按警徽，而是 P8 第一天下半轮就有帮 P2 的动作。",
        },
        "P4": {
            "focus_type": ["接警徽推进位", "稳定归票位"],
            "core_actions": ["D1 投 P6", "D2 投 P8", "N2 接警徽", "D3 归票 P2", "N3 死亡给 P1 警徽"],
            "good_points": ["能承接 P7/P3 信息处理 P2"],
            "risks": ["警长归票若只按流程，会被说成机械"],
            "should_not_say": [],
            "advice_focus": "归票前说明为什么不是另一张焦点牌。",
            "human_tone_reference": "P4 接警徽后要把 P2 活到第三天、P5 查杀补救、P8 警徽流串起来。",
        },
        "P5": {
            "focus_type": ["外置位票 P8", "后期 PK 位"],
            "core_actions": ["D1 外票 P8", "D2 投 P8", "D3 投 P2", "D4 投 P9"],
            "good_points": ["打 P8 有提前量"],
            "risks": ["逻辑太顺可能被 P9 打成踩队友做身份"],
            "should_not_say": [],
            "advice_focus": "说明第一天外票 P8 的成本，不只是说自己一直对。",
            "human_tone_reference": "P5 最后要讲清自己不是事后踩，而是第一天就敢顶主票型打 P8。",
        },
        "P6": {
            "focus_type": ["接查杀放逐位", "遗言信息位"],
            "core_actions": ["接 P2 查杀", "D1 被放逐", "遗言点 P2/P8"],
            "good_points": ["遗言方向被后续继承"],
            "risks": ["白天表水没有完全扛住查杀压力"],
            "should_not_say": [],
            "advice_focus": "把 P2 和 P8 打成关系线，而不是只喊 P2 悍跳。",
            "human_tone_reference": "P6 的遗言要让好人第二天能接着处理 P8。",
        },
        "P7": {
            "focus_type": ["预言家对跳位", "警长位", "夜死信息位", "警徽流遗留信息位"],
            "core_actions": ["警上给 P3 金水", "当选警长", "D1 选择先出 P6 验 P2 线", "N1 死亡后警徽给 P3", "警徽流指向 P8"],
            "good_points": ["把死亡信息和警徽流接上，让 P3 能继承路线"],
            "risks": ["D1 出 P6 的收益和风险需要讲得更清楚"],
            "should_not_say": ["下一轮 P7 怎么说", "P3/P5 投 P7 是压力票"],
            "advice_focus": "分析 P7 生前警徽流是否足够清楚，以及 P3 接警徽后如何继承 P7 遗留信息。",
            "human_tone_reference": "P7 已经夜死，建议应落在警徽流、P3、P8、P6、P2，不应写下一轮发言。",
        },
        "P8": {
            "focus_type": ["警上偏 P2 位", "被警徽流打到位", "第二天放逐位"],
            "core_actions": ["警上偏 P2", "D1 投 P6", "D2 被 P7 警徽流打到", "D2 被放逐", "遗言反打 P5/P9"],
            "good_points": ["遗言能反打 P5/P9 的跟线问题"],
            "risks": ["和 P2 关系太重，没解释警徽为什么不给自己"],
            "should_not_say": [],
            "advice_focus": "先处理警徽流，再反打 P5/P9。",
            "human_tone_reference": "P8 第二天不能硬说 P7 未必真，要先解释警徽不给自己的问题。",
        },
        "P9": {
            "focus_type": ["退水位", "长线补票位", "倒钩嫌疑位", "最终放逐位"],
            "core_actions": ["警上退水", "D2 投 P8", "D3 投 P2", "D4 被放逐"],
            "good_points": ["票型都能顺着主线解释"],
            "risks": ["每次在局势明显后补票，主动性不足"],
            "should_not_say": [],
            "advice_focus": "最后打 P5 时必须回答 P5 第一天下 P8 的成本。",
            "human_tone_reference": "P9 不能只说 P5 逻辑太顺，要具体拆 P5 踩队友做身份是否成立。",
        },
    },
    "case_12p_standard": {
        "P1": {
            "focus_type": ["警下站 P8 位", "长线跟主线投票位"],
            "core_actions": ["警下投 P8", "D1 投 P12", "D2 投 P2", "D3 投 P10", "D4 投 P6"],
            "good_points": ["关键轮次没有乱飞票"],
            "risks": ["独立判断留得少，容易被说成跟警长归票"],
            "should_not_say": [],
            "advice_focus": "每轮补自己的第一理由，尤其是 P10/P6 为什么比旁支更急。",
            "human_tone_reference": "P1 不能只说跟警长，要说哪一句、哪一票让自己跟得下去。",
        },
        "P2": {
            "focus_type": ["预言家对跳位", "第二天放逐位"],
            "core_actions": ["警上给 P9 金水", "D2 报 P6 金水", "D2 被放逐"],
            "good_points": ["警上敢起跳并给警徽流"],
            "risks": ["解释不了 P8 夜死，P6 金水听起来像续命安全结果"],
            "should_not_say": [],
            "advice_focus": "先解释 P8 为什么死，再解释 P6 为什么值得验。",
            "human_tone_reference": "P2 第二天不能只说狼刀做身份，要把 P8 死、P6 金水、P10 留活口一起讲。",
        },
        "P3": {
            "focus_type": ["后期猎人位", "关键投票位", "猎人开枪位"],
            "core_actions": ["D2 投 P2", "D3 投 P10", "D4 投 P6", "N4 翻猎人开枪 P7"],
            "good_points": ["最后猎人枪带走 P7 结束游戏"],
            "risks": ["前半局存在感不强，枪人前铺垫不足"],
            "should_not_say": ["下一轮 P3 怎么说"],
            "advice_focus": "分析猎人枪是否有前置发言铺垫，以及 P7 为什么比其他人更该带。",
            "human_tone_reference": "P3 已死亡并开枪，建议要复盘枪的依据，不写下一轮发言。",
        },
        "P4": {
            "focus_type": ["金水接警徽位", "连续归票警长位"],
            "core_actions": ["接 P8 金水", "N1 接 P8 警徽", "D2 归票 P2", "D3 归票 P10", "D4 前把局势推向 P6/P7/P9"],
            "good_points": ["能承接 P8 遗留信息连续带队"],
            "risks": ["警长归票若只按流程，会被说成机械"],
            "should_not_say": [],
            "advice_focus": "归票前说明为什么不是另一张焦点牌。",
            "human_tone_reference": "P4 带队时要把 P2/P10/P6/P7 的优先级讲清，不只靠警徽压票。",
        },
        "P5": {
            "focus_type": ["打 P10/P2 关系位", "夜死信息位"],
            "core_actions": ["D1 投 P12", "D2 强压 P2", "持续打 P10 和 P2 关系", "N2 死亡"],
            "good_points": ["能提前指出 P10 给 P2 留活口"],
            "risks": ["D1 投 P12 太顺，可能被说成站大票型做身份"],
            "should_not_say": ["下一轮 P5 怎么说"],
            "advice_focus": "复盘其生前打 P10/P2 关系是否具体，夜死后如何继承这条线。",
            "human_tone_reference": "P5 死后重点是他生前打过 P10，不是让 P5 下一轮继续发言。",
        },
        "P6": {
            "focus_type": ["长期单点互打位", "避开主线票位"],
            "core_actions": ["D2 投 P7", "D3 投 P7", "D4 继续打 P7 并被放逐"],
            "good_points": ["怀疑 P7 有连续性"],
            "risks": ["连续避开 P2、P10 主线，像旁开抗推线"],
            "should_not_say": [],
            "advice_focus": "解释为什么 P7 比 P2/P10 更急，否则像旁开抗推线。",
            "human_tone_reference": "P6 连打 P7 可以，但要先回答为什么避开 P2、P10。",
        },
        "P7": {
            "focus_type": ["长期单点互打位", "猎人带走位"],
            "core_actions": ["D2 投 P6", "D3 投 P6", "D4 继续投 P6", "N4 被 P3 猎人带走"],
            "good_points": ["打 P6 的线很连贯"],
            "risks": ["长期只咬 P6，没处理 P2/P10 主线"],
            "should_not_say": ["下一轮 P7 怎么说"],
            "advice_focus": "解释为什么长期只打 P6，而不是处理 P2/P10 主线。",
            "human_tone_reference": "P7 单点 P6 的连贯性不能直接洗白，重点看是否借 P6 躲主线。",
        },
        "P8": {
            "focus_type": ["预言家对跳位", "第一任警长", "夜死信息位"],
            "core_actions": ["警上给 P4 金水并当选警长", "D1 归票 P12", "N1 死亡后警徽给 P4"],
            "good_points": ["警徽流和警徽移交比较清楚"],
            "risks": ["第一天大票型出 P12，容易让狼混票做身份"],
            "should_not_say": ["下一轮 P8 怎么说"],
            "advice_focus": "第一天归票时要拆大票型风险，并给 P4 留下后续回查顺序。",
            "human_tone_reference": "P8 死后建议不能写下一轮发言，要看 P4 如何继承警徽和 P8 遗留信息。",
        },
        "P9": {
            "focus_type": ["接 P2 金水位", "回头打 P2 位"],
            "core_actions": ["接 P2 金水", "D1 投 P12", "D2 投 P2", "D3 投 P10", "D4 投 P6"],
            "good_points": ["没有被 P2 金水绑死，能回头投 P2"],
            "risks": ["接过 P2 金水，转向必须讲清楚"],
            "should_not_say": [],
            "advice_focus": "主动拆和 P2 的关系，说明接金水不代表认 P2 真预。",
            "human_tone_reference": "P9 要提前说清：我接你金水，但你解释不了 P8 死我就会回头打你。",
        },
        "P10": {
            "focus_type": ["替 P2 留活口位", "第三天放逐位"],
            "core_actions": ["警下投 P2", "D2 投 P5", "多轮给 P2 留空间", "D3 被放逐"],
            "good_points": ["敢表达不同站边"],
            "risks": ["P8 夜死后仍替 P2 留活口，和 P2 关系过重"],
            "should_not_say": [],
            "advice_focus": "第二天先承认 P2 压力，再单独解释为什么 P5 像狼。",
            "human_tone_reference": "P10 最大问题是一直把 P2 往外摘，不能只说自己怕站错边。",
        },
        "P11": {
            "focus_type": ["警上偏 P8 位", "持续追 P10 位", "夜死信息位"],
            "core_actions": ["警上偏 P8", "D2 投 P2", "D3 打 P10", "N3 死亡"],
            "good_points": ["判断线清楚，持续追 P10/P2 关系"],
            "risks": ["D1 过早把 P10/P12 放一起，容易被遗言反打扫外置位"],
            "should_not_say": ["下一轮 P11 怎么说"],
            "advice_focus": "区分 P10 和 P12 的不同问题，夜死后继承其打 P10 的信息。",
            "human_tone_reference": "P11 不是只靠站 P8，要把 P10 站 P2 过重和 P12 反打太快分开说。",
        },
        "P12": {
            "focus_type": ["第一天放逐位", "嘴上不站边但动作偏 P2 位", "遗言提示大票型位"],
            "core_actions": ["警下投 P2", "D1 反打 P11", "D1 被大票型放逐", "遗言提醒 P4/P5/P7 跟得顺"],
            "good_points": ["遗言提醒大票型里可能藏狼"],
            "risks": ["白天没把自己和 P2 拆开，反打过快"],
            "should_not_say": [],
            "advice_focus": "解释为什么投 P2 不等于和 P2 一边，以及如果 P2 聊差如何改站边。",
            "human_tone_reference": "P12 不能只说我没站边，要讲清自己为什么觉得 P2 更像真预。",
        },
    },
}


def _default_focus(case_id: str, player: str) -> dict[str, object]:
    return {
        "focus_type": ["普通公开发言/投票位"],
        "core_actions": [],
        "good_points": [],
        "risks": ["需要人工补充该玩家在参考分析中的核心断点"],
        "should_not_say": [],
        "advice_focus": "围绕该玩家自己的发言、投票、被点名和出局信息生成建议。",
        "human_tone_reference": f"{player} 的建议不能套模板，要落到本局具体发言和票。",
    }


def main() -> None:
    generated = []
    for case_dir in sorted(BASE.glob("case_*")):
        facts_path = case_dir / "expected_key_facts.json"
        if not facts_path.exists():
            continue
        facts = json.loads(facts_path.read_text(encoding="utf-8-sig"))
        case_id = str(facts["case_id"])
        players = [str(player) for player in facts.get("players", [])]
        case_focus = FOCUS.get(case_id, {})
        output = {}
        for player in players:
            row = dict(_default_focus(case_id, player))
            row.update(case_focus.get(player, {}))
            row["player_id"] = player
            output[player] = row
        out_path = case_dir / "expected_player_focus.json"
        out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        generated.append(str(out_path))
    print(json.dumps({"status": "ok", "files": generated}, ensure_ascii=False))


if __name__ == "__main__":
    main()
