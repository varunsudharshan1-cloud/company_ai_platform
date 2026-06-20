import { CompanyUrlForm } from "@/components/CompanyUrlForm";

export default function AnalyzePage() {
  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <h1 className="text-3xl font-semibold">Analyze a Company</h1>
        <p className="mt-2 text-slate-400">
          Provide a company website URL to start an agentic intelligence workflow.
        </p>
      </div>
      <CompanyUrlForm />
    </div>
  );
}
