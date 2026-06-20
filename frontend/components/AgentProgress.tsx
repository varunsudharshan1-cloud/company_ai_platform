import clsx from "clsx";
import { CheckCircle2, Circle, Loader2, XCircle } from "lucide-react";

import type { WorkflowStep } from "@/lib/types";

interface AgentProgressProps {
  steps: WorkflowStep[];
  progress: number;
  currentStep: string;
  warnings?: string[];
  errorMessage?: string | null;
}

function StepIcon({ status }: { status: WorkflowStep["status"] }) {
  if (status === "completed") return <CheckCircle2 className="h-5 w-5 text-emerald-400" />;
  if (status === "running") return <Loader2 className="h-5 w-5 animate-spin text-indigo-400" />;
  if (status === "failed") return <XCircle className="h-5 w-5 text-red-400" />;
  return <Circle className="h-5 w-5 text-slate-600" />;
}

export function AgentProgress({
  steps,
  progress,
  currentStep,
  warnings = [],
  errorMessage,
}: AgentProgressProps) {
  return (
    <div className="space-y-6">
      <div className="card">
        <div className="mb-4 flex items-center justify-between">
          <div>
            <h2 className="text-xl font-semibold">Analyzing company...</h2>
            <p className="text-sm text-slate-400">{currentStep}</p>
          </div>
          <span className="text-sm font-medium text-indigo-300">{progress}%</span>
        </div>
        <div className="h-2 overflow-hidden rounded-full bg-slate-800">
          <div
            className="h-full rounded-full bg-gradient-to-r from-indigo-500 to-violet-500 transition-all"
            style={{ width: `${progress}%` }}
          />
        </div>
      </div>

      <div className="card space-y-3">
        {steps.map((step) => (
          <div
            key={step.name}
            className={clsx(
              "flex items-start gap-3 rounded-lg border px-3 py-2",
              step.status === "running" && "border-indigo-500/40 bg-indigo-500/5",
              step.status === "completed" && "border-emerald-500/20",
              step.status === "failed" && "border-red-500/30 bg-red-500/5",
              step.status === "pending" && "border-slate-800",
            )}
          >
            <StepIcon status={step.status} />
            <div>
              <p className="font-medium">{step.name}</p>
              <p className="text-xs capitalize text-slate-400">{step.status}</p>
            </div>
          </div>
        ))}
      </div>

      {warnings.length > 0 && (
        <div className="card border-amber-500/30 bg-amber-500/5">
          <h3 className="mb-2 font-medium text-amber-300">Warnings</h3>
          <ul className="list-disc space-y-1 pl-5 text-sm text-amber-100/90">
            {warnings.map((warning) => (
              <li key={warning}>{warning}</li>
            ))}
          </ul>
        </div>
      )}

      {errorMessage && (
        <div className="card border-red-500/30 bg-red-500/5 text-red-300">{errorMessage}</div>
      )}
    </div>
  );
}
