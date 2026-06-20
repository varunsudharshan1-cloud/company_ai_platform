"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

import { ReportTabs } from "@/components/ReportTabs";
import { getReport } from "@/lib/api";
import type { ReportPayload } from "@/lib/types";

export default function ReportPage() {
  const params = useParams<{ analysisId: string }>();
  const analysisId = params.analysisId;
  const [report, setReport] = useState<ReportPayload | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const data = await getReport(analysisId);
        setReport(data);
      } catch {
        setError("Report not ready yet or analysis failed.");
      }
    }
    load();
  }, [analysisId]);

  if (error) {
    return <p className="text-red-400">{error}</p>;
  }

  if (!report) {
    return <p className="text-slate-400">Loading report...</p>;
  }

  return (
    <ReportTabs
      analysisId={analysisId}
      companyName={report.company_name}
      report={report.report}
    />
  );
}
