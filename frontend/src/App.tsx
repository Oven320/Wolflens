import { useState } from "react";
import { Brand } from "./components/Brand";
import { StepBar } from "./components/StepBar";
import { InputPage } from "./pages/InputPage";
import { CorrectionPage } from "./pages/CorrectionPage";
import { OutputPage } from "./pages/OutputPage";
import { boardConfig, events, players } from "./mockData";
import type { BoardConfig, Step } from "./types";

export default function App() {
  const [step, setStep] = useState<Step>("input");
  const [board, setBoard] = useState<BoardConfig>(boardConfig);

  return (
    <div className="min-h-screen overflow-hidden bg-app px-10 py-7 text-ink">
      <div className="mx-auto max-w-[1560px]">
        <header className="mb-8 grid grid-cols-[340px_1fr_120px] items-center gap-4">
          <Brand />
          <StepBar step={step} onStep={setStep} />
          <button className="ml-auto flex h-16 w-16 items-center justify-center rounded-full bg-white text-3xl shadow-card">⚙</button>
        </header>

        {step === "input" && <InputPage board={board} onBoardChange={setBoard} onStart={() => setStep("correct")} />}
        {step === "correct" && <CorrectionPage players={players} events={events} onBack={() => setStep("input")} onConfirm={() => setStep("output")} />}
        {step === "output" && <OutputPage onBack={() => setStep("correct")} />}
      </div>
    </div>
  );
}
