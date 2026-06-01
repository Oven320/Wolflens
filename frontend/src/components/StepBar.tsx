import type { Step } from "../types";

const steps: Array<{ key: Step; label: string; num: number }> = [
  { key: "input", label: "输入", num: 1 },
  { key: "correct", label: "可视化修正", num: 2 },
  { key: "output", label: "输出", num: 3 }
];

interface StepBarProps {
  step: Step;
  onStep: (step: Step) => void;
}

export function StepBar({ step, onStep }: StepBarProps) {
  const current = steps.findIndex((item) => item.key === step);
  return (
    <div className="flex items-center justify-center gap-3">
      {steps.map((item, index) => {
        const active = item.key === step;
        const done = index < current;
        return (
          <div className="flex items-center gap-3" key={item.key}>
            <button
              type="button"
              onClick={() => onStep(item.key)}
              className={[
                "flex min-w-44 items-center justify-center gap-3 rounded-full border px-8 py-4 text-lg font-black transition",
                active
                  ? "border-blue-400 bg-gradient-to-r from-blue-500 to-blue-400 text-white shadow-soft"
                  : done
                    ? "border-emerald-100 bg-white text-emerald-500 shadow-card"
                    : "border-slate-200 bg-white/80 text-slate-400 shadow-card"
              ].join(" ")}
            >
              <span
                className={[
                  "flex h-9 w-9 items-center justify-center rounded-full text-base",
                  active ? "bg-white/25 text-white" : done ? "bg-emerald-400 text-white" : "bg-slate-100 text-slate-400"
                ].join(" ")}
              >
                {done ? "✓" : item.num}
              </span>
              {item.label}
            </button>
            {index < steps.length - 1 && <div className="h-1 w-16 rounded-full bg-blue-100" />}
          </div>
        );
      })}
    </div>
  );
}
