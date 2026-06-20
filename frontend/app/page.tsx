import Link from "next/link";
import { ArrowRight, BrainCircuit, ShieldCheck, Sparkles } from "lucide-react";

export default function HomePage() {
  return (
    <div className="space-y-12">
      <section className="card overflow-hidden bg-gradient-to-br from-slate-900 via-slate-900 to-indigo-950">
        <div className="grid gap-8 md:grid-cols-[1.2fr_0.8fr] md:items-center">
          <div className="space-y-5">
            <p className="text-sm font-medium uppercase tracking-[0.2em] text-indigo-300">
              AI-powered due diligence
            </p>
            <h1 className="text-4xl font-bold tracking-tight text-white md:text-5xl">
              Company Intelligence Agent
            </h1>
            <p className="max-w-2xl text-lg text-slate-300">
              Enter any company URL and get AI-powered intelligence on financials, stakeholders,
              clients, competitors, news, and risk signals.
            </p>
            <Link href="/analyze" className="btn-primary inline-flex gap-2">
              Analyze Company
              <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
          <div className="grid gap-4">
            <Feature icon={<Sparkles />} title="Agentic research workflow" />
            <Feature icon={<ShieldCheck />} title="Source-backed confidence scoring" />
            <Feature icon={<BrainCircuit />} title="Follow-up intelligence chat" />
          </div>
        </div>
      </section>
    </div>
  );
}

function Feature({ icon, title }: { icon: React.ReactNode; title: string }) {
  return (
    <div className="flex items-center gap-3 rounded-xl border border-slate-800 bg-slate-950/40 p-4">
      <div className="text-indigo-300">{icon}</div>
      <p className="text-sm text-slate-200">{title}</p>
    </div>
  );
}
