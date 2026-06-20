import axios from "axios";

import type {
  AnalysisStatus,
  ChatResponse,
  ReportPayload,
  ResearchDepth,
  ResearchPurpose,
} from "./types";

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000",
  headers: { "Content-Type": "application/json" },
});

export async function startAnalysis(payload: {
  company_url: string;
  purpose: ResearchPurpose;
  depth: ResearchDepth;
}) {
  const { data } = await api.post<{ analysis_id: string; status: string }>(
    "/api/analysis/start",
    payload,
  );
  return data;
}

export async function getAnalysisStatus(analysisId: string) {
  const { data } = await api.get<AnalysisStatus>(`/api/analysis/${analysisId}/status`);
  return data;
}

export async function getReport(analysisId: string) {
  const { data } = await api.get<ReportPayload>(`/api/analysis/${analysisId}/report`);
  return data;
}

export async function sendChatMessage(analysisId: string, question: string) {
  const { data } = await api.post<ChatResponse>("/api/chat", {
    analysis_id: analysisId,
    question,
  });
  return data;
}

export async function healthCheck() {
  const { data } = await api.get<{ status: string }>("/health");
  return data;
}
