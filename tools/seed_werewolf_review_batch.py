from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import json


ROOT = Path(__file__).resolve().parents[1]
CURATION = ROOT / "data" / "curation"
CREATED_AT = "2026-06-02T00:00:00Z"
USAGE_NOTE = "仅保留公开来源索引与人工短备注；最终训练文本为原创公共局势重构，不复制网页或视频正文。"


EXTRA_SOURCES = [
    ("src_013", "狼人杀狼美人骑士板子配置、规则、打法及攻略介绍", "https://langrensha.net/news/2020121801.html", "web_article", "狼美人骑士进阶板规则参考。"),
    ("src_014", "狼人杀石像鬼守墓人板子配置、规则、打法及攻略介绍", "https://langrensha.net/news/2021012701.html", "web_article", "石像鬼守墓人进阶板规则参考。"),
    ("src_015", "狼人杀熊板子配置、规则、打法及攻略介绍", "https://langrensha.net/news/2021030501.html", "web_article", "熊板娱乐配置参考。"),
    ("src_016", "狼人杀野孩子板子配置、规则、打法及攻略介绍", "https://langrensha.net/news/2021062401.html", "web_article", "野孩子娱乐配置参考。"),
    ("src_017", "狼人杀 12 人标准局页面", "https://werewolves.games/zh-CN/docs/game-rules-12-player-standard", "web_article", "12 人预女猎守和警长环节规则参考。"),
    ("src_018", "狼人杀 12 人狼美人骑士局页面", "https://werewolves.games/zh-CN/docs/game-rules-12-player-wolf-beauty-knight", "web_article", "狼美人骑士局公开规则参考。"),
    ("src_019", "狼人杀 12 人石像鬼守墓人局页面", "https://werewolves.games/zh-CN/docs/game-rules-12-player-gargoyle-gravekeeper", "web_article", "石像鬼守墓人局公开规则参考。"),
    ("src_020", "JY 狼人杀京城大师赛狼人篇复盘", "https://www.bilibili.com/video/BV1hx411s7RX/", "video_page", "只记录公开视频页标题和 URL，不下载视频或字幕。"),
    ("src_021", "狼人杀新京城大师赛线下复盘第一期", "https://www.bilibili.com/video/BV1Ab421p7Vu/", "video_page", "只记录公开视频页标题和 URL，不下载视频或字幕。"),
    ("src_022", "狼人杀规则：警长竞选流程", "https://baike.baidu.com/item/%E7%8B%BC%E4%BA%BA%E6%9D%80/1876431", "web_article", "公开百科索引；只用于核对警长术语。"),
]


def players(count: int) -> list[str]:
    return [f"P{index}" for index in range(1, count + 1)]


def sample(player_id: str, phenomenon: str, analysis: str, advice: str, *evidence: str) -> dict:
    return {
        "player_id": player_id,
        "title": f"{player_id} 个人建议",
        "phenomenon": phenomenon,
        "analysis": analysis,
        "advice": advice,
        "evidence_refs": list(evidence),
    }


SCENARIOS = [
    {
        "case_id": "case_001",
        "source_id": "src_001",
        "board": "6人标准局：预言家、守卫、2狼人、2平民",
        "count": 6,
        "win": "kill_side",
        "sheriff": False,
        "text": "第零夜平安夜。第一天 P1 跳预言家，给 P4 查杀；P4 对跳预言家，给 P2 发金水。P2 很快认 P4，归票 P1。P3 追问 P2 为什么直接站边。P5 说两边都要再聊清楚。P6 认为 P2 没给理由。投票时 P1、P3、P5、P6 投 P4，P2、P4 投 P1，P4 出局。夜里 P5 死亡。",
        "focus": [
            sample("P2", "P2 收到 P4 的金水后很快归票 P1。", "站边速度快，公开理由又没补出来，容易和 P4 一起进入狼坑。", "先解释比较 P1、P4 的标准，再说明下一轮什么信息会让你改票。", "P4 给 P2 发金水", "P2 归票 P1", "P3 追问 P2"),
            sample("P3", "P3 没急着站边，持续追问 P2 的第一理由。", "追问方向有效，但还可以把自己的倾向和改票条件说得更清楚。", "下一轮直接报出暂时更怀疑谁，再要求 P2 回答为什么认 P4。", "P3 追问 P2", "P2 归票 P1", "P4 出局"),
        ],
        "hook": "预言家对跳后，收到金水的位置快速站边，票型把 P4 投出。",
        "good": "先拆 P2 的站边理由，再看 P1 后续能否补出新的公开信息。神职和平民位置都要避免无理由暴露。",
        "wolf": "可以利用真假预言家的二选一拖住讨论，但不要让剩余站边动作过于整齐。",
        "hidden": {"identities": {"P1": "预言家", "P2": "狼人", "P3": "平民", "P4": "狼人", "P5": "守卫", "P6": "平民"}},
    },
    {
        "case_id": "case_002",
        "source_id": "src_001",
        "board": "6人标准局：预言家、守卫、2狼人、2平民",
        "count": 6,
        "win": "kill_all",
        "sheriff": False,
        "text": "第零夜平安夜。第一天 P1 轻踩 P5，P2 附和但没给新理由。P3 提醒大家别把聊得少直接当成狼。P4 要求看谁在推动单点集火。P5 反问 P1 为什么急着找抗推。P6 先投 P5。第一轮 P1、P2、P6 投 P5，P3、P4、P5 投 P1。平票后 P6 改票 P1，P1 出局。夜里 P3 死亡。",
        "focus": [
            sample("P6", "P6 先投 P5，平票后改票 P1，直接改变出局结果。", "屠城局里每一轮抗推都会影响总人数。关键改票需要讲清触发点。", "把改票前后的判断变化说完整：原来为什么投 P5，后来哪句话让你改投 P1。", "第一轮平票", "P6 改票 P1", "P1 出局"),
            sample("P2", "P2 跟着 P1 踩 P5，却没有补充新的理由。", "屠城局不能靠一句附和消耗白天轮次。跟票没有独立判断，很容易被回头看。", "下一轮先说明你认同 P1 的具体哪一点，再给出第二个可核对的位置。", "P1 轻踩 P5", "P2 附和 P1", "平票后 P1 出局"),
        ],
        "hook": "无查验信息时出现平票和关键改票，白天轮次被 P1、P5 二选一占满。",
        "good": "按总人数和剩余轮次看抗推成本，先找出谁最早制造单点集火，再问清关键改票。",
        "wolf": "可以放大关键改票的责任，把讨论拖进临场动机争论，但要避免连续跟票留下组织性。",
        "hidden": {"identities": {"P1": "狼人", "P2": "狼人", "P3": "预言家", "P4": "平民", "P5": "守卫", "P6": "平民"}},
    },
    {
        "case_id": "case_003",
        "source_id": "src_004",
        "board": "6人自定义局：预言家、守卫、2狼人、2平民",
        "count": 6,
        "win": "kill_side",
        "sheriff": True,
        "text": "第零夜平安夜。第一天竞选警长时，P1 跳预言家给 P6 金水，留下 P3、P5 的警徽流。P4 对跳预言家，给 P2 金水。P3 在警下说更想听 P4 为什么验 P2。P1 当选警长并归票 P4。投票时 P1、P3、P5、P6 投 P4，P2、P4 投 P1，P4 出局。夜里 P1 死亡，警徽移交 P6。",
        "focus": [
            sample("P3", "P3 在警下追问 P4 的验人理由，最后跟随 P1 投 P4。", "有警长时，警下发言和落票都能帮助拆站边。你的追问有效，还可以说清为什么更认 P1。", "下一轮结合警徽移交，补一句你第一天投 P4 的最关键理由。", "P3 在警下追问 P4", "P1 归票 P4", "警徽移交 P6"),
            sample("P6", "P6 收到 P1 的金水，夜里又接到警徽。", "金水和警徽都会提高你的发言责任，但不能只复述 P1 的结论。", "先说明接警徽后的独立判断，再安排今天优先追问的位置。", "P1 给 P6 金水", "P1 当选警长", "警徽移交 P6"),
        ],
        "hook": "6 人自定义局启用了警长环节，警下追问和警徽移交成为新增公开信息。",
        "good": "结合上警、警下和警徽归属核对站边，同时继续关注神职边暴露后的屠边压力。",
        "wolf": "可以利用警徽移交制造新的真假讨论，但不要忽略票型里已经暴露的站边关系。",
        "hidden": {"identities": {"P1": "预言家", "P2": "狼人", "P3": "平民", "P4": "狼人", "P5": "守卫", "P6": "平民"}},
    },
    {
        "case_id": "case_004",
        "source_id": "src_002",
        "board": "9人标准局：预言家、女巫、猎人、3狼人、3平民",
        "count": 9,
        "win": "kill_side",
        "sheriff": True,
        "text": "第零夜平安夜。第一天竞选警长时，P1 跳预言家给 P6 金水，P4 上警追问验人顺序。P1 当选警长。白天 P3 说 P7 像跟票位，P7 表水时没解释站边。P4 追问 P3 为什么只盯 P7。P1 归票 P7。投票时 P1、P2、P3、P5、P6 投 P7，P4、P7、P8、P9 投 P3，P7 出局。夜里 P1 死亡，警徽移交 P6。",
        "focus": [
            sample("P4", "P4 上警追问验人顺序，白天又追问 P3，最后投 P3。", "你的问题有信息量，但和警长归票不同的一票需要说清优先级。", "说明 P3 哪句话比 P7 的表水更值得处理，再讲第二天准备怎么继续看 P7。", "P4 上警追问 P1", "P4 追问 P3", "P4 投 P3"),
            sample("P7", "P7 被点成跟票位，表水时只说自己是好人。", "身份结论没有理由，容易在警长归票下成为抗推位。", "按发言顺序补出你站边谁、为什么，以及你最想追问谁。", "P3 点 P7 像跟票位", "P7 表水信息量不够", "P1 归票 P7"),
        ],
        "hook": "警长归票 P7，但另一边有四票投向 P3，警徽夜里移交。",
        "good": "让接警徽的 P6 说明判断，再拆开投 P3 和投 P7 的每一票。屠边局还要关注神职边暴露。",
        "wolf": "可以利用 P7 信息量不够推动抗推，再放大投 P3 玩家之间的差异。",
        "hidden": {"identities": {"P1": "预言家", "P2": "狼人", "P3": "狼人", "P4": "平民", "P5": "女巫", "P6": "猎人", "P7": "平民", "P8": "狼人", "P9": "平民"}},
    },
    {
        "case_id": "case_005",
        "source_id": "src_002",
        "board": "9人标准局：预言家、女巫、猎人、3狼人、3平民",
        "count": 9,
        "win": "kill_all",
        "sheriff": False,
        "text": "第零夜平安夜。第一天 P2 跳预言家给 P8 金水，P5 对跳并说 P2 是查杀。P3 认为两边都没讲清下一验。P6 直接站 P5，P9 说先看被查杀位置怎么聊。投票时 P1、P2、P4、P8、P9 投 P5，P3、P5、P6、P7 投 P2，P5 出局。夜里 P4 死亡。",
        "focus": [
            sample("P6", "P6 很快站 P5，却没有解释为什么接受 P5 的查杀。", "屠城局仍要算总人数和轮次，快速站边如果没理由，会给后续抗推留下空间。", "补出你比较 P2、P5 的标准，再说明 P4 夜死后有没有改变看法。", "P5 对跳并查杀 P2", "P6 直接站 P5", "P5 出局"),
            sample("P9", "P9 没急着站边，先要求听被查杀位置发言，最后投 P5。", "保留回退空间有价值，但要说明哪段回答促成了最后一票。", "下一轮把你投 P5 的第一理由说出来，再问 P6 为什么直接认 P5。", "P9 要求听被查杀位置发言", "P9 投 P5", "P4 夜里死亡"),
        ],
        "hook": "无警长的 9 人屠城局围绕预言家对跳展开，第一天形成五比四票型。",
        "good": "不套用警长逻辑，直接比较查杀理由、下一验和五比四票型；同时核对总人数和轮次。",
        "wolf": "可以利用对跳制造抗推，但屠城局要持续计算总人数，避免把白天节奏浪费在重复争论。",
        "hidden": {"identities": {"P1": "平民", "P2": "预言家", "P3": "平民", "P4": "女巫", "P5": "狼人", "P6": "狼人", "P7": "狼人", "P8": "猎人", "P9": "平民"}},
    },
    {
        "case_id": "case_006",
        "source_id": "src_002",
        "board": "9人标准局：预言家、女巫、猎人、3狼人、3平民",
        "count": 9,
        "win": "kill_side",
        "sheriff": False,
        "text": "第零夜 P9 死亡。P9 遗言说自己没有额外信息。第一天 P1 跳预言家给 P3 金水，P4 质疑 P1 只报结果没讲验人理由。P5 说先让 P1 补下一验。P6 一直催大家出 P4。投票时 P1、P2、P3、P5、P8 投 P6，P4、P6、P7 投 P4，P6 出局。夜里 P2 死亡。",
        "focus": [
            sample("P6", "P6 一直催大家出 P4，但没有补出完整理由。", "屠边局里，强推一个位置会影响民边和神边的存活空间。你需要让其他人看到可核对的依据。", "说明 P4 哪句话最有问题，也说清如果 P4 回答到位你会不会改票。", "P4 质疑 P1", "P6 催出 P4", "P6 出局"),
            sample("P5", "P5 要求 P1 补下一验，没有急着跟着 P6 出 P4。", "无警长时直接问下一验很实用，能帮助判断预言家视角是否连贯。", "继续要求 P1 补验人顺序，再追问 P7 为什么跟着 P6 投 P4。", "P5 要求 P1 补下一验", "P6 推 P4", "P7 投 P4"),
        ],
        "hook": "无警长 9 人局里，P6 的强推没有闭合，票型反而把 P6 投出。",
        "good": "先问强推理由，再看民边和神边哪一侧更接近被清空。无警长时只核对验人顺序和公开票型。",
        "wolf": "可以把讨论引向 P4 的质疑，但强推过满会暴露组织性，留出回退空间更稳。",
        "hidden": {"identities": {"P1": "预言家", "P2": "平民", "P3": "平民", "P4": "猎人", "P5": "女巫", "P6": "狼人", "P7": "狼人", "P8": "狼人", "P9": "平民"}},
    },
    {
        "case_id": "case_007",
        "source_id": "src_003",
        "board": "12人标准局：预言家、女巫、猎人、守卫、4狼人、4平民",
        "count": 12,
        "win": "kill_side",
        "sheriff": True,
        "text": "第零夜平安夜。第一天竞选警长时，P2 跳预言家给 P9 金水，P5 对跳并说 P2 是查杀。P10 要求两边报警徽流。P2 当选警长。白天 P6 认 P2，P8 认 P5，P10 追问 P5 为什么没聊狼坑。P2 归票 P5。投票时 P1、P2、P3、P6、P9、P10、P11 投 P5，P4、P5、P7、P8、P12 投 P2，P5 出局。夜里 P7 死亡。",
        "focus": [
            sample("P10", "P10 从竞选警长到白天都在追问验人计划和狼坑。", "问题始终能被公开信息核对，最后一票也和追问结果一致。", "第二天复述两边承诺过的警徽流，再拆站 P5 的票。", "P10 要求两边报警徽流", "P10 追问 P5", "P10 投 P5"),
            sample("P8", "P8 公开认 P5，并把票投向 P2。", "对跳回合里站边可以明确，但必须说明为什么接受 P5 的查杀和警徽流。", "下一轮把认 P5 的第一理由说透，再解释 P5 出局后哪些位置需要回头看。", "P8 认 P5", "P5 查杀 P2", "P8 投 P2"),
        ],
        "hook": "12 人标准局形成预言家对跳和七比五票型，警长归票把 P5 投出。",
        "good": "结合警徽流、警长归票和票型核对倒钩与冲票；屠边局还要留意神职暴露。",
        "wolf": "可以利用对跳分散注意力，让部分位置冲票、部分位置保留回旋空间。",
        "hidden": {"identities": {"P2": "预言家", "P5": "狼人", "P7": "女巫", "P8": "狼人", "P11": "守卫", "P12": "狼人"}},
    },
    {
        "case_id": "case_008",
        "source_id": "src_003",
        "board": "12人标准局：预言家、女巫、猎人、守卫、4狼人、4平民",
        "count": 12,
        "win": "kill_all",
        "sheriff": True,
        "text": "第零夜平安夜。第一天竞选警长时，P3 跳预言家给 P12 金水，P7 退水后说更想听警下发言。P3 当选警长。白天 P4 怀疑 P8 聊得少，P6 认为 P4 把抗推位找得太早。P9 要求每个人给独立理由。P3 归票 P8。投票时 P1、P3、P4、P5、P10 投 P8，P2、P6、P7、P8、P9、P11、P12 投 P4，P4 出局。夜里 P9 死亡，警徽仍在 P3。",
        "focus": [
            sample("P9", "P9 要求每个推票玩家给独立理由，并投向 P4。", "屠城局里，这种追问能减少无理由抗推，帮助保住白天轮次。", "复盘时把 P4 和 P8 两边的独立理由列出来，确认谁只是跟票。", "P9 要求独立理由", "P9 投 P4", "P4 出局"),
            sample("P4", "P4 很早把聊得少的 P8 推进抗推位。", "屠城局要关注轮次成本。只凭信息量不够就归票，容易把白天浪费在错误目标。", "说清 P8 哪段发言有问题，别只用聊得少作为出人理由。", "P4 怀疑 P8", "P6 质疑 P4", "P4 出局"),
        ],
        "hook": "警长归票 P8，但多数票转向 P4；屠城规则放大了白天抗推成本。",
        "good": "按总人数和轮次看每次抗推成本，同时核对警长归票和多数票分歧。",
        "wolf": "可以利用警长归票与场上多数票的错位制造争论，让好人花时间拆责任。",
        "hidden": {"identities": {"P3": "预言家", "P4": "狼人", "P6": "平民", "P8": "平民", "P9": "女巫", "P12": "平民"}},
    },
    {
        "case_id": "case_009",
        "source_id": "src_003",
        "board": "12人标准局：预言家、女巫、猎人、守卫、4狼人、4平民",
        "count": 12,
        "win": "kill_all",
        "sheriff": False,
        "text": "第零夜平安夜。第一天 P1 跳预言家给 P11 金水，P5 对跳并说 P1 是查杀。P2 要求两边说下一验。P6 认为 P5 的查杀太方便，P8 则认为 P1 发言太短。投票时 P1、P2、P3、P6、P9、P11、P12 投 P5，P4、P5、P7、P8、P10 投 P1，P5 出局。夜里 P6 死亡。",
        "focus": [
            sample("P2", "P2 要求两边说下一验，最后投 P5。", "无警长时，这类问题比套用额外流程更直接。屠城局还要把每轮出局和总人数一起看。", "下一轮复述两边给过的下一验，再问 P8 为什么更在意 P1 发言短。", "P2 要求两边说下一验", "P2 投 P5", "P6 夜里死亡"),
            sample("P8", "P8 认为 P1 发言太短，把票投给 P1。", "发言短可以追问，但单独作为出人理由不够。", "补充 P1 哪个关键问题没回答，再说明 P5 出局后你会不会调整站边。", "P8 质疑 P1 发言", "P8 投 P1", "P5 出局"),
        ],
        "hook": "12 人无警长屠城局依靠下一验、发言质量和七比五票型拆对跳。",
        "good": "直接比较验人理由和下一验，按总人数安排轮次，不引入警长环节。",
        "wolf": "可以放大预言家发言长短的争议，但要避免几个人用同一套理由冲票。",
        "hidden": {"identities": {"P1": "预言家", "P5": "狼人", "P6": "平民", "P8": "狼人", "P11": "平民"}},
    },
    {
        "case_id": "case_010",
        "source_id": "src_005",
        "board": "12人白狼王守卫局：3普通狼人、白狼王、预言家、女巫、猎人、守卫、4平民",
        "count": 12,
        "win": "kill_side",
        "sheriff": True,
        "text": "第零夜平安夜。第一天竞选警长时，P3 跳预言家给 P8 金水，P6 对跳给 P11 金水。P9 要求两边报验人计划。P3 当选警长并归票 P6。投票时 P1、P2、P3、P7、P8、P9、P12 投 P6，P4、P5、P6、P10、P11 投 P3，P6 出局。P6 发动白狼王技能带走 P4。夜里 P10 死亡。",
        "focus": [
            sample("P9", "P9 要求两边报验人计划，白天投 P6。", "追问与落票保持一致。白狼王带人后，还要避免把 P4 的身份想得太满。", "先整理 P4 留下的发言，再拆投 P3 的其他位置。", "P9 要求验人计划", "P9 投 P6", "P6 带走 P4"),
            sample("P11", "P11 收到 P6 的金水，最后投 P3。", "白狼王事件出现后，你的第一天站边会被重新核对。", "解释为什么接受 P6 的金水和对跳发言，再说清 P6 出局后哪些判断需要调整。", "P6 给 P11 金水", "P11 投 P3", "P6 带走 P4"),
        ],
        "hook": "白狼王被放逐后公开带走 P4，新增信息容易盖住第一天站边理由。",
        "good": "警徽和白狼王带人都要单独记录，屠边局还要核对神职边与平民边剩余位置。",
        "wolf": "利用白狼王带人的多义性制造争论，把讨论从其他票型位置移开。",
        "hidden": {"identities": {"P3": "预言家", "P6": "白狼王", "P11": "狼人", "P12": "守卫"}},
    },
    {
        "case_id": "case_011",
        "source_id": "src_013",
        "board": "12人狼美人骑士局：3普通狼人、狼美人、预言家、女巫、猎人、骑士、4平民",
        "count": 12,
        "win": "kill_side",
        "sheriff": True,
        "text": "第零夜平安夜。第一天竞选警长时，P2 跳预言家给 P10 金水，P7 对跳并给 P4 查杀。P5 说想看警下 P4 的表水。P2 当选警长。白天 P4 表水说 P7 的查杀没有验人心路，P8 仍坚持先出 P4。P2 归票 P7。投票时 P1、P2、P3、P5、P6、P9、P10 投 P7，P4、P7、P8、P11、P12 投 P4，P7 出局。夜里 P6 死亡。",
        "focus": [
            sample("P4", "P4 在警下接到查杀后，围绕验人心路完成表水。", "被查杀位不能只喊冤，你已经给出可核对的问题，下一步还要交代狼坑。", "继续报出最怀疑的位置，并说明 P8 为什么仍坚持出你。", "P7 查杀 P4", "P4 质疑验人心路", "P8 坚持出 P4"),
            sample("P8", "P8 在 P4 表水后仍坚持先出 P4。", "坚持归票可以，但要回应 P4 提出的验人心路问题。", "说明你为什么接受 P7 的查杀，再讲清什么信息会让你改票。", "P4 完成表水", "P8 坚持出 P4", "P7 出局"),
        ],
        "hook": "狼美人骑士板第一天围绕警下查杀和表水展开，警长归票对跳方。",
        "good": "先比较查杀心路、警下表水和警长归票，再留意特殊角色暴露后的屠边压力。",
        "wolf": "可以利用查杀位和坚持出人的位置制造绑定感，但不要把特殊角色信息说满。",
        "hidden": {"identities": {"P2": "预言家", "P4": "平民", "P7": "狼美人", "P8": "狼人", "P10": "平民"}},
    },
    {
        "case_id": "case_012",
        "source_id": "src_014",
        "board": "12人石像鬼守墓人局：3普通狼人、石像鬼、预言家、女巫、猎人、守墓人、4平民",
        "count": 12,
        "win": "kill_side",
        "sheriff": True,
        "text": "第零夜平安夜。第一天竞选警长时，P1 跳预言家给 P9 金水，P4 对跳给 P12 金水。P6 退水后要求两边解释验人计划。P1 当选警长并归票 P4。白天 P7 认为 P4 的发言更连贯，P10 追问 P7 为什么忽略 P1 的金水视角。投票时 P1、P2、P5、P6、P9、P10、P11 投 P4，P3、P4、P7、P8、P12 投 P1，P4 出局。夜里 P5 死亡。",
        "focus": [
            sample("P7", "P7 认为 P4 发言更连贯，把票投向 P1。", "站边理由有方向，但还没回应 P10 提到的金水视角。", "把 P4 哪段发言更连贯说具体，再解释你怎么看 P9 的金水。", "P7 认 P4", "P10 追问 P7", "P7 投 P1"),
            sample("P10", "P10 追问 P7 为什么忽略 P1 的金水视角，最后投 P4。", "追问能把站边拉回公开信息，下一轮还要结合夜里死亡继续核对。", "继续问投 P1 的玩家各自理由，别把他们当成同一种站边。", "P10 追问 P7", "P10 投 P4", "P5 夜里死亡"),
        ],
        "hook": "石像鬼守墓人局第一天先按公开对跳和票型复盘，不预支隐藏能力信息。",
        "good": "只用公开验人、警徽和票型推进，特殊角色能力未公开时不要提前代入。",
        "wolf": "可以利用特殊板子的信息复杂度制造多种解释，但发言仍要落在公开票型。",
        "hidden": {"identities": {"P1": "预言家", "P4": "狼人", "P7": "石像鬼", "P9": "平民", "P10": "守墓人"}},
    },
    {
        "case_id": "case_013",
        "source_id": "src_015",
        "board": "9人熊局：熊、女巫、猎人、3狼人、3平民",
        "count": 9,
        "win": "kill_all",
        "sheriff": False,
        "text": "第零夜平安夜。第一天 P1 说熊没有咆哮，邻座信息先留着。P3 认为 P6 一直重复别人观点，P6 只说先跟多数。P8 追问 P3 是否有第二个怀疑位。投票时 P1、P2、P3、P5、P8 投 P6，P4、P6、P7、P9 投 P3，P6 出局。夜里 P8 死亡。",
        "focus": [
            sample("P6", "P6 被追问时只说先跟多数，最后成为出局位。", "屠城局里，跟多数会浪费自己的发言机会，也会让别人难以判断你有没有独立视角。", "报出一个最怀疑的位置和一个暂时认好的位置，再说清这一票的理由。", "P3 质疑 P6", "P6 说跟多数", "P6 出局"),
            sample("P3", "P3 点出 P6 重复观点，但被 P8 追问第二个怀疑位。", "抓到信息量问题后，还要避免只盯单点。", "补出第二个需要听发言的位置，再解释为什么先出 P6。", "P3 质疑 P6", "P8 追问 P3", "P3 投 P6"),
        ],
        "hook": "熊局没有启用警长，首日围绕跟票和单点怀疑形成票型。",
        "good": "按总人数和轮次看抗推成本，要求跟票位交出独立理由。",
        "wolf": "可以利用单点怀疑制造抗推，但重复观点太多会让跟票位暴露。",
        "hidden": {"identities": {"P1": "熊", "P3": "平民", "P6": "狼人", "P8": "女巫"}},
    },
    {
        "case_id": "case_014",
        "source_id": "src_016",
        "board": "10人野孩子局：野孩子、预言家、女巫、猎人、3狼人、3平民",
        "count": 10,
        "win": "kill_all",
        "sheriff": False,
        "text": "第零夜平安夜。第一天 P2 跳预言家给 P9 金水，P5 说先认单边预但要听下一验。P7 认为 P3 一直在重复 P5，P3 回应说只是赞同。P10 提醒大家别只打聊得少的位置。投票时 P1、P2、P4、P6、P7、P9 投 P3，P3、P5、P8、P10 投 P7，P3 出局。夜里 P5 死亡。",
        "focus": [
            sample("P3", "P3 被认为重复 P5 的观点，回应时只说自己赞同。", "赞同可以，但缺少自己的判断过程，会在屠城局里成为方便的抗推位。", "补一句你认同 P5 的具体理由，再给出自己最想追问的位置。", "P7 质疑 P3", "P3 说只是赞同", "P3 出局"),
            sample("P10", "P10 提醒大家别只打聊得少的位置，最后投 P7。", "你的提醒能减少简单抗推，但还需要说明为什么把票落到 P7。", "解释 P7 推 P3 的哪一步太快，再结合 P5 夜死回头看。", "P10 反对只打聊得少", "P10 投 P7", "P5 夜里死亡"),
        ],
        "hook": "野孩子娱乐板无警长，单边预之外的主线是重复观点和抗推节奏。",
        "good": "按总人数安排轮次，要求单边预报下一验，也要避免把聊得少直接写成身份结论。",
        "wolf": "可以把重复观点包装成抗推理由，但要防止推票过快让票型变得整齐。",
        "hidden": {"identities": {"P2": "预言家", "P3": "平民", "P5": "野孩子", "P7": "狼人", "P10": "猎人"}},
    },
    {
        "case_id": "case_015",
        "source_id": "src_004",
        "board": "8人自定义娱乐局：预言家、守卫、猎人、2狼人、3平民",
        "count": 8,
        "win": "kill_side",
        "sheriff": True,
        "text": "第零夜平安夜。第一天竞选警长时，P2 跳预言家给 P8 金水，留下 P4、P6 的警徽流。P5 上警但退水，提醒警下玩家要给站边理由。P2 当选警长。白天 P3 认为 P7 一直跟着 P5 的问题走，P7 说自己只是想听完。P2 归票 P7。投票时 P1、P2、P3、P4、P8 投 P7，P5、P6、P7 投 P3，P7 出局。夜里 P4 死亡，警徽仍在 P2。",
        "focus": [
            sample("P5", "P5 上警后退水，提醒警下玩家给出站边理由，最后投 P3。", "有警长时，退水发言也要和最终落票连起来。你需要解释为什么没有跟警长归票。", "说明 P3 哪个点比 P7 更值得出，再看夜里 P4 死亡有没有改变判断。", "P5 上警后退水", "P5 投 P3", "P2 归票 P7"),
            sample("P7", "P7 被认为一直跟着 P5 的问题走，表水时只说想听完。", "跟着问题走却不交自己的结论，很容易在屠边局成为抗推位。", "报出你暂时认好的位置和最怀疑的位置，再解释为什么投 P3。", "P3 质疑 P7", "P7 说想听完", "P7 投 P3"),
        ],
        "hook": "8 人自定义局启用警长，退水位置和警长归票出现分歧。",
        "good": "结合上警、退水、警下站边和警长归票拆票型，同时关注神职边和平民边剩余位置。",
        "wolf": "可以利用退水位与警长归票的分歧制造错位，但不要让跟票关系过于明显。",
        "hidden": {"identities": {"P2": "预言家", "P5": "平民", "P7": "狼人", "P8": "平民"}},
    },
]


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows), encoding="utf-8")


def rule_analysis(win_condition: str, has_sheriff: bool) -> str:
    win = "屠边规则下，要留意神职边和平民边哪一侧更接近被清空。" if win_condition == "kill_side" else "屠城规则下，要一起看总人数、剩余轮次和抗推成本。"
    sheriff = "有警长时，上警、警下、警徽归属和警长归票都要单独核对。" if has_sheriff else "本局无警长，只比较公开发言、验人计划和票型。"
    return win + sheriff


def advice_block(title: str, phenomenon: str, analysis: str, advice: str, evidence: list[str]) -> dict:
    return {"title": title, "phenomenon": phenomenon, "analysis": analysis, "advice": advice, "evidence_refs": evidence}


def assistant_answer(scenario: dict) -> dict:
    evidence = [item for focus in scenario["focus"] for item in focus["evidence_refs"]][:4]
    rule = rule_analysis(scenario["win"], scenario["sheriff"])
    return {
        "schema_version": "wolflens_sft_v0",
        "selected_player_advice": deepcopy(scenario["focus"][0]),
        "good_faction_advice": advice_block("好人阵营建议", scenario["hook"], rule + scenario["good"], scenario["good"], evidence),
        "wolf_faction_advice": advice_block("狼人阵营建议", scenario["hook"], rule + scenario["wolf"], scenario["wolf"], evidence),
        "review_summary": advice_block("复盘总结", scenario["hook"], rule + "复盘时先还原当时可见信息，再看发言、票型和夜里公开结果怎么连起来。", "按时间顺序回头看每个站边理由，把能核对的原话和最终票放在一起。", evidence),
        "quality_flags": [],
    }


def enrich_sources() -> None:
    rows = read_jsonl(CURATION / "sources.jsonl")
    by_id = {row["source_id"]: row for row in rows}
    for row in rows:
        row["source_usage_note"] = row.get("source_usage_note") or USAGE_NOTE
        if row["source_id"] == "src_001":
            row["notes"] = "用于核对 6 人角色配置。胜利规则和警长环节由通用前置选项独立填写。"
    for source_id, title, url, source_type, notes in EXTRA_SOURCES:
        by_id[source_id] = {
            "source_id": source_id,
            "title": title,
            "url": url,
            "source_type": source_type,
            "license_note": "公开页面索引；仅保留 URL 与人工短备注。",
            "crawl_allowed": "manual_only" if source_type == "video_page" else "unknown",
            "expected_value": "language_style" if source_type == "video_page" else "case_reconstruction",
            "notes": notes,
            "source_usage_note": USAGE_NOTE,
        }
    write_jsonl(CURATION / "sources.jsonl", list(by_id.values()))


def write_batch() -> None:
    source_urls = {row["source_id"]: row["url"] for row in read_jsonl(CURATION / "sources.jsonl")}
    raw_rows = []
    case_rows = []
    for index, scenario in enumerate(SCENARIOS, start=1):
        raw_id = f"raw_{index:03d}"
        board_config = f"{scenario['board']}；{'屠边' if scenario['win'] == 'kill_side' else '屠城'}；{'有警长' if scenario['sheriff'] else '无警长'}"
        raw_rows.append(
            {
                "raw_id": raw_id,
                "source_id": scenario["source_id"],
                "title": scenario["board"] + "公共局势原创重构草稿",
                "text": scenario["text"] + " 复盘建议要结合站边、票型、刀口和规则节奏，给出好人追问与狼人利用角度。",
                "text_length": len(scenario["text"] + " 复盘建议要结合站边、票型、刀口和规则节奏，给出好人追问与狼人利用角度。"),
                "source_type": "manual_reconstruction",
                "created_at": CREATED_AT,
                "notes": "依据公开规则索引人工原创重构；不是网页或视频正文。",
                "source_url": source_urls[scenario["source_id"]],
                "source_usage_note": USAGE_NOTE,
                "status": "ok",
            }
        )
        case_rows.append(
            {
                "case_id": scenario["case_id"],
                "source_raw_id": raw_id,
                "source_url": source_urls[scenario["source_id"]],
                "source_usage_note": USAGE_NOTE,
                "board_config": board_config,
                "win_condition": scenario["win"],
                "has_sheriff": scenario["sheriff"],
                "players": players(scenario["count"]),
                "selected_player": scenario["focus"][0]["player_id"],
                "selected_player_samples": scenario["focus"],
                "current_phase": "第一夜结束",
                "public_game_text": scenario["text"],
                "hidden_truth_for_dataset_construction": scenario["hidden"],
                "human_analysis_notes": "原创公共局势重构。隐藏身份仅供数据构造；训练输入只保留公开事件。",
                "rewrite_status": "completed",
                "assistant_answer": assistant_answer(scenario),
            }
        )
    write_jsonl(CURATION / "raw_texts.jsonl", raw_rows)
    write_jsonl(CURATION / "case_notes.jsonl", case_rows)


def main() -> None:
    enrich_sources()
    write_batch()
    print(f"seeded {len(SCENARIOS)} reviewed case note(s) and {len(SCENARIOS) * 2} SFT player variant(s)")


if __name__ == "__main__":
    main()
