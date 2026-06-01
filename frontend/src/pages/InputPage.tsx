import { useRef, useState } from "react";
import type { BoardConfig } from "../types";
import { previewLines } from "../mockData";
import { WolfMascot } from "../components/WolfMascot";

interface InputPageProps {
  board: BoardConfig;
  onBoardChange: (board: BoardConfig) => void;
  onStart: () => void;
}

export function InputPage({ board, onBoardChange, onStart }: InputPageProps) {
  const [text, setText] = useState("");
  const fileRef = useRef<HTMLInputElement | null>(null);
  const hasText = text.trim().length > 0;
  const ready = hasText || true;

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-[1fr_320px] gap-7">
        <section className="rounded-[2.25rem] border-2 border-dashed border-blue-200 bg-white/85 p-7 shadow-soft">
          <div className="grid grid-cols-[220px_1fr] items-center gap-8">
            <div className="flex justify-center">
              <WolfMascot className="h-48 w-48" />
            </div>
            <div>
              <div className="mb-3 text-4xl font-black text-ink">拖拽聊天记录到这里</div>
              <div className="mb-7 text-xl font-bold text-slate-500">也可直接粘贴文本开始</div>
              <div className="mb-6 flex flex-wrap gap-4">
                <button className="rounded-full bg-lilac px-6 py-3 text-lg font-black text-violet-600 shadow-sm">📋 粘贴文本</button>
                <button onClick={() => fileRef.current?.click()} className="rounded-full bg-skysoft px-6 py-3 text-lg font-black text-blue-600 shadow-sm">
                  ☁ 上传文件
                </button>
                <button onClick={() => setText(exampleText)} className="rounded-full bg-[#fff0fb] px-6 py-3 text-lg font-black text-fuchsia-600 shadow-sm">
                  ✦ 示例数据
                </button>
                <input ref={fileRef} type="file" accept=".txt,.csv,.json,.yaml,.yml" className="hidden" />
              </div>
              <textarea
                value={text}
                onChange={(event) => setText(event.target.value)}
                className="h-36 w-full resize-none rounded-3xl border border-blue-100 bg-blue-50/50 p-5 text-base font-semibold leading-7 text-ink outline-none transition placeholder:text-slate-400 focus:border-blue-300 focus:bg-white"
                placeholder="把狼人杀聊天记录粘贴到这里，例如：P1 跳预言家查杀 P4，P4 反跳说 P1 是狼..."
              />
            </div>
          </div>
        </section>

        <aside className="relative rounded-[2rem] border border-blue-100 bg-white/90 p-6 shadow-soft">
          <div className="absolute -top-12 left-1/2 -translate-x-1/2">
            <WolfMascot className="h-24 w-24" />
          </div>
          <div className="mt-10 text-3xl font-black text-ink">就绪检查</div>
          <ReadyRow ok={hasText} label="记录已加载" />
          <ReadyRow ok={board.playerCount >= 6} label="玩家已识别" />
          <ReadyRow ok={ready} label="准备解析" />
        </aside>
      </div>

      <div className="grid grid-cols-3 gap-5">
        <ConfigCard icon="🎮" label="当前游戏" value="狼人杀" />
        <ConfigCard icon="👥" label="玩家数" value={`${board.playerCount}`} />
        <ConfigCard icon="🌙" label="昼夜识别" value="自动" />
      </div>

      <section className="grid grid-cols-[360px_1fr] gap-5 rounded-[2rem] border border-blue-100 bg-white/85 p-5 shadow-card">
        <div>
          <div className="mb-3 text-xl font-black text-ink">板子设置</div>
          <div className="flex flex-col gap-3">
            {[
              ["标准版-6人局", 6],
              ["标准版-9人局", 9],
              ["标准版-12人局", 12]
            ].map(([label, count]) => (
              <button
                key={label}
                onClick={() => onBoardChange({ ...board, preset: String(label), playerCount: Number(count) })}
                className={[
                  "rounded-2xl border px-4 py-3 text-left text-base font-black transition",
                  board.playerCount === count ? "border-blue-400 bg-blue-50 text-blue-600" : "border-blue-100 bg-white text-slate-500"
                ].join(" ")}
              >
                {label}
              </button>
            ))}
          </div>
        </div>
        <div>
          <div className="mb-3 text-xl font-black text-ink">自定义板子</div>
          <textarea
            value={board.customText}
            onChange={(event) => onBoardChange({ ...board, customText: event.target.value })}
            className="h-40 w-full resize-none rounded-3xl border border-blue-100 bg-blue-50/50 p-5 text-base font-semibold leading-7 text-ink outline-none focus:border-blue-300 focus:bg-white"
            placeholder="支持 YAML 或自然语言：3狼 1预言家 1女巫 1猎人 4村民"
          />
        </div>
      </section>

      <section className="rounded-[2rem] border border-blue-100 bg-white/90 p-5 shadow-card">
        <div className="mb-3 text-lg font-black text-blue-600">解析预览</div>
        <div className="flex flex-wrap gap-3">
          {previewLines.map((line) => (
            <span key={line} className="rounded-full border border-blue-100 bg-blue-50 px-5 py-3 text-base font-black text-ink">
              {line}
            </span>
          ))}
          <span className="rounded-full bg-slate-100 px-5 py-3 text-base font-black text-slate-400">+6</span>
        </div>
      </section>

      <div className="flex justify-center gap-10 pt-2">
        <button onClick={onStart} className="min-w-80 rounded-full bg-gradient-to-r from-emerald-400 to-green-500 px-10 py-5 text-3xl font-black text-white shadow-soft">
          ✨ 开始解析
          <div className="text-base font-bold opacity-90">分析并提取</div>
        </button>
        <button onClick={() => setText(exampleText)} className="min-w-80 rounded-full bg-gradient-to-r from-blue-500 to-blue-400 px-10 py-5 text-3xl font-black text-white shadow-soft">
          ▶ 使用示例
          <div className="text-base font-bold opacity-90">载入示例记录</div>
        </button>
      </div>
    </div>
  );
}

function ReadyRow({ ok, label }: { ok: boolean; label: string }) {
  return (
    <div className="mt-5 flex items-center gap-4 rounded-3xl border border-blue-50 bg-white p-4 shadow-sm">
      <span className={["flex h-10 w-10 items-center justify-center rounded-full text-xl font-black text-white", ok ? "bg-emerald-400" : "bg-slate-300"].join(" ")}>
        ✓
      </span>
      <span className="text-lg font-black text-ink">{label}</span>
    </div>
  );
}

function ConfigCard({ icon, label, value }: { icon: string; label: string; value: string }) {
  return (
    <div className="rounded-[1.75rem] border border-blue-100 bg-white/90 p-5 shadow-card">
      <div className="flex items-center gap-4">
        <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-blue-50 text-3xl">{icon}</div>
        <div>
          <div className="text-sm font-bold text-slate-400">{label}</div>
          <div className="text-2xl font-black text-ink">{value}</div>
        </div>
      </div>
    </div>
  );
}

const exampleText = "6人局，2狼1预言家1女巫2村民。P1跳预言家说查杀P4，P4反跳说P1是狼。P2强推P1，P5觉得两个预言家都要听。第一轮P4出局，第二晚P1死亡。";
