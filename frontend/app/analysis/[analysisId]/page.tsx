"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

import { AgentProgress } from "@/components/AgentProgress";
import { getAnalysisStatus } from "@/lib/api";
import type { AnalysisStatus } from "@/lib/types";

export default function AnalysisProgressPage() {
  const params = useParams<{ analysisId: string }>();
  const analysisId = params.analysisId;
  const [status, setStatus] = useState<AnalysisStatus | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    async function poll() {
      try {
        const data = await getAnalysisStatus(analysisId);
        if (!active) return;
        setStatus(data);
        if (data.status === "completed" || data.status === "failed") {
          return;
        }
      } catch {
        if (active) setError("Unable to fetch analysis status.");
      }
    }

    poll();
    const interval = setInterval(poll, 2500);
    return () => {
      active = false;
      clearInterval(interval);
    };
  }, [analysisId]);

  if (error) {
    return <p className="text-red-400">{error}</p>;
  }

  if (!status) {
    return <p className="text-slate-400">Loading analysis status...</p>;
  }

  return (
    <div className="space-y-6">
      <AgentProgress
        steps={status.steps}
        progress={status.progress}
        currentStep={status.current_step}
        warnings={status.warnings}
        errorMessage={status.error_message}
      />
      {status.status === "completed" && (
        <Link href={`/report/${analysisId}`} className="btn-primary inline-flex">
          View Report
        </Link>
      )}
    </div>
  );
}
