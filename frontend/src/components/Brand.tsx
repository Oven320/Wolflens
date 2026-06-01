import { WolfMascot } from "./WolfMascot";

export function Brand() {
  return (
    <div className="flex items-center gap-3">
      <div className="flex h-16 w-16 items-center justify-center rounded-3xl bg-white shadow-card">
        <WolfMascot className="h-14 w-14" />
      </div>
      <div>
        <div className="text-4xl font-black tracking-tight text-ink">WolfLens</div>
        <div className="mt-1 text-sm font-semibold text-slate-500">狼人杀复盘与下一步策略辅助工具</div>
      </div>
    </div>
  );
}
