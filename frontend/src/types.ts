export type Step = "input" | "correct" | "output";

export type ActionType = "vote" | "protect" | "check" | "death";

export interface Player {
  id: string;
  name: string;
  seat: number;
  alive: boolean;
  avatar: number;
  stance: string;
}

export interface GameEvent {
  id: string;
  type: ActionType;
  actor?: string;
  target?: string;
  label: string;
  content: string;
  phase: string;
}

export interface BoardConfig {
  preset: string;
  playerCount: number;
  customText: string;
}

export interface AdviceNode {
  label: string;
  text: string;
  detail: string;
}

export interface AdviceChain {
  id: string;
  title: string;
  accent: "purple" | "green" | "blue";
  avatarKind: "player" | "faction" | "wolf";
  playerId?: string;
  nodes: AdviceNode[];
  hint: string;
}
