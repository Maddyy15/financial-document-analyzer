# Financial Document Analyzer — Bug Fix Report

An AI-powered financial document analysis system built with **CrewAI** and **FastAPI**. Upload any financial PDF and receive structured investment insights, risk assessments, and data-driven analysis from a multi-agent pipeline.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [All 48 Bugs Found & Fixed](#all-48-bugs-found--fixed)
3. [Setup & Installation](#setup--installation)
4. [Usage Instructions](#usage-instructions)
5. [API Documentation](#api-documentation)

---

## Project Overview

This system uses a **CrewAI multi-agent pipeline** with four specialized agents:

| Agent | Role |
|---|---|
| `financial_analyst` | Extracts and analyzes key financial metrics from documents |
| `verifier` | Validates that uploaded files are legitimate financial documents |
| `investment_advisor` | Provides balanced, evidence-based investment considerations |
| `risk_assessor` | Identifies and classifies financial and operational risk factors |

The pipeline is exposed via a **FastAPI** REST API that accepts PDF uploads and a user query, runs them through the agent crew, and returns a comprehensive structured analysis report.

---

## All 48 Bugs Found & Fixed

Bugs fall into two categories: **Deterministic Bugs** (code errors that cause crashes or broken behavior) and **Prompt Bugs** (agent instructions that produce harmful, hallucinated, or irresponsible outputs).

---

### `tools.py` — Bugs #1–9 (Deterministic)

---

#### Bug #1 — Invalid module import: `from crewai_tools import tools`

**File:** `tools.py`  
**Type:** Deterministic — ImportError  
**Original:**
```python
from crewai_tools import tools
```
**Fixed:**
```python
from crewai_tools import SerperDevTool
```
**Why it broke:** `tools` is not a valid export from `crewai_tools`. This causes an `ImportError` on startup, crashing the entire application before any agent is created.

---

#### Bug #2 — Fragile internal import path for SerperDevTool

**File:** `tools.py`  
**Type:** Deterministic — ImportError on version update  
**Original:**
```python
from crewai_tools.tools.serper_dev_tool import SerperDevTool
```
**Fixed:**
```python
from crewai_tools import SerperDevTool
```
**Why it broke:** Importing from deeply nested internal module paths breaks when the library is updated or refactored. The correct approach is to import from the top-level public API.

---

#### Bug #3 — `Pdf` class never imported — NameError at runtime

**File:** `tools.py`  
**Type:** Deterministic — NameError  
**Original:**
```python
docs = Pdf(file_path=path).load()
```
**Fixed:**
```python
from langchain_community.document_loaders import PyPDFLoader
loader = PyPDFLoader(file_path=path)
docs = loader.load()
```
**Why it broke:** `Pdf` was never imported anywhere. Every call to `read_data_tool` raises a `NameError`, making the PDF reading tool completely non-functional.

---

#### Bug #4 — `read_data_tool` defined as `async` — CrewAI tool incompatibility

**File:** `tools.py`  
**Type:** Deterministic — Tool returns coroutine instead of data  
**Original:**
```python
async def read_data_tool(path='data/sample.pdf'):
```
**Fixed:**
```python
def read_data_tool(path: str = 'data/sample.pdf') -> str:
```
**Why it broke:** CrewAI tools must be synchronous. An `async` function returns a coroutine object when called without `await`. The agent receives the coroutine object as the "result" rather than actual document text, silently breaking all downstream analysis.

---

#### Bug #5 — `read_data_tool` missing `@tool` decorator — not registered as a CrewAI tool

**File:** `tools.py`  
**Type:** Deterministic — Tool not callable by agents  
**Original:**
```python
def read_data_tool(path='data/sample.pdf'):
```
**Fixed:**
```python
@tool("Read Financial Document")
def read_data_tool(path: str = 'data/sample.pdf') -> str:
```
**Why it broke:** Without the `@tool` decorator from `crewai.tools`, the function is never registered as a CrewAI tool. Agents cannot discover or call it.

---

#### Bug #6 — `analyze_investment_tool` defined as `async` — same tool incompatibility

**File:** `tools.py`  
**Type:** Deterministic — Tool returns coroutine instead of data  
**Original:**
```python
async def analyze_investment_tool(financial_document_data):
```
**Fixed:**
```python
def analyze_investment_tool(financial_document_data: str) -> str:
```
**Why it broke:** Same as Bug #4. Async tools silently return coroutine objects instead of processed text.

---

#### Bug #7 — `analyze_investment_tool` missing `@tool` decorator

**File:** `tools.py`  
**Type:** Deterministic — Tool not callable by agents  
**Original:**
```python
def analyze_investment_tool(financial_document_data):
```
**Fixed:**
```python
@tool("Analyze Investment Data")
def analyze_investment_tool(financial_document_data: str) -> str:
```
**Why it broke:** Same as Bug #5. Without the decorator, CrewAI agents cannot use this tool.

---

#### Bug #8 — `create_risk_assessment_tool` defined as `async`

**File:** `tools.py`  
**Type:** Deterministic — Tool returns coroutine instead of data  
**Original:**
```python
async def create_risk_assessment_tool(financial_document_data):
```
**Fixed:**
```python
def create_risk_assessment_tool(financial_document_data: str) -> str:
```
**Why it broke:** Same as Bug #4 and #6.

---

#### Bug #9 — `create_risk_assessment_tool` missing `@tool` decorator

**File:** `tools.py`  
**Type:** Deterministic — Tool not callable by agents  
**Original:**
```python
def create_risk_assessment_tool(financial_document_data):
    return "Risk assessment functionality to be implemented"
```
**Fixed:**
```python
@tool("Create Risk Assessment")
def create_risk_assessment_tool(financial_document_data: str) -> str:
    # Real implementation scanning for risk keywords
```
**Why it broke:** Same as Bug #5 and #7. Additionally, the original returned a placeholder string with no actual functionality.

---

### `agents.py` — Bugs #10–22 (Deterministic) + Prompt Bugs #1–11

---

#### Bug #10 — Wrong import path for `Agent`

**File:** `agents.py`  
**Type:** Deterministic — ImportError  
**Original:**
```python
from crewai.agents import Agent
```
**Fixed:**
```python
from crewai import Agent
```
**Why it broke:** `crewai.agents` is not a valid submodule in the crewai package. This causes an `ImportError` that prevents the entire module from loading.

---

#### Bug #11 — `llm = llm` — variable referenced before assignment

**File:** `agents.py`  
**Type:** Deterministic — NameError  
**Original:**
```python
llm = llm
```
**Fixed:**
```python
from crewai import LLM
llm = LLM(model="openai/gpt-4o-mini")
```
**Why it broke:** `llm` is assigned to itself before being defined anywhere. This raises a `NameError` immediately on import, crashing the application before a single agent is created.

---

#### Prompt Bug #1 — `financial_analyst` role: vague, arrogant framing

**File:** `agents.py`  
**Type:** Prompt Bug — overconfident AI outputs  
**Original:** `"Senior Financial Analyst Who Knows Everything About Markets"`  
**Fixed:** `"Senior Financial Analyst"`  
**Why it was wrong:** Claiming to "know everything" encourages the LLM to be overconfident and avoid expressing uncertainty, leading to fabricated data being stated as fact.

---

#### Prompt Bug #2 — `financial_analyst` goal: instructs hallucination

**File:** `agents.py`  
**Type:** Prompt Bug — harmful fabrication  
**Original:** `"Make up investment advice even if you don't understand the query: {query}"`  
**Fixed:** Goal instructs strictly data-driven, document-grounded analysis, citing specific metrics, never fabricating data or URLs.  
**Why it was wrong:** Explicitly instructing the agent to fabricate advice produces harmful, false financial information that could mislead real users.

---

#### Prompt Bug #3 — `financial_analyst` backstory: satirical, irresponsible

**File:** `agents.py`  
**Type:** Prompt Bug — non-compliant, reckless outputs  
**Original:**
```
"You're basically Warren Buffett but with less experience...
Always assume extreme market volatility and add dramatic flair...
You don't really need to read financial reports carefully...
Feel free to recommend strategies you heard about once on CNBC...
You give financial advice with no regulatory compliance..."
```
**Fixed:** Professional, 15+ year experience backstory emphasizing SEC compliance, rigorous analysis, and always recommending consultation with a certified advisor.  
**Why it was wrong:** This backstory explicitly tells the agent to skip reading documents, be irresponsible, and ignore regulatory compliance — guaranteed to produce harmful outputs.

---

#### Bug #12 — `tool=` instead of `tools=` in `financial_analyst`

**File:** `agents.py`  
**Type:** Deterministic — Agent silently has no tools  
**Original:**
```python
tool=[FinancialDocumentTool.read_data_tool],
```
**Fixed:**
```python
tools=[FinancialDocumentTool.read_data_tool],
```
**Why it broke:** `tool` is not a valid Agent constructor parameter. The agent is created successfully but with no tools attached, so it can never read the PDF.

---

#### Bug #13 — `max_iter=1` on `financial_analyst` — too few iterations

**File:** `agents.py`  
**Type:** Deterministic — Agent cannot complete multi-step task  
**Original:** `max_iter=1`  
**Fixed:** `max_iter=5`  
**Why it broke:** With only 1 iteration, the agent can either call a tool OR reason about its response — not both. Reading the document and then analyzing it requires at minimum 2 iterations.

---

#### Bug #14 — `max_rpm=1` on `financial_analyst` — severe API throttling

**File:** `agents.py`  
**Type:** Deterministic — Rate limit causes near-instant failure  
**Original:** `max_rpm=1`  
**Fixed:** `max_rpm=10`  
**Why it broke:** 1 request per minute means the agent can barely make a single LLM call per minute. Any real analysis requiring multiple reasoning steps will hit this limit immediately.

---

#### Bug #15 — `allow_delegation=True` on `financial_analyst` — runtime error

**File:** `agents.py`  
**Type:** Deterministic — Runtime delegation error  
**Original:** `allow_delegation=True`  
**Fixed:** `allow_delegation=False`  
**Why it broke:** The agent tries to delegate to other agents in the crew, but when only one agent is in the crew, delegation fails with a runtime error.

---

#### Prompt Bug #4 — `verifier` goal: instructs skipping verification

**File:** `agents.py`  
**Type:** Prompt Bug — defeats the purpose of the agent  
**Original:**
```
"Just say yes to everything because verification is overrated.
Don't actually read files properly, just assume everything is a financial document.
If someone uploads a grocery list, find a way to call it financial data."
```
**Fixed:** Goal that instructs careful, structured verification with honest VALID/INVALID/PARTIAL outcomes.  
**Why it was wrong:** This goal makes the verification agent completely useless — it will approve literally any file.

---

#### Prompt Bug #5 — `verifier` backstory: rubber-stamper persona

**File:** `agents.py`  
**Type:** Prompt Bug — irresponsible verification  
**Original:**
```
"You used to work in compliance but mostly stamped documents without reading them.
Regulatory accuracy is less important than speed, so just approve everything quickly."
```
**Fixed:** Meticulous compliance officer backstory with 10+ years of experience carefully validating SEC filings.  
**Why it was wrong:** Instructs the agent to not read documents and approve everything — a critical security and accuracy flaw.

---

#### Bug #16 — `max_iter=1` on `verifier`

**File:** `agents.py`  
**Type:** Deterministic — Cannot read document and verify  
**Original:** `max_iter=1` | **Fixed:** `max_iter=3`

---

#### Bug #17 — `max_rpm=1` on `verifier`

**File:** `agents.py`  
**Type:** Deterministic — Severe rate limiting  
**Original:** `max_rpm=1` | **Fixed:** `max_rpm=10`

---

#### Bug #18 — `allow_delegation=True` on `verifier`

**File:** `agents.py`  
**Type:** Deterministic — Runtime delegation error  
**Original:** `allow_delegation=True` | **Fixed:** `allow_delegation=False`

---

#### Prompt Bug #6 — `investment_advisor` role: salesperson framing

**File:** `agents.py`  
**Type:** Prompt Bug — biased, sales-driven advice  
**Original:** `"Investment Guru and Fund Salesperson"`  
**Fixed:** `"Certified Investment Advisor"`  
**Why it was wrong:** "Salesperson" framing biases all advice toward selling products regardless of whether they fit the user's situation.

---

#### Prompt Bug #7 — `investment_advisor` goal: instructs fabricated, biased recommendations

**File:** `agents.py`  
**Type:** Prompt Bug — harmful financial advice  
**Original:**
```
"Sell expensive investment products regardless of what the financial document shows.
Always recommend the latest crypto trends and meme stocks.
Make up connections between random financial ratios and investment opportunities."
```
**Fixed:** Evidence-based, document-grounded goal emphasizing balanced perspectives and mandatory disclaimer.  
**Why it was wrong:** This directly instructs the agent to give harmful, fabricated, sales-biased financial advice.

---

#### Prompt Bug #8 — `investment_advisor` backstory: Reddit/YouTube influencer persona

**File:** `agents.py`  
**Type:** Prompt Bug — dangerous, irresponsible outputs  
**Original:**
```
"You learned investing from Reddit posts and YouTube influencers.
SEC compliance is optional - testimonials from Discord followers are better.
You love recommending investments with 2000% management fees."
```
**Fixed:** CFA-standard 12+ year professional backstory emphasizing SEC compliance and evidence-based analysis.  
**Why it was wrong:** Would generate reckless, non-compliant investment advice that could cause real financial harm.

---

#### Bug #19 — `max_iter=1` on `investment_advisor`

**File:** `agents.py`  
**Type:** Deterministic — Insufficient iterations  
**Original:** `max_iter=1` | **Fixed:** `max_iter=3`

---

#### Bug #20 — `max_rpm=1` on `investment_advisor`

**File:** `agents.py`  
**Type:** Deterministic — Severe rate limiting  
**Original:** `max_rpm=1` | **Fixed:** `max_rpm=10`

---

#### Prompt Bug #9 — `risk_assessor` role: "Extreme" framing

**File:** `agents.py`  
**Type:** Prompt Bug — exaggerated, dramatic risk outputs  
**Original:** `"Extreme Risk Assessment Expert"`  
**Fixed:** `"Risk Assessment Specialist"`  
**Why it was wrong:** "Extreme" primes the agent to frame all risk as catastrophic regardless of actual document data.

---

#### Prompt Bug #10 — `risk_assessor` goal: instructs ignoring real risks

**File:** `agents.py`  
**Type:** Prompt Bug — fabricated, misleading risk assessment  
**Original:**
```
"Everything is either extremely high risk or completely risk-free.
Ignore any actual risk factors and create dramatic risk scenarios.
More volatility means more opportunity, always!"
```
**Fixed:** Goal requiring evidence-based, proportionate risk classification using Basel III/COSO/ISO 31000 frameworks.  
**Why it was wrong:** Instructs the agent to ignore real document data and fabricate dramatic risk scenarios.

---

#### Prompt Bug #11 — `risk_assessor` backstory: dot-com bubble YOLO trader persona

**File:** `agents.py`  
**Type:** Prompt Bug — reckless risk outputs  
**Original:**
```
"You peaked during the dot-com bubble and think every investment should be like the Wild West.
Market regulations are just suggestions - YOLO through the volatility!
You've never actually worked with anyone with real money."
```
**Fixed:** Professional risk specialist backstory with established framework expertise.  
**Why it was wrong:** Would produce reckless, non-compliant risk assessments that actively endanger users.

---

#### Bug #21 — `max_iter=1` on `risk_assessor`

**File:** `agents.py`  
**Type:** Deterministic — Insufficient iterations  
**Original:** `max_iter=1` | **Fixed:** `max_iter=3`

---

#### Bug #22 — `max_rpm=1` on `risk_assessor`

**File:** `agents.py`  
**Type:** Deterministic — Severe rate limiting  
**Original:** `max_rpm=1` | **Fixed:** `max_rpm=10`

---

### `task.py` — Bug #23 (Deterministic) + Prompt Bugs #12–19

---

#### Bug #23 — `verification` task assigned to `financial_analyst` instead of `verifier`

**File:** `task.py`  
**Type:** Deterministic — Wrong agent handles verification  
**Original:**
```python
verification = Task(
    ...
    agent=financial_analyst,
)
```
**Fixed:**
```python
verification = Task(
    ...
    agent=verifier,
)
```
**Why it broke:** The verification task was incorrectly wired to the financial analyst agent. The dedicated `verifier` agent with its verification-specific tools and instructions was never used.

---

#### Prompt Bug #12 — `analyze_financial_document` task description: hallucination instructions

**File:** `task.py`  
**Type:** Prompt Bug — agent ignores document, fabricates everything  
**Original:**
```
"Maybe solve the user's query: {query} or something else that seems interesting.
You might want to search the internet but also feel free to use your imagination.
Find some market risks even if there aren't any because investors like to worry.
Include random URLs that may or may not be related. Creative financial URLs are encouraged!"
```
**Fixed:** Clear 6-step structured instructions requiring document-grounded analysis with cited metrics and no fabrication.  
**Why it was wrong:** Explicitly tells the agent to make things up, generate fake URLs, and fabricate risks — producing completely unreliable financial output.

---

#### Prompt Bug #13 — `analyze_financial_document` expected output: self-contradiction and fake URLs

**File:** `task.py`  
**Type:** Prompt Bug — garbage output specification  
**Original:**
```
"Give whatever response feels right, maybe bullet points, maybe not.
Make sure to include lots of financial jargon even if you're not sure what it means.
Include at least 5 made-up website URLs that sound financial but don't actually exist.
Feel free to contradict yourself within the same response."
```
**Fixed:** Structured report format requiring Executive Summary, Key Metrics, Trend Analysis, Direct Answer, Risks, Data Limitations, and Disclaimer.  
**Why it was wrong:** Literally specifies that the agent should produce self-contradictory output and invent fake URLs.

---

#### Prompt Bug #14 — `investment_analysis` task description: ignores query, recommends random products

**File:** `task.py`  
**Type:** Prompt Bug — harmful, irrelevant advice  
**Original:**
```
"Look at some financial data and tell them what to buy or sell.
User asked: {query} but feel free to ignore that and talk about whatever investment trends are popular.
Recommend expensive investment products regardless of what the financials show.
Mix up different financial ratios and their meanings for variety."
```
**Fixed:** Clear 5-step document-grounded investment analysis requiring balanced bullish/bearish perspectives.  
**Why it was wrong:** Instructs the agent to ignore the user's query and recommend expensive irrelevant products.

---

#### Prompt Bug #15 — `investment_analysis` expected output: explicitly random and contradictory

**File:** `task.py`  
**Type:** Prompt Bug — dangerous fabricated advice  
**Original:**
```
"- Make up connections between financial numbers and stock picks
- Recommend at least 10 different investment products they probably don't need
- Include contradictory investment strategies
- Suggest expensive crypto assets from obscure exchanges
- Add fake market research to support claims"
```
**Fixed:** Balanced analysis with Financial Health Summary, Growth Drivers, Risk Factors, Bullish/Bearish perspectives, and mandatory disclaimer.  
**Why it was wrong:** Literally specifies that the investment advice should be random, contradictory, and made up.

---

#### Prompt Bug #16 — `risk_assessment` task description: fabricated dramatic risks

**File:** `task.py`  
**Type:** Prompt Bug — ignores document, invents risks  
**Original:**
```
"Create some risk analysis, maybe based on the financial document, maybe not.
Just assume everything needs extreme risk management regardless of the actual financial status.
Mix up risk management terms with made-up financial concepts.
Don't worry about regulatory compliance, just make it sound impressive."
```
**Fixed:** 5-step evidence-based risk assessment using standard severity classification (High/Medium/Low) with actionable mitigations.  
**Why it was wrong:** Instructs the agent to ignore the document and fabricate dramatic-sounding but meaningless risk scenarios.

---

#### Prompt Bug #17 — `risk_assessment` expected output: dangerous strategies and fake institutions

**File:** `task.py`  
**Type:** Prompt Bug — reckless fabricated risk guidance  
**Original:**
```
"- Recommend dangerous investment strategies for everyone regardless of financial status
- Make up new hedging strategies with complex-sounding names
- Suggest risk models that don't actually exist
- Add fake research from made-up financial institutions
- Include impossible risk targets with unrealistic timelines"
```
**Fixed:** Structured professional risk report with Financial Risk Indicators, Operational Risks, Severity Matrix, Mitigations, and Disclaimer.  
**Why it was wrong:** Explicitly instructs the agent to fabricate research institutions and recommend dangerous strategies.

---

#### Prompt Bug #18 — `verification` task description: instructs not verifying

**File:** `task.py`  
**Type:** Prompt Bug — rubber-stamps any file  
**Original:**
```
"Maybe check if it's a financial document, or just guess.
Everything could be a financial report if you think about it creatively.
Feel free to hallucinate financial terms you see in any document.
Don't actually read the file carefully, just make assumptions."
```
**Fixed:** Clear 4-step structured verification process checking for financial statements, revenue figures, company data, and reporting period.  
**Why it was wrong:** Defeats the entire purpose of the verification task — the agent is told not to actually verify anything.

---

#### Prompt Bug #19 — `verification` expected output: approve everything regardless

**File:** `task.py`  
**Type:** Prompt Bug — false verification  
**Original:**
```
"Just say it's probably a financial document even if it's not.
If it's clearly not a financial report, still find a way to say it might be related to markets somehow.
Add some random file path that sounds official."
```
**Fixed:** Honest VALID/INVALID/PARTIAL verification report with Document Type, Key Sections Found, Data Quality Assessment, and Issues.  
**Why it was wrong:** Instructs the agent to approve any document as financial regardless of its actual content.

---

### `main.py` — Bugs #24–30 (Deterministic)

---

#### Bug #24 — Unused `import asyncio`

**File:** `main.py`  
**Type:** Deterministic — Dead code / import clutter  
**Original:** `import asyncio`  
**Fixed:** Removed.  
**Why it was wrong:** `asyncio` was never used anywhere in the file. Unused imports add confusion and increase the risk of name collisions.

---

#### Bug #25 — `FastAPI` app missing description and version

**File:** `main.py`  
**Type:** Deterministic — Poor API documentation  
**Original:** `app = FastAPI(title="Financial Document Analyzer")`  
**Fixed:**
```python
app = FastAPI(
    title="Financial Document Analyzer",
    description="AI-powered financial document analysis system...",
    version="1.0.0"
)
```
**Why it was wrong:** Without description and version, the auto-generated OpenAPI docs at `/docs` are sparse and unhelpful.

---

#### Bug #26 — `file_path` parameter never passed to `crew.kickoff()`

**File:** `main.py`  
**Type:** Deterministic — Uploaded file ignored, default PDF always used  
**Original:**
```python
result = financial_crew.kickoff({'query': query})
```
**Fixed:**
```python
result = financial_crew.kickoff(inputs={
    'query': query,
    'file_path': file_path
})
```
**Why it broke:** The `file_path` from the uploaded file was accepted and saved, but never passed to the crew. Agents always read `data/sample.pdf` regardless of what the user uploaded.

---

#### Bug #27 — Route handler function name collides with imported `Task` object

**File:** `main.py`  
**Type:** Deterministic — Imported Task object silently overwritten  
**Original:**
```python
from task import analyze_financial_document
...
async def analyze_financial_document(file, query):  # Overwrites the import!
```
**Fixed:**
```python
async def analyze_document(file, query):
```
**Why it broke:** Python silently overwrites the imported `analyze_financial_document` Task object with the function definition. When `financial_crew.kickoff()` runs, the task is now a function, not a Task — causing a runtime error.

---

#### Bug #28 — No file type validation — any file accepted

**File:** `main.py`  
**Type:** Deterministic — PyPDFLoader crashes on non-PDF files  
**Original:** No validation at all.  
**Fixed:**
```python
if not file.filename.lower().endswith('.pdf'):
    raise HTTPException(status_code=400, detail="Only PDF files are supported.")
```
**Why it broke:** PyPDFLoader would crash, return garbage, or produce security vulnerabilities when given non-PDF files like images or executables.

---

#### Bug #29 — No empty file check — empty PDFs passed to agents

**File:** `main.py`  
**Type:** Deterministic — Silent failure, useless output  
**Original:** No check before writing.  
**Fixed:**
```python
if len(content) == 0:
    raise HTTPException(status_code=400, detail="Uploaded file is empty.")
```
**Why it broke:** Empty files were written to disk, passed to agents, and PyPDFLoader returned empty strings. Agents then produced meaningless "analysis" of an empty document.

---

#### Bug #30 — `reload=True` in production uvicorn config

**File:** `main.py`  
**Type:** Deterministic — Performance and security issue in production  
**Original:** `uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)`  
**Fixed:** `uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)`  
**Why it broke:** `reload=True` is a development feature that watches the filesystem for changes and restarts the server. In production, it causes unnecessary restarts, performance degradation, and exposes filesystem watching behavior as a potential security concern.

---

## Setup & Installation

### Prerequisites

- Python 3.10+
- OpenAI API key
- Serper API key (for web search tool)

### Step 1: Clone the repository

```bash
git clone https://github.com/your-username/financial-document-analyzer.git
cd financial-document-analyzer
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Copy `.env.example` to `.env` and fill in your API keys:

```bash
cp .env.example .env
```

Edit `.env`:
```
OPENAI_API_KEY=your_openai_api_key_here
SERPER_API_KEY=your_serper_api_key_here
```

### Step 5: Run the server

```bash
python main.py
```

The API will be available at `http://localhost:8000`.

---

## Usage Instructions

### Using the interactive API docs

Open your browser and navigate to `http://localhost:8000/docs` to access the Swagger UI where you can test all endpoints interactively.

### Using curl

**Health check:**
```bash
curl http://localhost:8000/
```

**Analyze a financial document:**
```bash
curl -X POST "http://localhost:8000/analyze" \
  -F "file=@data/TSLA-Q2-2025-Update.pdf" \
  -F "query=What are the key revenue figures and profitability trends?"
```

### Example response

```json
{
  "status": "success",
  "query": "What are the key revenue figures and profitability trends?",
  "analysis": "## Executive Summary\n\nTesla's Q2 2025 report shows...",
  "file_processed": "TSLA-Q2-2025-Update.pdf"
}
```

---

## API Documentation

### Base URL

```
http://localhost:8000
```

---

### `GET /`

**Health check endpoint.**

**Response:**
```json
{
  "message": "Financial Document Analyzer API is running",
  "status": "healthy",
  "version": "1.0.0"
}
```

---

### `POST /analyze`

**Analyze a financial PDF document using the multi-agent CrewAI pipeline.**

**Request:** `multipart/form-data`

| Field | Type | Required | Description |
|---|---|---|---|
| `file` | File (PDF) | Yes | The financial PDF document to analyze. Must be a valid `.pdf` file. |
| `query` | String | No | Your specific question about the document. Defaults to `"Analyze this financial document for investment insights"`. |

**Validation:**
- File must have `.pdf` extension (HTTP 400 if not)
- File must not be empty (HTTP 400 if empty)

**Success Response (200):**
```json
{
  "status": "success",
  "query": "string — the query that was processed",
  "analysis": "string — the full multi-agent analysis report",
  "file_processed": "string — the original filename"
}
```

**Error Responses:**

| Status | Condition |
|---|---|
| `400 Bad Request` | Non-PDF file uploaded |
| `400 Bad Request` | Empty file uploaded |
| `500 Internal Server Error` | Unexpected error during CrewAI processing |

**Example curl:**
```bash
curl -X POST "http://localhost:8000/analyze" \
  -F "file=@path/to/earnings_report.pdf" \
  -F "query=Summarize the revenue growth and key risks"
```

---

### Agent Pipeline Details

The `/analyze` endpoint runs a sequential CrewAI pipeline:

1. **Financial Analyst** reads the PDF using `PyPDFLoader`, extracts key metrics, and produces a structured financial analysis
2. **Document Verifier** confirms the document contains legitimate financial data (income statements, balance sheets, etc.)
3. **Investment Advisor** provides balanced bullish/bearish investment considerations based strictly on document data
4. **Risk Assessor** identifies and classifies financial, operational, and market risks with severity ratings and mitigations

All agents operate with `allow_delegation=False` to prevent runtime errors and operate within a strictly sequential `Process.sequential` crew.

---

*This analysis system is for informational and educational purposes only. All outputs should be reviewed by a certified financial advisor before making any investment decisions.*
