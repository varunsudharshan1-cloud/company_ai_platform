"use client";

import { useMemo, useState, type ReactNode } from "react";

import { ChatPanel } from "@/components/ChatPanel";
import { ConfidenceBadge } from "@/components/ConfidenceBadge";
import { SourceList } from "@/components/SourceList";

const TABS = [
  "Executive Summary",
  "Overview",
  "Products & Services",
  "Financials",
  "Stakeholders",
  "Clients & Partners",
  "Competitors",
  "News",
  "Risks",
  "Sources",
  "AI Chat",
] as const;

type TabName = (typeof TABS)[number];

interface ReportTabsProps {
  analysisId: string;
  companyName?: string | null;
  report: Record<string, unknown>;
}

export function ReportTabs({ analysisId, companyName, report }: ReportTabsProps) {
  const [activeTab, setActiveTab] = useState<TabName>("Executive Summary");

  const content = useMemo(() => renderTab(activeTab, report), [activeTab, report]);

  return (
    <div className="grid gap-6 lg:grid-cols-[240px_1fr]">
      <aside className="card h-fit space-y-2 p-3">
        {TABS.map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`w-full rounded-lg px-3 py-2 text-left text-sm transition ${
              activeTab === tab
                ? "bg-indigo-500/20 text-indigo-200"
                : "text-slate-300 hover:bg-slate-800"
            }`}
          >
            {tab}
          </button>
        ))}
      </aside>
      <section className="card min-h-[480px]">
        <div className="mb-4 border-b border-slate-800 pb-4">
          <h1 className="text-2xl font-semibold">{companyName || "Company Report"}</h1>
          <p className="text-sm text-slate-400">Structured intelligence report</p>
        </div>
        {content}
        {activeTab === "AI Chat" && <ChatPanel analysisId={analysisId} />}
      </section>
    </div>
  );
}

function renderTab(tab: TabName, report: Record<string, unknown>) {
  switch (tab) {
    case "Executive Summary":
      return (
        <div className="space-y-4">
          <p className="text-slate-200">{String(report.executive_summary || "No summary available.")}</p>
          <div>
            <h3 className="mb-2 font-medium">Key Highlights</h3>
            <ul className="list-disc space-y-1 pl-5 text-sm text-slate-300">
              {asArray(report.key_highlights).map((item) => (
                <li key={String(item)}>{String(item)}</li>
              ))}
            </ul>
          </div>
          <div>
            <h3 className="mb-2 font-medium">Key Risks</h3>
            <ul className="list-disc space-y-1 pl-5 text-sm text-slate-300">
              {asArray(report.key_risks).map((item) => (
                <li key={String(item)}>{String(item)}</li>
              ))}
            </ul>
          </div>
        </div>
      );
    case "Overview": {
      const overview = asRecord(report.company_overview);
      const overviewFields: [string, unknown][] = [
        ["Industry", overview.industry],
        ["Business Model", overview.business_model],
        ["Headquarters", overview.headquarters],
        ["Founded", overview.founded_year],
        ["Employees", overview.employee_count],
        ["Description", overview.description],
      ];
      return (
        <div className="grid gap-4 md:grid-cols-2">
          {overviewFields.map(([label, value]) => (
            <div key={label} className="rounded-lg border border-slate-800 p-4">
              <p className="text-xs uppercase tracking-wide text-slate-500">{label}</p>
              <p className="mt-1 text-sm text-slate-200">{String(value || "Not found")}</p>
            </div>
          ))}
        </div>
      );
    }
    case "Products & Services":
      return renderProductsServices(asArray(report.products_services));
    case "Financials": {
      const financials = asRecord(report.financials);
      const financialFields: [string, unknown][] = [
        ["Public Company", financials.is_public_company],
        ["Revenue", financials.revenue],
        ["Funding", financials.funding],
        ["Valuation", financials.valuation],
        ["Stock Ticker", financials.stock_ticker],
        ["Notes", financials.notes],
      ];
      return (
        <div className="space-y-4">
          {financialFields.map(([label, value]) => (
            <div key={label} className="flex justify-between border-b border-slate-800 py-2 text-sm">
              <span className="text-slate-400">{label}</span>
              <span>{String(value ?? "Not found in collected public sources.")}</span>
            </div>
          ))}
        </div>
      );
    }
    case "Stakeholders":
      return renderTable(
        ["Name", "Role", "Organization", "Source", "Confidence"],
        asArray(report.stakeholders).map((item) => {
          const row = asRecord(item);
          return [
            String(row.name ?? "-"),
            String(row.role || row.type || "-"),
            String(row.organization ?? "-"),
            String(row.source ?? "-"),
            <ConfidenceBadge key={String(row.name)} confidence={Number(row.confidence)} />,
          ] satisfies ReactNode[];
        }),
      );
    case "Clients & Partners":
      return renderTable(
        ["Name", "Relationship", "Evidence", "Source", "Confidence"],
        asArray(report.clients_partners).map((item) => {
          const row = asRecord(item);
          return [
            String(row.name ?? "-"),
            String(row.relationship_type ?? "-"),
            String(row.evidence ?? "-"),
            String(row.source ?? "-"),
            <ConfidenceBadge key={String(row.name)} confidence={Number(row.confidence)} />,
          ] satisfies ReactNode[];
        }),
      );
    case "Competitors":
      return (
        <div className="space-y-3">
          {asArray(report.competitors).map((item) => {
            const row = asRecord(item);
            return (
              <div key={String(row.name)} className="rounded-lg border border-slate-800 p-4">
                <div className="flex items-center justify-between gap-3">
                  <h3 className="font-medium">{String(row.name)}</h3>
                  <ConfidenceBadge confidence={Number(row.confidence)} />
                </div>
                <p className="mt-2 text-sm text-slate-300">{String(row.reason || "")}</p>
                <p className="mt-2 text-xs text-slate-500">{String(row.source || row.source_type || "")}</p>
              </div>
            );
          })}
        </div>
      );
    case "News":
      return (
        <div className="space-y-3">
          {asArray(report.recent_news).map((item) => {
            const row = asRecord(item);
            return (
              <div key={String(row.title)} className="rounded-lg border border-slate-800 p-4">
                <h3 className="font-medium">{String(row.title)}</h3>
                <p className="mt-2 text-sm text-slate-300">{String(row.summary || "")}</p>
                <div className="mt-2 flex gap-3 text-xs text-slate-500">
                  <span>{String(row.published_date || "Unknown date")}</span>
                  <span className="capitalize">{String(row.sentiment || "neutral")}</span>
                </div>
                {typeof row.source === "string" && row.source && (
                  <a href={String(row.source)} className="mt-2 inline-block text-sm text-indigo-300">
                    View source
                  </a>
                )}
              </div>
            );
          })}
        </div>
      );
    case "Risks":
      return (
        <div className="space-y-3">
          {asArray(report.risks).map((item) => {
            const row = asRecord(item);
            return (
              <div key={String(row.risk_type)} className="rounded-lg border border-slate-800 p-4">
                <div className="flex items-center justify-between">
                  <h3 className="font-medium">{String(row.risk_type)}</h3>
                  <ConfidenceBadge confidence={Number(row.confidence)} />
                </div>
                <p className="mt-2 text-sm text-slate-300">{String(row.description || "")}</p>
                <p className="mt-2 text-xs uppercase text-slate-500">{String(row.severity || "low")}</p>
              </div>
            );
          })}
        </div>
      );
    case "Sources":
      return <SourceList sources={asArray(report.sources).map((s) => String(asRecord(s).url || "")).filter(Boolean)} />;
    case "AI Chat":
      return null;
    default:
      return null;
  }
}

function renderProductsServices(items: unknown[]) {
  if (!items.length) {
    return <p className="text-sm text-slate-400">No products or services found in collected sources.</p>;
  }

  return (
    <div className="space-y-3">
      {items.map((item, index) => {
        if (typeof item === "string") {
          return (
            <div key={index} className="rounded-lg border border-slate-800 p-4">
              <h3 className="font-medium text-slate-100">{item}</h3>
            </div>
          );
        }

        const row = asRecord(item);
        const name = String(row.name || row.product || row.service || "Unnamed offering");
        const description = row.description ? String(row.description) : null;
        const source = typeof row.source === "string" ? row.source : null;

        return (
          <div key={index} className="rounded-lg border border-slate-800 p-4">
            <div className="flex items-start justify-between gap-3">
              <h3 className="font-medium text-slate-100">{name}</h3>
              {"confidence" in row && (
                <ConfidenceBadge confidence={Number(row.confidence)} />
              )}
            </div>
            {description && <p className="mt-2 text-sm text-slate-300">{description}</p>}
            {source && (
              <a
                href={source}
                target="_blank"
                rel="noreferrer"
                className="mt-3 inline-block text-sm text-indigo-300 hover:text-indigo-200"
              >
                View source
              </a>
            )}
          </div>
        );
      })}
    </div>
  );
}

function renderTable(headers: string[], rows: ReactNode[][]) {
  if (!rows.length) return <p className="text-sm text-slate-400">No data available.</p>;
  return (
    <div className="overflow-x-auto">
      <table className="min-w-full text-sm">
        <thead>
          <tr className="border-b border-slate-800 text-left text-slate-400">
            {headers.map((header) => (
              <th key={header} className="px-3 py-2 font-medium">
                {header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, index) => (
            <tr key={index} className="border-b border-slate-900">
              {row.map((cell, cellIndex) => (
                <td key={cellIndex} className="px-3 py-3 align-top text-slate-200">
                  {typeof cell === "string" || typeof cell === "number"
                    ? String(cell)
                    : (cell ?? "-")}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function asArray(value: unknown): unknown[] {
  return Array.isArray(value) ? value : [];
}

function asRecord(value: unknown): Record<string, unknown> {
  return value && typeof value === "object" ? (value as Record<string, unknown>) : {};
}
