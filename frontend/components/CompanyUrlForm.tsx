"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

import { startAnalysis } from "@/lib/api";
import type { ResearchDepth, ResearchPurpose } from "@/lib/types";

export function CompanyUrlForm() {
  const router = useRouter();
  const [companyUrl, setCompanyUrl] = useState("");
  const [purpose, setPurpose] = useState<ResearchPurpose>("Sales Intelligence");
  const [depth, setDepth] = useState<ResearchDepth>("Quick Scan");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const result = await startAnalysis({ company_url: companyUrl, purpose, depth });
      router.push(`/analysis/${result.analysis_id}`);
    } catch (err) {
      setError("Failed to start analysis. Check the URL and ensure the backend is running.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="card space-y-4">
      <div>
        <label className="mb-2 block text-sm text-slate-300">Company URL</label>
        <input
          className="input"
          placeholder="https://company.com"
          value={companyUrl}
          onChange={(e) => setCompanyUrl(e.target.value)}
          required
        />
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        <div>
          <label className="mb-2 block text-sm text-slate-300">Research Purpose</label>
          <select
            className="input"
            value={purpose}
            onChange={(e) => setPurpose(e.target.value as ResearchPurpose)}
          >
            <option>Sales Intelligence</option>
            <option>Investment Research</option>
            <option>Vendor Risk</option>
            <option>Market Research</option>
          </select>
        </div>
        <div>
          <label className="mb-2 block text-sm text-slate-300">Research Depth</label>
          <select
            className="input"
            value={depth}
            onChange={(e) => setDepth(e.target.value as ResearchDepth)}
          >
            <option>Quick Scan</option>
            <option>Deep Research</option>
          </select>
        </div>
      </div>
      {error && <p className="text-sm text-red-400">{error}</p>}
      <button type="submit" className="btn-primary w-full md:w-auto" disabled={loading}>
        {loading ? "Starting..." : "Start Analysis"}
      </button>
    </form>
  );
}
