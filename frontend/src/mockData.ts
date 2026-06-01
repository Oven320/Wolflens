import type { AdviceChain, BoardConfig, GameEvent, Player } from "./types";

export const players: Player[] = [
  { id: "P1", name: "阿洛", seat: 1, alive: false, avatar: 0, stance: "P1 线焦点" },
  { id: "P2", name: "小月", seat: 2, alive: true, avatar: 1, stance: "强推位" },
  { id: "P3", name: "雷克斯", seat: 3, alive: true, avatar: 2, stance: "偏 P4" },
  { id: "P4", name: "艾薇", seat: 4, alive: false, avatar: 3, stance: "P4 线焦点" },
  { id: "P5", name: "诺亚", seat: 5, alive: true, avatar: 4, stance: "保留回退" },
  { id: "P6", name: "佐伊", seat: 6, alive: true, avatar: 5, stance: "观望" },
  { id: "P7", name: "芬恩", seat: 7, alive: true, avatar: 6, stance: "跟票位" },
  { id: "P8", name: "凯", seat: 8, alive: true, avatar: 7, stance: "中立" },
  { id: "P9", name: "赛奇", seat: 9, alive: true, avatar: 8, stance: "发言少" },
  { id: "P10", name: "麦克", seat: 10, alive: true, avatar: 9, stance: "补充信息" }
];

export const events: GameEvent[] = [
  {
    id: "E1",
    type: "check",
    actor: "P1",
    target: "P4",
    label: "P1 查验 P4",
    content: "P1 跳预言家，说昨晚查杀 P4。",
    phase: "第 1 天 白天"
  },
  {
    id: "E2",
    type: "check",
    actor: "P4",
    target: "P1",
    label: "P4 反跳 P1",
    content: "P4 反跳预言家，并指认 P1 是狼。",
    phase: "第 1 天 白天"
  },
  {
    id: "E3",
    type: "vote",
    actor: "P2",
    target: "P1",
    label: "P2 推 P1",
    content: "P2 强推 P1，但暂时没有给出完整站边理由。",
    phase: "第 1 天 投票前"
  },
  {
    id: "E4",
    type: "vote",
    actor: "P5",
    target: "P4",
    label: "P5 投 P4",
    content: "P5 认为两个预言家都要听，但投票落在 P4。",
    phase: "第 1 天 投票"
  },
  {
    id: "E5",
    type: "death",
    actor: "系统",
    target: "P4",
    label: "P4 出局",
    content: "第一轮最终 P4 出局。",
    phase: "第 1 天 放逐"
  },
  {
    id: "E6",
    type: "death",
    actor: "狼人",
    target: "P1",
    label: "P1 夜死",
    content: "第二晚 P1 死亡，预言家对跳关系发生变化。",
    phase: "第 2 夜"
  },
  {
    id: "E7",
    type: "protect",
    actor: "P6",
    target: "P5",
    label: "P6 保 P5",
    content: "P6 表示 P5 没有急着站死边，暂时偏好。",
    phase: "第 2 天 白天"
  }
];

export const boardConfig: BoardConfig = {
  preset: "标准版-10人局",
  playerCount: 10,
  customText: "3狼 1预言家 1女巫 1猎人 4村民"
};

export const previewLines = [
  "阿洛：我跳预言家，P4 是查杀",
  "小月：我今天更想先推 P1",
  "艾薇：我反跳，P1 才是狼",
  "诺亚：两个预言家都先听完"
];

export const adviceChains: AdviceChain[] = [
  {
    id: "personal",
    title: "个人建议",
    accent: "purple",
    avatarKind: "player",
    playerId: "P2",
    hint: "点击逻辑链查看详细依据",
    nodes: [
      { label: "你现在", text: "信息过载", detail: "你同时在处理 P1/P4 对跳、P4 出局和 P1 夜死，容易把夜死结果直接当成定论。" },
      { label: "原因", text: "线索分散", detail: "白天票型、身份声明和夜晚死亡属于三类不同证据，需要分开验证。" },
      { label: "建议", text: "先盯 1-2 个关键位", detail: "先问 P2 为什么必须推 P1，再问 P5 投 P4 是认 P1 真还是觉得 P4 表水差。" }
    ]
  },
  {
    id: "faction",
    title: "阵营建议",
    accent: "green",
    avatarKind: "faction",
    hint: "点击逻辑链查看详细依据",
    nodes: [
      { label: "好人优势", text: "已有可信线索", detail: "对跳、放逐和夜死三条线都能提供信息，但不能只看单点。" },
      { label: "最佳打法", text: "先验真，再归票", detail: "让站边者给出可检查的第一理由，避免只靠情绪归票。" },
      { label: "目标", text: "缩小嫌疑范围", detail: "把强推但理由少、跟票无独立理由、夜死后改口的人分层复查。" }
    ]
  },
  {
    id: "review",
    title: "复盘总结",
    accent: "blue",
    avatarKind: "wolf",
    hint: "点击逻辑链查看详细依据",
    nodes: [
      { label: "关键线索", text: "3 条强信号", detail: "P1 查杀 P4、P4 反跳 P1、P4 出局后 P1 夜死，是本局主线。" },
      { label: "核心判断", text: "风险偏高", detail: "当前不是定狼结论，而是优先复查谁推动了错误或过早的票型。" },
      { label: "下一步", text: "验证、隔离、决策", detail: "验证站边理由，隔离夜死带来的情绪判断，再决定下一轮归票方向。" }
    ]
  }
];
