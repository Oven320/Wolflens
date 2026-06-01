import { useMemo } from "react";
import type { ActionType, GameEvent, Player } from "../types";
import { ChibiAvatar } from "./ChibiAvatar";

const actionColor: Record<ActionType, string> = {
  vote: "#4A8AF4",
  protect: "#4ECB71",
  check: "#9B6DFF",
  death: "#F2596B"
};

const actionLabel: Record<ActionType, string> = {
  vote: "投票",
  protect: "保护",
  check: "查验",
  death: "出局"
};

interface RelationRingProps {
  players: Player[];
  events: GameEvent[];
  selectedPlayer: string;
  selectedAction: string;
  visibleTypes: Record<ActionType, boolean>;
  onSelectPlayer: (playerId: string) => void;
  onSelectAction: (eventId: string) => void;
}

export function RelationRing({
  players,
  events,
  selectedPlayer,
  selectedAction,
  visibleTypes,
  onSelectPlayer,
  onSelectAction
}: RelationRingProps) {
  const w = 720;
  const h = 590;
  const cx = w / 2;
  const cy = h / 2 + 6;
  const r = 230;

  const positions = useMemo(() => {
    const map = new Map<string, { x: number; y: number; angle: number }>();
    players.forEach((player, index) => {
      const angle = (index / players.length) * Math.PI * 2 - Math.PI / 2;
      map.set(player.id, {
        x: cx + r * Math.cos(angle),
        y: cy + r * Math.sin(angle),
        angle
      });
    });
    return map;
  }, [players]);

  const arrows = events.filter((event) => visibleTypes[event.type]);

  return (
    <div className="relative mx-auto h-[620px] w-full max-w-[760px]">
      <svg className="absolute inset-0 h-full w-full" viewBox={`0 0 ${w} ${h}`} aria-label="玩家关系图">
        <defs>
          {Object.entries(actionColor).map(([type, color]) => (
            <marker id={`arrow-${type}`} key={type} markerWidth="12" markerHeight="10" refX="10" refY="5" orient="auto">
              <path d="M0,0 L12,5 L0,10 Z" fill={color} />
            </marker>
          ))}
          <filter id="ring-shadow" x="-20%" y="-20%" width="140%" height="140%">
            <feDropShadow dx="0" dy="16" stdDeviation="18" floodColor="#8AA4E8" floodOpacity=".18" />
          </filter>
        </defs>
        <rect x="6" y="8" width={w - 12} height={h - 16} rx="44" fill="rgba(255,255,255,.72)" />
        <circle cx={cx} cy={cy} r={r + 7} fill="none" stroke="#DDE8FF" strokeWidth="10" opacity=".85" />
        <circle cx={cx} cy={cy} r={r} fill="#fff" stroke="#CFE0FF" strokeWidth="2" filter="url(#ring-shadow)" />
        <circle cx={cx - 210} cy={cy - 140} r="72" fill="#F1F7FF" opacity=".8" />
        <circle cx={cx + 220} cy={cy + 150} r="84" fill="#FFF6DE" opacity=".55" />
        {arrows.map((event, index) => {
          const from = event.actor ? positions.get(event.actor) : undefined;
          const to = event.target ? positions.get(event.target) : undefined;
          if (!to) return null;
          const start = event.type === "death" || !from ? { x: cx, y: cy } : from;
          const dx = to.x - start.x;
          const dy = to.y - start.y;
          const length = Math.sqrt(dx * dx + dy * dy) || 1;
          const shorten = 54;
          const x1 = start.x + (dx / length) * 42;
          const y1 = start.y + (dy / length) * 42;
          const x2 = to.x - (dx / length) * shorten;
          const y2 = to.y - (dy / length) * shorten;
          const color = actionColor[event.type];
          const dash = event.type === "vote" ? "" : event.type === "protect" ? "8 6" : event.type === "check" ? "6 6" : "10 5";
          const selected = selectedAction === event.id;
          return (
            <g key={event.id} onClick={() => onSelectAction(event.id)} className="cursor-pointer">
              <line
                x1={x1}
                y1={y1}
                x2={x2}
                y2={y2}
                stroke={color}
                strokeWidth={selected ? 5 : 3.5}
                strokeDasharray={dash}
                markerEnd={`url(#arrow-${event.type})`}
                opacity={selected ? 1 : 0.78}
              />
              <circle cx={(x1 + x2) / 2} cy={(y1 + y2) / 2} r="16" fill="#fff" stroke={color} strokeWidth="2" />
              <text x={(x1 + x2) / 2} y={(y1 + y2) / 2 + 5} textAnchor="middle" fontSize="15" fill={color} fontWeight="900">
                {index + 1}
              </text>
            </g>
          );
        })}
        <foreignObject x={cx - 72} y={cy - 78} width="144" height="156">
          <div className="flex h-full w-full flex-col items-center justify-center rounded-[28px] border border-dashed border-blue-200 bg-white/90 p-3 text-sm font-black text-slate-600">
            <LegendDot color={actionColor.vote} label="投票" icon="→" />
            <LegendDot color={actionColor.protect} label="保护" icon="✓" />
            <LegendDot color={actionColor.check} label="查验" icon="◉" />
            <LegendDot color={actionColor.death} label="出局" icon="×" />
          </div>
        </foreignObject>
      </svg>

      {players.map((player) => {
        const pos = positions.get(player.id)!;
        const involved = events.some((event) => event.actor === player.id || event.target === player.id);
        const selected = selectedPlayer === player.id || involved && selectedAction && events.find((event) => event.id === selectedAction && (event.actor === player.id || event.target === player.id));
        return (
          <button
            key={player.id}
            type="button"
            onClick={() => onSelectPlayer(player.id)}
            className="absolute -translate-x-1/2 -translate-y-1/2 text-center"
            style={{ left: pos.x, top: pos.y }}
          >
            <div className={["rounded-full bg-white p-1 shadow-card transition", selected ? "ring-4 ring-blue-300" : "ring-1 ring-blue-100"].join(" ")}>
              <ChibiAvatar index={player.avatar} size={76} active={Boolean(selected)} muted={!player.alive} />
            </div>
            <div className="mt-1 rounded-full border border-blue-100 bg-white px-3 py-1 text-sm font-black text-ink shadow-sm">{player.name}</div>
            <div className="absolute -left-1 top-2 flex h-6 w-6 items-center justify-center rounded-full bg-blue-500 text-xs font-black text-white">{player.seat}</div>
          </button>
        );
      })}
    </div>
  );
}

function LegendDot({ color, label, icon }: { color: string; label: string; icon: string }) {
  return (
    <div className="flex w-24 items-center gap-2 py-1" style={{ color }}>
      <span className="text-xl leading-none">{icon}</span>
      <span>{label}</span>
    </div>
  );
}

export function ActionBadge({ type }: { type: ActionType }) {
  return (
    <span className="rounded-full px-4 py-1 text-sm font-black text-white" style={{ backgroundColor: actionColor[type] }}>
      {actionLabel[type]}
    </span>
  );
}
