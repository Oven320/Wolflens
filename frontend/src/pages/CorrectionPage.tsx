import { useMemo, useState } from "react";
import type { ActionType, GameEvent, Player } from "../types";
import { ActionBadge, RelationRing } from "../components/RelationRing";
import { WolfMascot } from "../components/WolfMascot";

interface CorrectionPageProps {
  players: Player[];
  events: GameEvent[];
  onBack: () => void;
  onConfirm: () => void;
}

export function CorrectionPage({ players, events, onBack, onConfirm }: CorrectionPageProps) {
  const [selectedPlayer, setSelectedPlayer] = useState(players[1]?.id ?? "P1");
  const [selectedAction, setSelectedAction] = useState(events[0]?.id ?? "");
  const [visibleTypes, setVisibleTypes] = useState<Record<ActionType, boolean>>({
    vote: true,
    protect: true,
    check: true,
    death: true
  });

  const selectedEvent = useMemo(() => events.find((event) => event.id === selectedAction) ?? events[0], [events, selectedAction]);
  const playerEvents = events.filter((event) => event.actor === selectedPlayer || event.target === selectedPlayer);
  const player = players.find((item) => item.id === selectedPlayer);

  return (
    <div className="grid grid-cols-[270px_1fr_330px] gap-6">
      <aside className="rounded-[2rem] border border-blue-100 bg-white/90 p-6 shadow-soft">
        <div className="mb-6 text-3xl font-black text-blue-600">记录信息</div>
        <InfoRow label="文件" value="day2_night.log" />
        <InfoRow label="阶段" value="第 2 夜" />
        <InfoRow label="状态" value="解析正常" green />
        <InfoRow label="玩家数" value={`${players.length}`} />
        <InfoRow label="当前板子" value="狼人杀" />
        <div className="mt-12 flex justify-center">
          <WolfMascot className="h-40 w-40" />
        </div>
      </aside>

      <main className="min-w-0">
        <RelationRing
          players={players}
          events={events}
          selectedPlayer={selectedPlayer}
          selectedAction={selectedAction}
          visibleTypes={visibleTypes}
          onSelectPlayer={setSelectedPlayer}
          onSelectAction={setSelectedAction}
        />

        <div className="mt-2 flex flex-wrap justify-center gap-3">
          {players.map((item) => (
            <button
              key={item.id}
              onClick={() => setSelectedPlayer(item.id)}
              className={[
                "rounded-full border px-5 py-2 text-base font-black shadow-sm transition",
                selectedPlayer === item.id ? "border-blue-400 bg-blue-500 text-white" : "border-blue-100 bg-white text-slate-500"
              ].join(" ")}
            >
              {item.name}
            </button>
          ))}
        </div>

        <div className="mt-8 flex justify-center gap-10">
          <button onClick={onConfirm} className="min-w-80 rounded-full bg-gradient-to-r from-emerald-400 to-green-500 px-8 py-5 text-2xl font-black text-white shadow-soft">
            ✅ 看起来没问题
            <div className="text-base font-bold opacity-90">确认流程</div>
          </button>
          <button onClick={onBack} className="min-w-80 rounded-full bg-gradient-to-r from-blue-500 to-blue-400 px-8 py-5 text-2xl font-black text-white shadow-soft">
            ✎ 编辑流程
            <div className="text-base font-bold opacity-90">调整并修正</div>
          </button>
        </div>
      </main>

      <aside className="space-y-5">
        <section className="rounded-[2rem] border border-blue-100 bg-white/90 p-6 shadow-soft">
          <div className="mb-4 text-2xl font-black text-violet-600">当前动作</div>
          <div className="rounded-3xl border border-violet-100 bg-lilac p-5">
            <div className="mb-4 flex items-center justify-between">
              <div className="text-2xl font-black text-ink">
                {selectedEvent.actor ?? "系统"} <span className="text-violet-400">→</span> {selectedEvent.target ?? "?"}
              </div>
              <ActionBadge type={selectedEvent.type} />
            </div>
            <div className="text-base font-bold leading-7 text-slate-600">{selectedEvent.content}</div>
          </div>
        </section>

        <section className="rounded-[2rem] border border-blue-100 bg-white/90 p-6 shadow-card">
          <div className="mb-4 text-2xl font-black text-blue-600">快速修正</div>
          <div className="grid grid-cols-4 gap-3">
            {["新增", "删除", "重连", "清空"].map((label) => (
              <button key={label} className="rounded-2xl border border-blue-100 bg-blue-50 px-2 py-4 text-base font-black text-blue-600">
                {label}
              </button>
            ))}
          </div>
        </section>

        <section className="rounded-[2rem] border border-blue-100 bg-white/90 p-6 shadow-card">
          <div className="mb-4 text-2xl font-black text-blue-600">显示</div>
          <div className="space-y-4">
            {(Object.keys(visibleTypes) as ActionType[]).map((type) => (
              <label key={type} className="flex items-center justify-between text-lg font-black text-ink">
                <span>{typeLabel[type]}</span>
                <input
                  type="checkbox"
                  checked={visibleTypes[type]}
                  onChange={(event) => setVisibleTypes({ ...visibleTypes, [type]: event.target.checked })}
                  className="h-6 w-6 accent-blue-500"
                />
              </label>
            ))}
          </div>
        </section>

        <section className="rounded-[2rem] border border-blue-100 bg-white/90 p-6 shadow-card">
          <div className="mb-3 text-xl font-black text-ink">{player?.name ?? selectedPlayer} 相关事件</div>
          <div className="space-y-3">
            {(playerEvents.length ? playerEvents : events.slice(0, 2)).map((event) => (
              <button
                key={event.id}
                onClick={() => setSelectedAction(event.id)}
                className="w-full rounded-2xl border border-blue-100 bg-blue-50/70 p-3 text-left text-sm font-bold text-slate-600"
              >
                <span className="font-black text-ink">{event.label}</span>
                <br />
                {event.phase}
              </button>
            ))}
          </div>
        </section>
      </aside>
    </div>
  );
}

function InfoRow({ label, value, green = false }: { label: string; value: string; green?: boolean }) {
  return (
    <div className="mb-4 flex items-center justify-between rounded-3xl border border-blue-50 bg-blue-50/70 px-4 py-4">
      <span className="text-base font-black text-slate-500">{label}</span>
      <span className={["text-lg font-black", green ? "text-emerald-500" : "text-ink"].join(" ")}>{value}</span>
    </div>
  );
}

const typeLabel: Record<ActionType, string> = {
  vote: "投票",
  protect: "保护",
  check: "查验",
  death: "出局"
};
