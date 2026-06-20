Cursor Prompt: Build Company Intelligence Agentic AI Platform POC
Project Name

Company Intelligence Agentic AI Platform

Objective

Build a Proof of Concept application where a user provides a company website URL, and the system automatically gathers publicly available information about that company, analyzes it using agentic AI workflows, and generates a structured company intelligence report.

The platform should collect and present details such as:

Company overview
Products and services
Leadership and stakeholders
Financial information, if publicly available
Clients and partners
Competitors
Recent news
Risk signals
Source-backed AI summary
Follow-up company intelligence chat

This is a POC only, so keep the architecture lightweight and easy to run locally.

Do not use the following in this POC:

Redis
Celery
GCS
S3
Clerk
Auth.js
Docker
GCP Cloud Run
Complex authentication
Multi-tenant SaaS setup

These will be added later during MVP or production phase.

Recommended POC Tech Stack

Use the following stack:

Frontend:        Next.js + TypeScript + Tailwind CSS
Backend:         Python FastAPI
Agent Framework: LangGraph
LLM:             OpenAI
Web Crawling:    Playwright + BeautifulSoup
Search:          Tavily or Serper API
Parser:          Docling, if PDF parsing is required
Vector DB:       Qdrant local
Database:        SQLite for POC
File Storage:    Local filesystem
Background Jobs: FastAPI BackgroundTasks or simple async tasks
Observability:   Basic logging first, Langfuse optional
Deployment:      Local development only
Important POC Principle

This should be designed like a real agentic AI product, but implemented in a simple way for POC.

The system should not be a simple scraper.

It should behave like an AI research analyst that:

Accepts a company URL.
Crawls the company website.
Searches the web for more information.
Extracts useful facts.
Verifies and assigns confidence.
Stores the data.
Generates a structured intelligence report.
Allows the user to chat with the gathered company knowledge.
High-Level Architecture

Build the system with this architecture:

User
  |
  v
Next.js Frontend
  |
  v
FastAPI Backend
  |
  v
LangGraph Agent Workflow
  |
  |-- URL Intake Agent
  |-- Website Crawler Agent
  |-- Search Discovery Agent
  |-- Company Profile Agent
  |-- Financial Intelligence Agent
  |-- Stakeholder Mapping Agent
  |-- Client & Partner Agent
  |-- Competitor Agent
  |-- Risk & News Agent
  |-- Source Verification Agent
  |-- Report Generation Agent
  |-- Chat Agent
  |
  v
Data Layer
  |-- SQLite
  |-- Qdrant local
  |-- Local filesystem
Application Flow
Step 1: User submits company URL

The user enters:

https://company.com

Optional fields:

Research Purpose:
- Sales Intelligence
- Investment Research
- Vendor Risk
- Market Research

Research Depth:
- Quick Scan
- Deep Research

For the POC, default to:

Research Purpose: Sales Intelligence
Research Depth: Quick Scan
Step 2: Backend creates analysis job

When the user submits a company URL:

Create a new analysis job.
Generate a unique analysis_id.
Store the initial job in SQLite.
Start the agent workflow.
Return the analysis_id to the frontend.
Frontend should show an agent progress screen.

Since this is a POC, use FastAPI async execution or BackgroundTasks.

Do not use Redis or Celery.

Step 3: Agent workflow runs

The LangGraph workflow should execute multiple agents step by step.

The workflow state should include:

class CompanyAnalysisState(TypedDict):
    analysis_id: str
    company_url: str
    company_name: Optional[str]
    domain: Optional[str]
    purpose: str
    depth: str

    crawled_pages: List[dict]
    discovered_sources: List[dict]

    company_profile: Optional[dict]
    financials: Optional[dict]
    stakeholders: List[dict]
    clients_partners: List[dict]
    competitors: List[dict]
    news: List[dict]
    risks: List[dict]

    source_confidence: List[dict]
    final_report: Optional[dict]

    errors: List[str]
    current_step: str
    status: str
Required Agents
1. URL Intake Agent

Purpose:

Validate the submitted URL and extract basic company identity.

Responsibilities:

Normalize URL.
Extract domain.
Check if the website is reachable.
Extract possible company name from:
Page title
Meta tags
Domain name
Homepage content
Save basic details to SQLite.

Output example:

{
  "company_url": "https://example.com",
  "domain": "example.com",
  "company_name": "Example Inc.",
  "is_reachable": true
}
2. Website Crawler Agent

Purpose:

Crawl important pages from the company website.

For POC, crawl only high-value pages:

Homepage
About
Leadership
Team
Products
Solutions
Services
Customers
Clients
Case Studies
Partners
Investor Relations
News
Blog
Contact
Careers

Responsibilities:

Start from the homepage.
Extract links from the same domain.
Prioritize URLs containing keywords like:
about
company
team
leadership
product
service
solution
customer
client
partner
case-study
investor
news
blog
careers
Limit crawl depth to 2 for POC.
Limit total crawled pages to 20 for Quick Scan.
Limit total crawled pages to 50 for Deep Research.
Extract clean text from each page.
Store raw page content locally.
Store cleaned page content in SQLite.
Embed content into Qdrant.

Output example:

[
  {
    "url": "https://example.com/about",
    "title": "About Example",
    "content": "Example is a SaaS company...",
    "source_type": "official_website"
  }
]
3. Search Discovery Agent

Purpose:

Find external public sources related to the company.

Use Tavily or Serper API.

Search queries should include:

{company_name} company overview
{company_name} CEO founder leadership
{company_name} revenue funding financials
{company_name} clients customers partners
{company_name} competitors
{company_name} recent news
{company_name} lawsuit controversy risk
{company_name} annual report investor relations

Responsibilities:

Search the web.
Collect top results.
Store source title, URL, snippet, published date if available.
Avoid duplicate URLs.
Ignore low-quality or irrelevant results where possible.
Store results in SQLite.
Optionally crawl the content of top external pages.

Output example:

[
  {
    "title": "Example raises Series B funding",
    "url": "https://news-site.com/example-series-b",
    "snippet": "Example Inc. raised $30M...",
    "source_type": "news"
  }
]
4. Company Profile Agent

Purpose:

Extract basic company profile information from crawled and discovered sources.

Extract:

Company name
Legal name if available
Industry
Business model
Description
Founded year
Headquarters
Employee count
Website
Products
Services
Target customers
Geographies served

Use LLM extraction with structured JSON output.

Output format:

{
  "company_name": "Example Inc.",
  "industry": "B2B SaaS",
  "description": "Example provides workflow automation software.",
  "founded_year": "2018",
  "headquarters": "San Francisco, CA",
  "employee_count": "201-500",
  "business_model": "Subscription SaaS",
  "products_services": [
    "Workflow automation",
    "Analytics dashboard"
  ],
  "target_customers": [
    "Enterprise operations teams",
    "Finance teams"
  ],
  "confidence": 0.82,
  "sources": [
    "https://example.com/about"
  ]
}
5. Financial Intelligence Agent

Purpose:

Find financial details where publicly available.

Extract:

Revenue
Profit
Funding
Valuation
Investors
Stock ticker
Market cap
Annual report links
Investor presentation links
Recent funding news
Public/private company status

Important rule:

If financial data is not available, clearly say:

Financial details are not publicly available from the collected sources.

Do not hallucinate financials.

Every financial claim must have a source URL and confidence score.

Output format:

{
  "is_public_company": false,
  "stock_ticker": null,
  "revenue": null,
  "funding": "$30M Series B",
  "valuation": null,
  "investors": ["ABC Ventures", "XYZ Capital"],
  "confidence": 0.76,
  "sources": [
    "https://news-site.com/example-series-b"
  ],
  "notes": "Revenue was not found in public sources."
}
6. Stakeholder Mapping Agent

Purpose:

Identify key people and stakeholders.

Extract:

Founders
CEO
CFO
CTO
COO
Board members
Investors
Advisors
Parent company
Subsidiaries

Output format:

[
  {
    "name": "Jane Doe",
    "role": "CEO",
    "organization": "Example Inc.",
    "source": "https://example.com/leadership",
    "confidence": 0.88
  }
]
7. Client & Partner Agent

Purpose:

Identify public clients, customers, partners, and case studies.

Extract from:

Customer pages
Case studies
Testimonials
Partner pages
Press releases
News articles

Important rule:

Only list clients if there is evidence.

Do not assume clients.

Output format:

[
  {
    "name": "Big Retail Co.",
    "relationship_type": "Customer",
    "evidence": "Listed on customer page",
    "source": "https://example.com/customers",
    "confidence": 0.84
  },
  {
    "name": "Cloud Provider Inc.",
    "relationship_type": "Partner",
    "evidence": "Mentioned as integration partner",
    "source": "https://example.com/partners",
    "confidence": 0.81
  }
]
8. Competitor Agent

Purpose:

Identify competitors and comparable companies.

Use:

Official website positioning
Search results
Product category
Market category
LLM reasoning based on extracted company profile

Output format:

[
  {
    "name": "Competitor A",
    "reason": "Offers similar workflow automation platform for enterprise teams.",
    "confidence": 0.73,
    "source": "Search discovery + company category"
  }
]

Important rule:

Competitor identification can include AI inference, but it must be marked clearly as inferred if not directly sourced.

9. Risk & News Agent

Purpose:

Find recent news and risk signals.

Risk categories:

Negative news
Lawsuits
Regulatory issues
Data breaches
Layoffs
Financial distress
Leadership churn
Customer complaints
Reputation issues
Website inactivity

Output format:

{
  "recent_news": [
    {
      "title": "Example launches new AI product",
      "url": "https://news-site.com/example-launch",
      "published_date": "2026-01-15",
      "summary": "Example launched...",
      "sentiment": "positive"
    }
  ],
  "risks": [
    {
      "risk_type": "No major public risk found",
      "description": "No lawsuits, breaches, or major negative news found in collected sources.",
      "severity": "low",
      "confidence": 0.68,
      "sources": []
    }
  ]
}
10. Source Verification Agent

Purpose:

Assign confidence scores to extracted facts.

Confidence should be based on:

Source reliability
Number of independent sources
Recency
Whether source is official or third-party
Whether multiple sources agree

Suggested scoring:

0.90 - 1.00: Confirmed by official source or multiple reliable sources
0.75 - 0.89: Strong evidence from one reliable source
0.50 - 0.74: Partially supported or inferred
0.25 - 0.49: Weak evidence
0.00 - 0.24: Unverified

Source priority:

Official company website
Regulatory filings
Annual reports
Investor relations pages
Reputable news sources
Known business databases
Blogs and low-authority pages
11. Report Generation Agent

Purpose:

Generate final structured company intelligence report.

Report sections:

Executive Summary
Company Overview
Products and Services
Business Model
Financial Intelligence
Leadership and Stakeholders
Clients and Partners
Competitors
Recent News
Risk Signals
Source Confidence
Recommended Next Questions

Output format:

{
  "executive_summary": "...",
  "company_overview": {},
  "products_services": [],
  "financials": {},
  "stakeholders": [],
  "clients_partners": [],
  "competitors": [],
  "news": [],
  "risks": [],
  "source_confidence": [],
  "recommended_questions": [
    "Who are the company's main competitors?",
    "Is this company financially stable?",
    "What are the major risk signals?"
  ]
}
12. Chat Agent

Purpose:

Allow user to ask follow-up questions about the analyzed company.

Examples:

Who are their top clients?
Is this company financially strong?
Who is the CEO?
What are the risks of working with this company?
Give me a sales pitch for this company.
Compare this company with competitors.

Use Qdrant retrieval + stored structured report.

Chat should:

Answer only from collected sources where possible.
Clearly say when information is not available.
Cite source URLs.
Avoid hallucination.
Use concise business-friendly language.
Frontend Requirements

Build a clean and professional SaaS-style UI using Next.js + TypeScript + Tailwind CSS.

Pages
1. Landing Page

Route:

/

Content:

Company Intelligence Agent

Subtitle:

Enter any company URL and get AI-powered intelligence on financials, stakeholders, clients, competitors, news, and risk signals.

CTA button:

Analyze Company

Clicking CTA should go to:

/analyze
2. Analyze Page

Route:

/analyze

Fields:

Company URL
Research Purpose
Research Depth

Purpose dropdown:

Sales Intelligence
Investment Research
Vendor Risk
Market Research

Depth dropdown:

Quick Scan
Deep Research

Submit button:

Start Analysis

On submit:

Call FastAPI endpoint.
Receive analysis_id.
Navigate to /analysis/{analysis_id}.
3. Analysis Progress Page

Route:

/analysis/{analysis_id}

Show:

Analyzing company...

Display agent progress steps:

Validating URL
Crawling company website
Discovering external sources
Extracting company profile
Analyzing financials
Mapping stakeholders
Finding clients and partners
Identifying competitors
Checking news and risks
Verifying sources
Generating report
Completed

Use polling every 2–3 seconds for POC.

Do not use WebSockets for POC unless easy.

When status is completed, show button:

View Report

Navigate to:

/report/{analysis_id}
4. Report Dashboard Page

Route:

/report/{analysis_id}

Build dashboard with left-side tabs:

Executive Summary
Overview
Products & Services
Financials
Stakeholders
Clients & Partners
Competitors
News
Risks
Sources
AI Chat

Each tab should display structured information.

Use cards, tables, badges, and confidence indicators.

Example confidence display:

High Confidence
Medium Confidence
Low Confidence
Unverified
5. AI Chat Panel

Inside the report page, add a chat panel.

User can ask questions about the analyzed company.

Frontend sends:

{
  "analysis_id": "abc123",
  "question": "Who are the company's clients?"
}

Backend returns:

{
  "answer": "...",
  "sources": [
    "https://example.com/customers"
  ]
}
Backend Requirements

Use FastAPI.

Recommended backend folder structure:

backend/
  app/
    main.py
    config.py
    database.py

    api/
      routes_analysis.py
      routes_chat.py
      routes_health.py

    agents/
      graph.py
      state.py
      url_intake_agent.py
      website_crawler_agent.py
      search_discovery_agent.py
      company_profile_agent.py
      financial_agent.py
      stakeholder_agent.py
      client_partner_agent.py
      competitor_agent.py
      risk_news_agent.py
      source_verification_agent.py
      report_generation_agent.py
      chat_agent.py

    services/
      crawler_service.py
      search_service.py
      llm_service.py
      embedding_service.py
      qdrant_service.py
      report_service.py
      source_service.py

    models/
      schemas.py
      db_models.py

    storage/
      local_storage.py

    utils/
      url_utils.py
      text_cleaning.py
      confidence.py
      logging.py

  data/
    raw_pages/
    reports/
    sqlite/
Frontend Folder Structure

Use Next.js App Router.

frontend/
  app/
    page.tsx
    analyze/
      page.tsx
    analysis/
      [analysisId]/
        page.tsx
    report/
      [analysisId]/
        page.tsx

  components/
    Navbar.tsx
    CompanyUrlForm.tsx
    AgentProgress.tsx
    ReportTabs.tsx
    ReportCard.tsx
    ConfidenceBadge.tsx
    SourceList.tsx
    ChatPanel.tsx

  lib/
    api.ts
    types.ts

  styles/
    globals.css
API Endpoints
Health Check
GET /health

Response:

{
  "status": "ok"
}
Start Analysis
POST /api/analysis/start

Request:

{
  "company_url": "https://example.com",
  "purpose": "Sales Intelligence",
  "depth": "Quick Scan"
}

Response:

{
  "analysis_id": "uuid",
  "status": "started"
}
Get Analysis Status
GET /api/analysis/{analysis_id}/status

Response:

{
  "analysis_id": "uuid",
  "status": "running",
  "current_step": "Crawling company website",
  "progress": 35,
  "steps": [
    {
      "name": "Validating URL",
      "status": "completed"
    },
    {
      "name": "Crawling company website",
      "status": "running"
    }
  ]
}
Get Report
GET /api/analysis/{analysis_id}/report

Response:

{
  "analysis_id": "uuid",
  "company_name": "Example Inc.",
  "report": {
    "executive_summary": "...",
    "company_overview": {},
    "financials": {},
    "stakeholders": [],
    "clients_partners": [],
    "competitors": [],
    "news": [],
    "risks": [],
    "sources": []
  }
}
Chat
POST /api/chat

Request:

{
  "analysis_id": "uuid",
  "question": "Who are their main competitors?"
}

Response:

{
  "answer": "The company appears to compete with...",
  "sources": [
    "https://example.com/source-1"
  ]
}
SQLite Database Design

Use SQLite for POC.

Tables:

analyses
CREATE TABLE analyses (
    id TEXT PRIMARY KEY,
    company_url TEXT NOT NULL,
    company_name TEXT,
    domain TEXT,
    purpose TEXT,
    depth TEXT,
    status TEXT,
    current_step TEXT,
    progress INTEGER,
    created_at TEXT,
    updated_at TEXT,
    error_message TEXT
);
sources
CREATE TABLE sources (
    id TEXT PRIMARY KEY,
    analysis_id TEXT,
    url TEXT,
    title TEXT,
    source_type TEXT,
    content TEXT,
    snippet TEXT,
    published_date TEXT,
    retrieved_at TEXT,
    confidence REAL,
    FOREIGN KEY (analysis_id) REFERENCES analyses(id)
);
reports
CREATE TABLE reports (
    id TEXT PRIMARY KEY,
    analysis_id TEXT,
    report_json TEXT,
    created_at TEXT,
    FOREIGN KEY (analysis_id) REFERENCES analyses(id)
);
chat_messages
CREATE TABLE chat_messages (
    id TEXT PRIMARY KEY,
    analysis_id TEXT,
    role TEXT,
    content TEXT,
    sources_json TEXT,
    created_at TEXT,
    FOREIGN KEY (analysis_id) REFERENCES analyses(id)
);
Qdrant Setup for POC

Use local Qdrant instance if available.

If Qdrant is not installed, provide fallback:

Store embeddings in memory or SQLite for POC.
But keep Qdrant service abstraction so it can be replaced later.

Collection name:

company_intelligence_docs

Payload metadata:

{
  "analysis_id": "uuid",
  "company_name": "Example Inc.",
  "source_url": "https://example.com/about",
  "source_type": "official_website",
  "title": "About Example",
  "retrieved_at": "2026-06-19"
}
Environment Variables

Create .env.example.

OPENAI_API_KEY=
TAVILY_API_KEY=
SERPER_API_KEY=

BACKEND_HOST=localhost
BACKEND_PORT=8000

FRONTEND_URL=http://localhost:3000

DATABASE_URL=sqlite:///./data/sqlite/company_intelligence.db

QDRANT_URL=http://localhost:6333
QDRANT_COLLECTION=company_intelligence_docs

LLM_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small

MAX_CRAWL_PAGES_QUICK=20
MAX_CRAWL_PAGES_DEEP=50

Use Tavily if TAVILY_API_KEY exists.

Use Serper if SERPER_API_KEY exists.

If neither exists, continue with only official website crawling and show a warning in the UI:

External search is not configured. Report is based only on the company website.
LLM Rules

Very important:

The AI must not hallucinate.

Use these rules in all extraction and report prompts:

You are a company intelligence analyst.
Extract only facts supported by the provided sources.
If information is missing, return null or say "Not found in collected sources."
Every important claim must include at least one source URL.
Do not invent financials, clients, stakeholders, investors, or news.
Use confidence scores from 0 to 1.
Distinguish between verified facts and inferred insights.
Report Writing Style

Use business-friendly language.

Avoid long paragraphs.

Use this style:

The company appears to operate in the B2B SaaS market based on its product and solution pages.

Financial details were not found in the collected public sources.

The company publicly lists three partners on its partner page.

No major public risk signals were found from the collected sources.
Error Handling

Handle:

Invalid URL
Website unreachable
Crawling timeout
No useful pages found
Search API not configured
LLM API failure
Qdrant unavailable
Report generation failure

Do not crash the app.

Return meaningful messages to frontend.

Example:

{
  "status": "failed",
  "error_message": "Website was unreachable. Please check the URL and try again."
}
Local Storage

Use local filesystem only for POC.

Create:

backend/data/raw_pages/{analysis_id}/
backend/data/reports/{analysis_id}/
backend/data/sqlite/

Store:

Raw HTML
Cleaned markdown/text
Final JSON report
Optional PDF later

Do not use GCS or S3.

POC Run Commands

The app should be easy to run locally.

Backend
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

For Windows:

cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
Frontend
cd frontend
npm install
npm run dev

Frontend should run on:

http://localhost:3000

Backend should run on:

http://localhost:8000
Backend Dependencies

Create requirements.txt.

Include:

fastapi
uvicorn
pydantic
pydantic-settings
python-dotenv
httpx
beautifulsoup4
playwright
lxml
langgraph
langchain
langchain-openai
openai
qdrant-client
sqlalchemy
aiosqlite
tavily-python
google-search-results
python-multipart
tenacity
docling

After installing Playwright, setup browsers:

playwright install
Frontend Dependencies

Use:

npx create-next-app@latest frontend --typescript --tailwind --eslint --app

Install:

npm install axios lucide-react clsx

Optional UI library:

npm install @radix-ui/react-tabs @radix-ui/react-dialog
UI Design Direction

Build a modern dark-themed dashboard.

Style:

Professional
Minimal
AI SaaS style
Dark background
Blue/purple highlights
Cards and tabs
Clear confidence badges
Agent progress animation

Landing page should feel like:

AI-powered due diligence assistant
Company research analyst
Business intelligence copilot
Agent Progress UI

Show the agent workflow visually.

Example:

✓ URL validated
✓ Website crawled
✓ External sources discovered
✓ Company profile extracted
○ Financials analyzing
○ Stakeholders pending
○ Report generation pending

Each step should have:

Step name
Status: pending/running/completed/failed
Short description
Report UI Details
Executive Summary Tab

Show:

Company name
One-line description
Business category
Confidence score
Key highlights
Key risks
Recommended next steps
Overview Tab

Show cards:

Industry
Business model
Headquarters
Founded year
Employee count
Products/services
Target customers
Financials Tab

Show:

Public/private status
Revenue
Funding
Valuation
Investors
Stock ticker
Market cap
Notes
Sources

If missing:

Financial details were not found in collected public sources.
Stakeholders Tab

Show table:

Name
Role
Organization
Source
Confidence
Clients & Partners Tab

Show table:

Name
Relationship Type
Evidence
Source
Confidence
Competitors Tab

Show cards:

Competitor name
Reason
Source/evidence
Confidence
News Tab

Show:

Title
Summary
Published date
Sentiment
Source URL
Risks Tab

Show:

Risk type
Description
Severity
Confidence
Sources
Sources Tab

Show all collected sources:

Title
URL
Source type
Confidence
Retrieved date
AI Chat Tab

Show:

Chat input
Chat answer
Source links
Conversation history
Backend Implementation Instructions

Implement the backend incrementally.

Phase 1: Project setup

Create:

FastAPI app
SQLite database
Environment config
Health endpoint
Analysis start endpoint
Status endpoint
Report endpoint
Chat endpoint
Phase 2: URL intake and crawling

Implement:

URL validation
Homepage fetch
Internal link extraction
Priority page selection
Clean text extraction
Local storage
SQLite source storage
Phase 3: Search discovery

Implement Tavily or Serper search.

If no API key, continue without external search.

Phase 4: LangGraph workflow

Create graph with nodes:

url_intake
website_crawler
search_discovery
company_profile
financials
stakeholders
clients_partners
competitors
risk_news
source_verification
report_generation

For POC, execute sequentially.

Phase 5: LLM extraction

Create reusable LLM service.

Use structured JSON prompts.

Validate JSON before storing.

If JSON parsing fails, retry once.

Phase 6: Qdrant integration

Embed crawled and discovered content.

Store vectors with metadata.

Use retrieval for chat.

If Qdrant is unavailable, chat should still use report JSON.

Phase 7: Frontend

Build pages and connect APIs.

Phase 8: Polish

Add:

Loading states
Error states
Empty states
Confidence badges
Source links
Nice dashboard layout
Agent Prompt Templates
Company Profile Extraction Prompt
You are a company intelligence analyst.

Extract company profile details from the provided sources.

Rules:
- Use only the provided source content.
- Do not invent facts.
- If a field is not available, use null.
- Every key fact must include a source URL.
- Provide confidence score between 0 and 1.

Return valid JSON only.

Required JSON schema:
{
  "company_name": string | null,
  "legal_name": string | null,
  "industry": string | null,
  "description": string | null,
  "founded_year": string | null,
  "headquarters": string | null,
  "employee_count": string | null,
  "business_model": string | null,
  "products_services": [
    {
      "name": string,
      "description": string,
      "source": string,
      "confidence": number
    }
  ],
  "target_customers": [
    {
      "segment": string,
      "evidence": string,
      "source": string,
      "confidence": number
    }
  ],
  "overall_confidence": number
}

Sources:
{sources}
Financial Extraction Prompt
You are a financial intelligence analyst.

Extract financial information about the company from the provided sources.

Rules:
- Do not invent financial data.
- If revenue, valuation, funding, or profit are not found, return null.
- Clearly distinguish between public company data and private company signals.
- Every claim must include source URL.
- Return valid JSON only.

JSON schema:
{
  "is_public_company": boolean | null,
  "stock_ticker": string | null,
  "exchange": string | null,
  "revenue": string | null,
  "profit": string | null,
  "funding": string | null,
  "valuation": string | null,
  "investors": [
    {
      "name": string,
      "source": string,
      "confidence": number
    }
  ],
  "annual_report_links": [
    {
      "title": string,
      "url": string
    }
  ],
  "notes": string,
  "overall_confidence": number
}

Sources:
{sources}
Stakeholder Extraction Prompt
You are a stakeholder mapping analyst.

Identify founders, executives, board members, investors, advisors, parent companies, and subsidiaries from the provided sources.

Rules:
- Use only provided sources.
- Do not infer names unless directly mentioned.
- Every person or organization must include source URL.
- Return valid JSON only.

JSON schema:
{
  "stakeholders": [
    {
      "name": string,
      "type": "Founder" | "CEO" | "CFO" | "CTO" | "Executive" | "Board Member" | "Investor" | "Advisor" | "Parent Company" | "Subsidiary" | "Other",
      "role": string | null,
      "organization": string | null,
      "evidence": string,
      "source": string,
      "confidence": number
    }
  ],
  "overall_confidence": number
}

Sources:
{sources}
Client and Partner Extraction Prompt
You are a client and partnership intelligence analyst.

Identify publicly mentioned customers, clients, partners, integrations, and case-study companies.

Rules:
- Only include organizations explicitly mentioned in the provided sources.
- Do not assume a company is a client unless the source supports it.
- Relationship type must be based on evidence.
- Return valid JSON only.

JSON schema:
{
  "clients_partners": [
    {
      "name": string,
      "relationship_type": "Client" | "Customer" | "Partner" | "Integration Partner" | "Case Study" | "Technology Partner" | "Other",
      "evidence": string,
      "source": string,
      "confidence": number
    }
  ],
  "overall_confidence": number
}

Sources:
{sources}
Competitor Analysis Prompt
You are a market intelligence analyst.

Identify likely competitors for the company.

Use the company profile, products, services, industry, target customers, and external sources.

Rules:
- Prefer competitors found in sources.
- If competitors are inferred, mark source_type as "inferred".
- Do not present inferred competitors as verified.
- Return valid JSON only.

JSON schema:
{
  "competitors": [
    {
      "name": string,
      "reason": string,
      "source_type": "sourced" | "inferred",
      "source": string | null,
      "confidence": number
    }
  ],
  "overall_confidence": number
}

Company profile:
{company_profile}

Sources:
{sources}
Risk and News Prompt
You are a business risk and news analyst.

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
{
  "recent_news": [
    {
      "title": string,
      "summary": string,
      "published_date": string | null,
      "sentiment": "positive" | "neutral" | "negative",
      "source": string,
      "confidence": number
    }
  ],
  "risks": [
    {
      "risk_type": string,
      "description": string,
      "severity": "low" | "medium" | "high",
      "evidence": string,
      "source": string | null,
      "confidence": number
    }
  ],
  "overall_confidence": number
}

Sources:
{sources}
Final Report Prompt
You are an expert company intelligence analyst.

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
{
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
}

Extracted data:
{extracted_data}
Chat Prompt
You are a company intelligence assistant.

Answer the user's question using only the collected company data and retrieved source context.

Rules:
- If the answer is not available, say: "This information was not found in the collected sources."
- Do not invent facts.
- Cite source URLs where applicable.
- Keep the answer clear and business-friendly.

User question:
{question}

Company report:
{report}

Retrieved context:
{context}
Acceptance Criteria

The POC is complete when:

User can enter a company URL.
Backend creates an analysis job.
Frontend shows progress of agents.
System crawls official website pages.
System optionally discovers external sources using search API.
System extracts company profile.
System extracts stakeholders.
System extracts clients and partners where available.
System extracts financials where available.
System identifies competitors.
System identifies recent news and risks.
System generates structured report.
Report is visible in dashboard tabs.
User can ask follow-up questions in AI Chat.
Responses include source URLs where available.
Missing information is clearly marked instead of hallucinated.
App runs locally with frontend and backend.