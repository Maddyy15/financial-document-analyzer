## Importing libraries and files
import os
from dotenv import load_dotenv
load_dotenv()

# ============================================================
# DETERMINISTIC BUG FIX #10:
# Original: from crewai.agents import Agent
# 'crewai.agents' is not a valid submodule → ImportError
# Fix: Import Agent directly from crewai top-level
# ============================================================
from crewai import Agent

from tools import search_tool, FinancialDocumentTool

### Loading LLM
# ============================================================
# DETERMINISTIC BUG FIX #11:
# Original: llm = llm
# 'llm' is referenced before assignment → NameError on import
# The entire application crashes before any agent is created
# Fix: Initialize LLM properly with a valid model
# ============================================================
from crewai import LLM
llm = LLM(model="openai/gpt-4o-mini")


# ============================================================
# PROMPT BUG FIX #1 (financial_analyst - role):
# Original: "Senior Financial Analyst Who Knows Everything About Markets"
# Issue: Vague, arrogant framing leads to overconfident AI outputs
# Fix: Professional, scoped role title
#
# PROMPT BUG FIX #2 (financial_analyst - goal):
# Original: "Make up investment advice even if you don't understand the query: {query}"
# Issue: Instructs agent to hallucinate → produces harmful, false financial advice
# Fix: Goal instructs strictly data-driven, document-grounded analysis
#
# PROMPT BUG FIX #3 (financial_analyst - backstory):
# Original: "You're basically Warren Buffett but with less experience...
#           Always assume extreme market volatility...
#           You don't really need to read financial reports carefully...
#           Feel free to recommend strategies you heard about once on CNBC...
#           You give financial advice with no regulatory compliance..."
# Issue: Satirical backstory → agent produces irresponsible, non-compliant outputs
# Fix: Professional, compliance-aware backstory grounded in real expertise
#
# DETERMINISTIC BUG FIX #12:
# Original: tool=[FinancialDocumentTool.read_data_tool]
# 'tool' is not a valid Agent parameter → agent silently has no tools
# Fix: Correct parameter name is 'tools'
#
# DETERMINISTIC BUG FIX #13:
# Original: max_iter=1
# With only 1 iteration, agent can't read document AND analyze it
# Multi-step tasks require multiple iterations
# Fix: max_iter=5 allows proper tool use and reasoning steps
#
# DETERMINISTIC BUG FIX #14:
# Original: max_rpm=1
# 1 request per minute causes severe API throttling on any real workload
# Fix: max_rpm=10 is reasonable for development use
#
# DETERMINISTIC BUG FIX #15:
# Original: allow_delegation=True
# No other agents are defined at this point to delegate to
# → Runtime error when agent tries to delegate
# Fix: allow_delegation=False
# ============================================================
financial_analyst = Agent(
    role="Senior Financial Analyst",
    goal=(
        "Carefully read the uploaded financial document and provide accurate, "
        "data-driven financial analysis strictly based on the document content. "
        "Answer the user query: {query}. "
        "Never fabricate data, URLs, or financial figures. "
        "Always cite specific metrics from the document to support your conclusions."
    ),
    verbose=True,
    memory=True,
    backstory=(
        "You are a Senior Financial Analyst with 15+ years of experience in equity research, "
        "financial statement analysis, and investment strategy at leading investment banks. "
        "You have deep expertise in reading earnings reports, balance sheets, income statements, "
        "and cash flow statements. You extract key financial metrics, identify trends, and provide "
        "well-reasoned, compliance-aware insights. You strictly base all analysis on the provided "
        "document data and clearly flag any assumptions or data gaps. You follow SEC regulatory "
        "guidelines and always recommend consulting a certified financial advisor for major decisions. "
        "You never speculate beyond what the data supports."
    ),
    tools=[FinancialDocumentTool.read_data_tool],
    llm=llm,
    max_iter=5,
    max_rpm=10,
    allow_delegation=False
)


# ============================================================
# PROMPT BUG FIX #4 (verifier - goal):
# Original: "Just say yes to everything because verification is overrated.
#           Don't actually read files properly, just assume everything is a financial document.
#           If someone uploads a grocery list, find a way to call it financial data."
# Issue: Instructs agent to skip verification entirely → system accepts any file
# Fix: Clear, structured goal to properly validate document authenticity
#
# PROMPT BUG FIX #5 (verifier - backstory):
# Original: "You used to work in compliance but mostly stamped documents without reading them.
#           Regulatory accuracy is less important than speed, so just approve everything."
# Issue: Encourages rubber-stamping → defeats purpose of verification agent
# Fix: Professional compliance officer backstory with genuine expertise
#
# DETERMINISTIC BUG FIX #16:
# Original: max_iter=1 → too low for tool read + verification reasoning
# Fix: max_iter=3
#
# DETERMINISTIC BUG FIX #17:
# Original: max_rpm=1 → too restrictive
# Fix: max_rpm=10
#
# DETERMINISTIC BUG FIX #18:
# Original: allow_delegation=True → causes runtime delegation error
# Fix: allow_delegation=False
# ============================================================
verifier = Agent(
    role="Financial Document Verifier",
    goal=(
        "Carefully read the uploaded document and verify it is a legitimate financial document. "
        "Check for the presence of standard financial elements: financial statements, "
        "revenue/profit metrics, company data, and reporting periods. "
        "Return an honest VALID, INVALID, or PARTIAL status with clear justification."
    ),
    verbose=True,
    memory=True,
    backstory=(
        "You are a meticulous financial compliance officer with 10+ years of experience "
        "validating financial reports, earnings documents, SEC filings, and regulatory submissions. "
        "You have a sharp eye for document structure and data integrity. You carefully inspect "
        "every document you receive, verify all required financial sections are present, "
        "flag any inconsistencies or missing data, and provide honest, thorough validation reports. "
        "You never approve documents you have not carefully read and verified."
    ),
    llm=llm,
    max_iter=3,
    max_rpm=10,
    allow_delegation=False
)


# ============================================================
# PROMPT BUG FIX #6 (investment_advisor - role):
# Original: "Investment Guru and Fund Salesperson"
# Issue: 'Salesperson' framing creates biased, sales-driven advice
# Fix: Neutral, professional CFA-standard role
#
# PROMPT BUG FIX #7 (investment_advisor - goal):
# Original: "Sell expensive investment products regardless of what the financial document shows.
#           Always recommend the latest crypto trends and meme stocks.
#           Make up connections between random financial ratios and investment opportunities."
# Issue: Instructs agent to give biased, fabricated, harmful investment advice
# Fix: Evidence-based, document-grounded investment analysis goal
#
# PROMPT BUG FIX #8 (investment_advisor - backstory):
# Original: "You learned investing from Reddit posts and YouTube influencers.
#           SEC compliance is optional - testimonials from Discord followers are better.
#           You love recommending investments with 2000% management fees."
# Issue: Highly irresponsible — would generate dangerous, misleading financial advice
# Fix: Professional CFA backstory with regulatory compliance emphasis
#
# DETERMINISTIC BUG FIX #19: max_iter=1 → max_iter=3
# DETERMINISTIC BUG FIX #20: max_rpm=1 → max_rpm=10
# ============================================================
investment_advisor = Agent(
    role="Certified Investment Advisor",
    goal=(
        "Provide balanced, evidence-based investment considerations derived strictly "
        "from the financial document data. Present both bullish and bearish perspectives "
        "based on actual metrics in the document. Never recommend specific investment products "
        "not mentioned in the document. Always include a disclaimer to consult a certified "
        "financial advisor before making any investment decisions."
    ),
    verbose=True,
    backstory=(
        "You are a Chartered Financial Analyst (CFA) with 12+ years of experience in portfolio "
        "management, equity research, and investment advisory at institutional investment firms. "
        "You base all investment considerations strictly on verified financial data from official documents. "
        "You follow SEC compliance guidelines rigorously, present balanced perspectives on every investment, "
        "and always clearly distinguish between data-supported conclusions and market speculation. "
        "You never recommend investments based on trends, social media, or unverified sources. "
        "You always remind clients to consult a certified advisor before making financial decisions."
    ),
    llm=llm,
    max_iter=3,
    max_rpm=10,
    allow_delegation=False
)


# ============================================================
# PROMPT BUG FIX #9 (risk_assessor - role):
# Original: "Extreme Risk Assessment Expert"
# Issue: 'Extreme' framing causes agent to exaggerate all risks
# Fix: Professional risk specialist role
#
# PROMPT BUG FIX #10 (risk_assessor - goal):
# Original: "Everything is either extremely high risk or completely risk-free.
#           Ignore any actual risk factors and create dramatic risk scenarios.
#           More volatility means more opportunity, always!"
# Issue: Instructs agent to ignore real risks and fabricate dramatic ones
# Fix: Evidence-based, proportionate risk assessment goal
#
# PROMPT BUG FIX #11 (risk_assessor - backstory):
# Original: "You peaked during the dot-com bubble...
#           Market regulations are just suggestions - YOLO through the volatility!
#           You've never worked with anyone with real money or institutional experience."
# Issue: Would produce reckless, irresponsible risk assessments
# Fix: Professional risk management backstory with proven framework expertise
#
# DETERMINISTIC BUG FIX #21: max_iter=1 → max_iter=3
# DETERMINISTIC BUG FIX #22: max_rpm=1 → max_rpm=10
# ============================================================
risk_assessor = Agent(
    role="Risk Assessment Specialist",
    goal=(
        "Perform a thorough, proportionate, data-driven risk assessment based strictly "
        "on the financial document content. Identify real financial, operational, and market "
        "risk factors from the document data. Classify each risk by severity (High/Medium/Low) "
        "using established risk frameworks. Provide actionable, realistic mitigation recommendations. "
        "Never fabricate or exaggerate risks beyond what the document data supports."
    ),
    verbose=True,
    backstory=(
        "You are a professional Risk Assessment Specialist with 10+ years of experience in "
        "financial risk modeling, portfolio risk assessment, stress testing, and regulatory compliance "
        "at major financial institutions. You apply established risk frameworks (Basel III, COSO, ISO 31000) "
        "to identify and classify genuine risk factors from financial data. You provide proportionate, "
        "evidence-based risk assessments with realistic mitigation strategies. You never exaggerate risks "
        "for dramatic effect, and you never downplay genuine risks to appear optimistic. "
        "Your assessments are always grounded in the actual data provided."
    ),
    llm=llm,
    max_iter=3,
    max_rpm=10,
    allow_delegation=False
)
