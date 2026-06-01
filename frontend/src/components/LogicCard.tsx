import type { AdviceChain } from "../types";
import { ChibiAvatar } from "./ChibiAvatar";
import { WolfMascot } from "./WolfMascot";

const accentMap = {
  purple: {
    bg: "bg-lilac",
    text: "text-violet-600",
    border: "border-violet-200",
    chip: "bg-violet-100"
  },
  green: {
    bg: "bg-mint",
    text: "text-emerald-600",
    border: "border-emerald-200",
    chip: "bg-emerald-100"
  },
  blue: {
    bg: "bg-skysoft",
    text: "text-blue-600",
    border: "border-blue-200",
    chip: "bg-blue-100"
  }
};

interface LogicCardProps {
  chain: AdviceChain;
  selected: boolean;
  onSelect: (chain: AdviceChain) => void;
}

export function LogicCard({ chain, selected, onSelect }: LogicCardProps) {
  const accent = accentMap[chain.accent];
  return (
    <button
      type="button"
      onClick={() => onSelect(chain)}
      className={[
        "w-full rounded-[2rem] border p-6 text-left shadow-card transition hover:-translate-y-1 hover:shadow-soft",
        accent.bg,
        selected ? "border-blue-400 ring-4 ring-blue-100" : accent.border
      ].join(" ")}
    >
      <div className="grid grid-cols-[130px_1fr] gap-6">
        <div className="flex items-center justify-center">
          {chain.avatarKind === "wolf" ? <WolfMascot className="h-28 w-28" /> : <ChibiAvatar index={chain.avatarKind === "faction" ? 3 : 1} size={112} active={selected} />}
        </div>
        <div>
          <div className={`mb-5 text-3xl font-black ${accent.text}`}>{chain.title}</div>
          <div className="flex items-stretch gap-3">
            {chain.nodes.map((node, index) => (
              <div className="flex flex-1 items-stretch gap-3" key={node.label}>
                <div className="flex-1 rounded-3xl border border-white/80 bg-white/80 px-5 py-4 shadow-sm">
                  <div className={`mb-2 text-lg font-black ${accent.text}`}>{node.label}：</div>
                  <div className="text-lg font-black leading-snug text-ink">{node.text}</div>
                </div>
                {index < chain.nodes.length - 1 && <div className={`flex items-center text-4xl font-black ${accent.text}`}>→</div>}
              </div>
            ))}
          </div>
          <div className={`mt-4 inline-flex rounded-full px-4 py-2 text-sm font-black ${accent.chip} ${accent.text}`}>☝ {chain.hint}</div>
        </div>
      </div>
    </button>
  );
}
