from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STYLE_DIR = ROOT / "data" / "style_corpus"
SOURCES_PATH = STYLE_DIR / "sources_style_index.jsonl"
TERMS_PATH = STYLE_DIR / "werewolf_terms.json"
PHRASE_BANK_PATH = STYLE_DIR / "natural_phrase_bank.json"
BAD_PHRASES_PATH = STYLE_DIR / "bad_ai_phrases.json"
REWRITE_EXAMPLES_PATH = STYLE_DIR / "rewrite_examples.jsonl"


TERMS = {
    "表水": "被怀疑时解释自己的视角、票型或发言动机。",
    "对跳": "两名或多名玩家同时声明同一关键身份。",
    "悍跳": "狼人强行跳神职或关键身份抢轮次。",
    "金水": "预言家查验为好人的结果。",
    "查杀": "预言家查验为狼人的结果。",
    "站边": "选择相信某一条身份或逻辑主线。",
    "倒钩": "狼人表面站真预或打队友来做高自己身份。",
    "冲锋": "狼人明显帮队友或悍跳位强推票。",
    "深水": "长期不进焦点、发言少但没有被处理的位置。",
    "抗推": "被场上压力推成出局候选的位置。",
    "归票": "在白天末段收束票型，明确建议投谁。",
    "警徽流": "有警长规则时，预言家安排后续验人和警徽传递的信息链。",
    "狼坑": "当前视角下优先怀疑的狼人候选集合。",
    "票型": "投票分布及其中体现的站边、冲票、跟票关系。",
    "跟票": "缺少独立理由，顺着别人压力投票。",
    "打太极": "发言绕开核心问题，只给模糊态度。",
    "聊爆": "发言出现明显视角漏洞或规则/身份矛盾。",
    "做身份": "通过发言、投票或站边让自己看起来更像好人。",
    "顺水推舟": "借已有压力继续推进某个出局位。",
    "补逻辑": "把前面的态度、票型或站边理由补成可核对链条。",
    "压力位": "已经被多人点名、投票或要求表水的位置。",
    "收束位": "在后置位把分散怀疑压成具体出局建议的位置。",
}


PHRASE_BANK = [
    {
        "scene": "开局保留态度",
        "phrases": [
            "先别急着跟票，等后置位聊完再看。",
            "这轮我先不把话说死，后面看他怎么补。",
            "目前只能说有点像，还没到直接打死。",
            "平安夜信息少，先听谁敢把第一怀疑位放出来。",
        ],
    },
    {
        "scene": "表水",
        "phrases": [
            "我这轮可以被问，但别只拿一句话压我。",
            "我先把票和发言对一下，哪里断了你们再打。",
            "我不是没态度，只是前面信息太少，先给一个顺序。",
            "这张牌要是要出我，至少把我哪一票不对说清楚。",
        ],
    },
    {
        "scene": "追问",
        "phrases": [
            "你别只说像，先说是哪一句让你这么站。",
            "这个点我没听懂，你是打发言，还是打票型？",
            "你如果认他不好，第一理由到底是哪一个？",
            "别绕，先回答你为什么从他转到我。",
        ],
    },
    {
        "scene": "站边",
        "phrases": [
            "我现在暂时站这边，但不是铁站，后面看补发言。",
            "这边至少有验人链，另一边现在只有情绪。",
            "我认他偏真，是因为他说得出倒牌后谁要回头看。",
            "这边的视角顺一点，但还得看票怎么落。",
        ],
    },
    {
        "scene": "打预言家",
        "phrases": [
            "你跳身份可以，但验人心路别省。",
            "只报查杀不够，你得说为什么第一晚验他。",
            "你这条验人链断了一截，警徽流也没铺明白。",
            "如果你是真预，倒牌后场上先回头看谁？",
        ],
    },
    {
        "scene": "打悍跳",
        "phrases": [
            "这个跳法像抢轮次，结果有，心路太薄。",
            "他不是不能跳，但跳完只压票，没有解释验人理由。",
            "这张像悍跳的点在于，他一直让大家先出人。",
            "我先不认他真，除非他把后续验人顺序补出来。",
        ],
    },
    {
        "scene": "打倒钩",
        "phrases": [
            "他站得太舒服了，像在真预身后做身份。",
            "这票看着帮好人，但落点太安全。",
            "如果这是倒钩，问题就在他一直不愿意打死队友。",
            "他保留得太圆，谁倒都能回头解释。",
        ],
    },
    {
        "scene": "打跟票",
        "phrases": [
            "这票跟得太舒服了，像是顺着场上压力走。",
            "你不是第一个打他的人，但你这票落得很顺。",
            "如果你认这个出局位，得给你自己的第一理由。",
            "你这票像补刀，不像自己盘出来的。",
        ],
    },
    {
        "scene": "打收束位",
        "phrases": [
            "他这个位置像是在帮前面的压力收口。",
            "前面有人开枪，他后面负责把票收起来。",
            "这个收束如果没有独立理由，就很像借势带票。",
            "末置位可以归票，但不能只把前面的怀疑重复一遍。",
        ],
    },
    {
        "scene": "打发言空",
        "phrases": [
            "这段聊得太安全了，没真正落到人。",
            "他一直在讲原则，但没有给第一怀疑位。",
            "听起来像在表水，但没有把狼坑排出来。",
            "谁都点一点，最后等于谁都没打。",
        ],
    },
    {
        "scene": "遗言",
        "phrases": [
            "我这轮出局可以认，但别把票型放过去。",
            "明天重点看谁跟得最轻松。",
            "不要只看我被推出去，要看谁从我出局里获利。",
            "我走了以后先看那张补票，不要让他混过去。",
        ],
    },
    {
        "scene": "夜死复盘",
        "phrases": [
            "这刀不一定说明他全对，但说明有人不想让他继续聊。",
            "先看谁因为这刀身份变高，再看谁被这刀救了。",
            "夜里倒这张牌，白天他点过的人都要回头看一遍。",
            "别只盘刀口，也要看谁拿刀口顺水推舟。",
        ],
    },
    {
        "scene": "放逐复盘",
        "phrases": [
            "这轮出局不只看谁投了，还要看谁投得最轻。",
            "如果这个出局位是好人，末置收票的人压力最大。",
            "如果出对了，别让倒钩位靠这票直接洗白。",
            "票型里最要看的不是第一票，是最后补上的那几票。",
        ],
    },
    {
        "scene": "好人阵营建议",
        "phrases": [
            "好人先别散票，把每个人的第一理由摊开。",
            "先追问补票位，再看谁一直不愿意给狼坑。",
            "不要只听身份结果，验人链、发言和票型要能对上。",
            "这轮可以先压一个最解释不动的位置，不要让焦点乱飞。",
        ],
    },
    {
        "scene": "狼人阵营建议",
        "phrases": [
            "狼队别几个人一起冲，留一个人在后面做回头空间。",
            "可以顺着好人的分歧推，但别把话说成铁逻辑。",
            "焦点位要有人打，有人保留，票型才不显得太整齐。",
            "如果好人开始追票型，就不要继续裸冲同一个点。",
        ],
    },
]


BAD_AI_PHRASES = [
    "他至少说过",
    "公开记录是",
    "做得好的地方是有主动表达",
    "这局不是单纯旁观位",
    "D1首置位表达位",
    "稳妥选择是先回应点到自己的人",
    "风险是投到某某后别人会追问",
    "讲清楚理由",
    "不要被带节奏",
    "看票型",
    "制造混乱",
    "进行分析",
    "该模块",
    "解释自己的逻辑",
]


REWRITE_EXAMPLES = [
    {
        "scene": "开局保留态度",
        "bad": "P3 先发言，说平安夜信息不多，今天不想一上来就听谁声音大。",
        "good": "P3 说平安夜没死人，信息不算多，先别急着跟票。谁要跳身份也行，但别只丢结果，起码把验人心路说一下。",
    },
    {
        "scene": "打发言空",
        "bad": "P4 说 P3 这段话听着像好人开局，但也可能只是安全发言。",
        "good": "P4 说 P3 这轮聊得不差，但偏安全，还没真正落到人。现在先不认死，后面看他怎么投。",
    },
    {
        "scene": "打太极",
        "bad": "P6 说 P5 这段话有点绕。",
        "good": "P6 说 P5 有点打太极，谁都点一下，但没有把主怀疑讲死。",
    },
    {
        "scene": "个人建议",
        "bad": "P1 这局不是单纯旁观位：D1首置位表达位、D2中置位表达位。",
        "good": "P1 前两天都不是隐身位：第一天主动给过判断，第二天又把票压到 P2，所以这张牌一定会被问“你为什么从上一轮转到 P2”。",
    },
    {
        "scene": "个人建议",
        "bad": "风险是投到 P2 后别人会追问这票和前面发言是否一致。",
        "good": "问题在于，P1 投 P2 这一下如果讲不细，很容易被 P2 反打成“你是看我进焦点才补票”。",
    },
    {
        "scene": "个人建议",
        "bad": "稳妥选择是先回应点到自己的人。",
        "good": "更稳的打法是先把自己那张 P2 票补明白：P2 哪一句在转移焦点，P2 哪一票和他的发言对不上。",
    },
]


def _load_sources() -> list[dict[str, object]]:
    if not SOURCES_PATH.exists():
        return []
    rows = []
    for line in SOURCES_PATH.read_text(encoding="utf-8-sig").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def main() -> None:
    STYLE_DIR.mkdir(parents=True, exist_ok=True)
    sources = _load_sources()
    TERMS_PATH.write_text(json.dumps(TERMS, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    PHRASE_BANK_PATH.write_text(
        json.dumps(
            {
                "schema_version": "wolflens_style_phrase_bank_v1",
                "source_count": len(sources),
                "copyright_policy": "短语为原创归纳表达；来源只作风格索引，不复制长文。",
                "scenes": PHRASE_BANK,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    BAD_PHRASES_PATH.write_text(json.dumps(BAD_AI_PHRASES, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with REWRITE_EXAMPLES_PATH.open("w", encoding="utf-8") as handle:
        for row in REWRITE_EXAMPLES:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(
        json.dumps(
            {
                "status": "ok",
                "terms": len(TERMS),
                "scenes": len(PHRASE_BANK),
                "phrases": sum(len(scene["phrases"]) for scene in PHRASE_BANK),
                "rewrite_examples": len(REWRITE_EXAMPLES),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
