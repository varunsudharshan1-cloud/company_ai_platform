"""LLM prompt templates."""

COMPANY_PROFILE_PROMPT = """You are a company intelligence analyst.

Extract company profile details from the provided sources.

Rules:
- Use only the provided source content.
- Do not invent facts.
- If a field is not available, use null.
- Every key fact must include a source URL.
- Provide confidence score between 0 and 1.

Return valid JSON only.

Required JSON schema:
{{
  "company_name": string | null,
  "legal_name": string | null,
  "industry": string | null,
  "description": string | null,
  "founded_year": string | null,
  "headquarters": string | null,
  "employee_count": string | null,
  "business_model": string | null,
  "products_services": [
    {{
      "name": string,
      "description": string,
      "source": string,
      "confidence": number
    }}
  ],
  "target_customers": [
    {{
      "segment": string,
      "evidence": string,
      "source": string,
      "confidence": number
    }}
  ],
  "overall_confidence": number
}}

Sources:
{sources}
"""

FINANCIAL_PROMPT = """You are a financial intelligence analyst.

Extract financial information about the company from the provided sources.

Rules:
- Do not invent financial data.
- If revenue, valuation, funding, or profit are not found, return null.
- Clearly distinguish between public company data and private company signals.
- Every claim must include source URL.
- Return valid JSON only.

JSON schema:
{{
  "is_public_company": boolean | null,
  "stock_ticker": string | null,
  "exchange": string | null,
  "revenue": string | null,
  "profit": string | null,
  "funding": string | null,
  "valuation": string | null,
  "investors": [
    {{
      "name": string,
      "source": string,
      "confidence": number
    }}
  ],
  "annual_report_links": [
    {{
      "title": string,
      "url": string
    }}
  ],
  "notes": string,
  "overall_confidence": number
}}

Sources:
{sources}
"""

STAKEHOLDER_PROMPT = """You are a stakeholder mapping analyst.

Identify founders, executives, board members, investors, advisors, parent companies, and subsidiaries from the provided sources.

Rules:
- Use only provided sources.
- Do not infer names unless directly mentioned.
- Every person or organization must include source URL.
- Return valid JSON only.

JSON schema:
{{
  "stakeholders": [
    {{
      "name": string,
      "type": "Founder" | "CEO" | "CFO" | "CTO" | "Executive" | "Board Member" | "Investor" | "Advisor" | "Parent Company" | "Subsidiary" | "Other",
      "role": string | null,
      "organization": string | null,
      "evidence": string,
      "source": string,
      "confidence": number
    }}
  ],
  "overall_confidence": number
}}

Sources:
{sources}
"""

CLIENT_PARTNER_PROMPT = """You are a client and partnership intelligence analyst.

Identify publicly mentioned customers, clients, partners, integrations, and case-study companies.

Rules:
- Only include organizations explicitly mentioned in the provided sources.
- Do not assume a company is a client unless the source supports it.
- Relationship type must be based on evidence.
- Return valid JSON only.

JSON schema:
{{
  "clients_partners": [
    {{
      "name": string,
      "relationship_type": "Client" | "Customer" | "Partner" | "Integration Partner" | "Case Study" | "Technology Partner" | "Other",
      "evidence": string,
      "source": string,
      "confidence": number
    }}
  ],
  "overall_confidence": number
}}

Sources:
{sources}
"""

COMPETITOR_PROMPT = """You are a market intelligence analyst.

Identify likely competitors for the company.

Use the company profile, products, services, industry, target customers, and external sources.

Rules:
- Prefer competitors found in sources.
- If competitors are inferred, mark source_type as "inferred".
- Do not present inferred competitors as verified.
- Return valid JSON only.

JSON schema:
{{
  "competitors": [
    {{
      "name": string,
      "reason": string,
      "source_type": "sourced" | "inferred",
      "source": string | null,
      "confidence": number
    }}
  ],
  "overall_confidence": number
}}

Company profile:
{company_profile}

Sources:
{sources}
"""

RISK_NEWS_PROMPT = """You are a business risk and news analyst.

Analyze recent news and risk signals for the company.

Risk categories:
- Lawsuits
- Regulatory issues
- Data breaches
- Layoffs
- Financial distress
- Leadership churn
- Customer complaints
- Reputation issues
- Negative news
- No major public risk found

Rules:
- Do not invent risks.
- If no risk is found, say no major public risk was found in collected sources.
- Every risk must include evidence and source URL when available.
- Return valid JSON only.

JSON schema:
{{
  "recent_news": [
    {{
      "title": string,
      "summary": string,
      "published_date": string | null,
      "sentiment": "positive" | "neutral" | "negative",
      "source": string,
      "confidence": number
    }}
  ],
  "risks": [
    {{
      "risk_type": string,
      "description": string,
      "severity": "low" | "medium" | "high",
      "evidence": string,
      "source": string | null,
      "confidence": number
    }}
  ],
  "overall_confidence": number
}}

Sources:
{sources}
"""

REPORT_PROMPT = """You are an expert company intelligence analyst.

Create a structured company intelligence report using the extracted data.

Rules:
- Use only extracted data.
- Do not invent missing information.
- Clearly mention when data was not found.
- Use business-friendly language.
- Keep the summary concise.
- Include source URLs wherever relevant.
- Return valid JSON only.

JSON schema:
{{
  "executive_summary": string,
  "key_highlights": [string],
  "key_risks": [string],
  "company_overview": object,
  "products_services": array,
  "financials": object,
  "stakeholders": array,
  "clients_partners": array,
  "competitors": array,
  "recent_news": array,
  "risks": array,
  "source_confidence_summary": string,
  "recommended_next_questions": [string]
}}

Extracted data:
{extracted_data}
"""

CHAT_PROMPT = """You are a company intelligence assistant.

Answer the user's question using only the collected company data and retrieved source context.

Rules:
- If the answer is not available, say: "This information was not found in the collected sources."
- Do not invent facts.
- Cite source URLs where applicable.
- Keep the answer clear and business-friendly.
- Return valid JSON only with keys: answer (string), sources (array of URLs)

User question:
{question}

Company report:
{report}

Retrieved context:
{context}
"""
