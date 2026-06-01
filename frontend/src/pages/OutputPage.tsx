import { useState } from "react";
import type { AdviceChain } from "../types";
import { adviceChains } from "../mockData";
import { LogicCard } from "../components/LogicCard";
import { WolfMascot } from "../components/WolfMascot";

interface OutputPageProps {
  onBack: () => void;
}

export function OutputPage({ onBack }: OutputPageProps) {
  const [selected, setSelected] = useState<AdviceChain>(adviceChains[0]);
  const [reviewerView, setReviewerView] = useState(false);

  const chains = reviewerView
    ? adviceChains.map((chain) =>
        chain.id === "personal"
          ? {
              ...chain,
              title: "复盘者视角",
              nodes: [
                { label: "现在看到", text: "主线清楚", detail: "P1/P4 对跳、P4 出局、P1 夜死构成主要复盘链。" },
                { label: "核心问题", text: "票型理由不足", detail: "需要复查每个投票者为什么落票，而不是只复盘谁死了。" },
                { label: "复盘建议", text: "先拆证据链", detail: "把身份声明、投票推动、夜死收益分成三张表复盘。" }
              ]
            }
          : chain
      )
    : adviceChains;

  return (
    <div className="grid grid-cols-[1fr_360px] gap-7">
      <main className="space-y-5">
        <div className="flex items-center justify-between rounded-[2rem] border border-blue-100 bg-white/80 px-6 py-4 shadow-card">
          <div>
            <div className="text-2xl font-black text-ink">{reviewerView ? "给复盘者看的整体分析" : "给当前玩家的个人建议"}</div>
            <div className="mt-1 text-sm font-bold text-slate-400">三张逻辑链先抓重点，右侧再展开依据。</div>
          </div>
          <button onClick={() => setReviewerView(!reviewerView)} className="rounded-full bg-blue-500 px-6 py-3 text-base font-black text-white shadow-card">
            {reviewerView ? "切换为玩家视角" : "切换为复盘视角"}
          </button>
        </div>

        {chains.map((chain) => (
          <LogicCard key={chain.id} chain={chain} selected={selected.id === chain.id} onSelect={setSelected} />
        ))}

        <div className="flex justify-center gap-8 pt-5">
          <button onClick={onBack} className="min-w-60 rounded-full border border-blue-100 bg-white px-8 py-4 text-xl font-black text-blue-500 shadow-card">
            ← 返回修正
          </button>
          <button className="min-w-60 rounded-full bg-gradient-to-r from-emerald-400 to-green-500 px-8 py-4 text-xl font-black text-white shadow-soft">⬇ 导出</button>
          <button className="min-w-60 rounded-full bg-gradient-to-r from-blue-500 to-blue-400 px-8 py-4 text-xl font-black text-white shadow-soft">↗ 分享</button>
        </div>
      </main>

      <aside className="sticky top-6 h-fit rounded-[2rem] border border-violet-100 bg-white/90 p-6 shadow-soft">
        <div className="mb-5 flex items-center justify-between">
          <div className="text-3xl font-black text-violet-600">详细展开</div>
          <button className="flex h-11 w-11 items-center justify-center rounded-full bg-slate-100 text-2xl font-black text-slate-400">×</button>
        </div>
        <div className="space-y-5">
          {selected.nodes.map((node, index) => (
            <div key={node.label} className="grid grid-cols-[42px_1fr] gap-4">
              <div className="flex h-10 w-10 items-center justify-center rounded-full bg-violet-500 text-lg font-black text-white">{index + 1}</div>
              <div className="rounded-3xl border border-violet-100 bg-violet-50/70 p-4">
                <div className="mb-1 text-xl font-black text-ink">
                  {node.label}：{node.text}
                </div>
                <div className="text-base font-semibold leading-7 text-slate-600">{node.detail}</div>
              </div>
            </div>
          ))}
        </div>
        <div className="mt-10 rounded-3xl border border-amber-100 bg-peach p-5">
          <div className="flex items-center gap-4">
            <WolfMascot className="h-20 w-20" />
            <div>
              <div className="mb-1 text-xl font-black text-amber-700">小月提示</div>
              <div className="font-bold leading-7 text-amber-700">少一点噪音，判断会更稳。证据不够的地方先说“偏像”，别直接说死。</div>
            </div>
          </div>
        </div>
      </aside>
    </div>
  );
}
