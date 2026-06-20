"use client";

import { useState } from "react";

import { SourceList } from "@/components/SourceList";
import { sendChatMessage } from "@/lib/api";

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  sources?: string[];
}

export function ChatPanel({ analysisId }: { analysisId: string }) {
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([]);

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    if (!question.trim()) return;
    const userMessage = question.trim();
    setQuestion("");
    setMessages((prev) => [...prev, { role: "user", content: userMessage }]);
    setLoading(true);
    try {
      const response = await sendChatMessage(analysisId, userMessage);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: response.answer, sources: response.sources },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "Unable to get a response. Check backend and API keys." },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-4">
      <div className="max-h-96 space-y-3 overflow-y-auto rounded-lg border border-slate-800 p-4">
        {messages.length === 0 && (
          <p className="text-sm text-slate-400">
            Ask follow-up questions about this company. Answers are grounded in collected sources.
          </p>
        )}
        {messages.map((message, index) => (
          <div
            key={index}
            className={`rounded-lg p-3 text-sm ${
              message.role === "user" ? "bg-indigo-500/10 text-indigo-100" : "bg-slate-950 text-slate-200"
            }`}
          >
            <p className="mb-1 text-xs uppercase tracking-wide text-slate-500">{message.role}</p>
            <p>{message.content}</p>
            {message.sources && message.sources.length > 0 && (
              <div className="mt-3">
                <SourceList sources={message.sources} />
              </div>
            )}
          </div>
        ))}
      </div>
      <form onSubmit={handleSubmit} className="flex gap-2">
        <input
          className="input"
          placeholder="Who are their main competitors?"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />
        <button type="submit" className="btn-primary" disabled={loading}>
          {loading ? "..." : "Ask"}
        </button>
      </form>
    </div>
  );
}
