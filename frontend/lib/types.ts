export type ResearchPurpose =
  | "Sales Intelligence"
  | "Investment Research"
  | "Vendor Risk"
  | "Market Research";

export type ResearchDepth = "Quick Scan" | "Deep Research";

export type StepStatus = "pending" | "running" | "completed" | "failed";

export interface WorkflowStep {
  name: string;
  status: StepStatus;
}

export interface AnalysisStatus {
  analysis_id: string;
  status: "pending" | "started" | "running" | "completed" | "failed";
  current_step: string;
  progress: number;
  steps: WorkflowStep[];
  warnings: string[];
  error_message?: string | null;
}

export interface ReportPayload {
  analysis_id: string;
  company_name?: string | null;
  report: Record<string, unknown>;
}

export interface ChatResponse {
  answer: string;
  sources: string[];
}
