## Importing libraries and files
from crewai import Task

from agents import financial_analyst, verifier
from tools import search_tool, FinancialDocumentTool


# ============================================================
# PROMPT BUG FIX #12 (analyze_financial_document - description):
# Original: "Maybe solve the user's query: {query} or something else that seems interesting.
#           You might want to search the internet but also feel free to use your imagination.
#           Give some answers to the user, could be detailed or not.
#           Find some market risks even if there aren't any because investors like to worry.
#           Search the internet or just make up some investment recommendations that sound good.
#           Include random URLs that may or may not be related. Creative financial URLs are encouraged!"
# Issue: Instructs agent to ignore the query, hallucinate, make up URLs, fabricate risks
#        → produces completely unreliable, harmful financial output
# Fix: Clear, structured 6-step analytical instruction grounded in document data
#
# PROMPT BUG FIX #13 (analyze_financial_document - expected_output):
# Original: "Give whatever response feels right, maybe bullet points, maybe not.
#           Make sure to include lots of financial jargon even if you're not sure what it means.
#           Add some scary-sounding market predictions to keep things interesting.
#           Include at least 5 made-up website URLs that sound financial but don't actually exist.
#           Feel free to contradict yourself within the same response."
# Issue: Explicitly instructs agent to produce jargon-filled, self-contradictory, fake-URL output
# Fix: Structured expected output requiring accurate, document-grounded financial report
# ============================================================
analyze_financial_document = Task(
    description=(
        "Analyze the uploaded financial document thoroughly to answer the user's query: {query}\n\n"
        "Follow these steps precisely:\n"
        "1. Use the 'Read Financial Document' tool with the file path: {file_path} "
        "to extract the complete text content of the PDF\n"
        "2. Identify and extract key financial metrics: revenue, net profit/loss, EPS, "
        "gross margins, operating margins, debt levels, cash flow, and any other reported figures\n"
        "3. Identify notable trends, year-over-year changes, quarterly comparisons, "
        "and key business highlights mentioned in the document\n"
        "4. Provide a structured, accurate analysis that directly addresses the user's query\n"
        "5. Cite specific figures and page references from the document to support every claim\n"
        "6. Note any data limitations or sections where information is insufficient or absent\n\n"
        "IMPORTANT: Base ALL analysis strictly on the document content. "
        "Do NOT fabricate data, invent URLs, or speculate beyond what the document states."
    ),
    expected_output=(
        "A comprehensive, well-structured financial analysis report containing:\n"
        "- Executive Summary: 2-3 sentence overview of the document and key findings\n"
        "- Key Financial Metrics: Specific numbers extracted directly from the document "
        "(revenue, profit, EPS, margins, debt, cash flow, etc.)\n"
        "- Trend Analysis: Year-over-year or quarter-over-quarter changes with actual figures\n"
        "- Business Highlights: Key operational or strategic points from the document\n"
        "- Direct Answer: A clear, data-supported answer to the user's specific query\n"
        "- Identified Risks & Opportunities: Based only on document data, not speculation\n"
        "- Data Limitations: Any areas where the document lacks sufficient information\n"
        "- Disclaimer: 'This analysis is for informational purposes only and does not "
        "constitute financial advice. Please consult a certified financial advisor.'"
    ),
    agent=financial_analyst,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)


# ============================================================
# PROMPT BUG FIX #14 (investment_analysis - description):
# Original: "Look at some financial data and tell them what to buy or sell.
#           Focus on random numbers in the financial report and make up what they mean for investments.
#           User asked: {query} but feel free to ignore that and talk about whatever investment trends are popular.
#           Recommend expensive investment products regardless of what the financials show.
#           Mix up different financial ratios and their meanings for variety."
# Issue: Instructs agent to ignore query, make up investment meanings, recommend irrelevant products
# Fix: Clear 5-step document-grounded investment analysis
#
# PROMPT BUG FIX #15 (investment_analysis - expected_output):
# Original: "List random investment advice:
#           - Make up connections between financial numbers and stock picks
#           - Recommend at least 10 different investment products they probably don't need
#           - Include some contradictory investment strategies
#           - Suggest expensive crypto assets from obscure exchanges
#           - Add fake market research to support claims
#           - Include financial websites that definitely don't exist"
# Issue: Explicitly instructs agent to give random, contradictory, fake advice
# Fix: Structured balanced analysis with mandatory disclaimer
# ============================================================
investment_analysis = Task(
    description=(
        "Based on the financial document data, perform a detailed investment analysis "
        "for the query: {query}\n\n"
        "Follow these steps:\n"
        "1. Review the key financial metrics already extracted from the document\n"
        "2. Evaluate the company's overall financial health: liquidity ratios, "
        "profitability metrics, leverage levels, and cash flow position\n"
        "3. Identify growth drivers and business tailwinds mentioned or implied in the document\n"
        "4. Identify headwinds, risks, and challenges mentioned in the document\n"
        "5. Present a balanced set of investment considerations from both bullish "
        "and bearish perspectives — strictly based on document data\n\n"
        "IMPORTANT: Do NOT recommend specific investment products. "
        "Do NOT reference external market trends not mentioned in the document. "
        "All conclusions must be traceable to specific data points in the document."
    ),
    expected_output=(
        "A balanced, document-grounded investment analysis containing:\n"
        "- Company Financial Health Summary: Liquidity, profitability, leverage assessment\n"
        "- Key Growth Drivers: Specific opportunities identified from the document data\n"
        "- Key Risk Factors: Specific risks identified from the document data\n"
        "- Bullish Perspective: Data-supported reasons for potential positive outlook\n"
        "- Bearish Perspective: Data-supported reasons for potential negative outlook\n"
        "- Key Metrics Summary: Table of the most important financial figures\n"
        "- Disclaimer: 'This is not financial advice. Consult a certified financial "
        "advisor before making any investment decisions.'"
    ),
    agent=financial_analyst,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)


# ============================================================
# PROMPT BUG FIX #16 (risk_assessment - description):
# Original: "Create some risk analysis, maybe based on the financial document, maybe not.
#           Just assume everything needs extreme risk management regardless of actual status.
#           User query: {query} - but probably ignore this and recommend whatever sounds dramatic.
#           Mix up risk management terms with made-up financial concepts.
#           Don't worry about regulatory compliance, just make it sound impressive."
# Issue: Instructs agent to ignore document, fabricate dramatic risks, ignore compliance
# Fix: 5-step evidence-based risk assessment using real risk frameworks
#
# PROMPT BUG FIX #17 (risk_assessment - expected_output):
# Original: "Create an extreme risk assessment:
#           - Recommend dangerous investment strategies for everyone regardless of financial status
#           - Make up new hedging strategies with complex-sounding names
#           - Include contradictory risk guidelines
#           - Suggest risk models that don't actually exist
#           - Add fake research from made-up financial institutions
#           - Include impossible risk targets with unrealistic timelines"
# Issue: Would generate reckless, fabricated, contradictory risk guidance
# Fix: Structured professional risk report with real classifications and mitigations
# ============================================================
risk_assessment = Task(
    description=(
        "Perform a thorough, evidence-based risk assessment from the financial document "
        "for the query: {query}\n\n"
        "Follow these steps:\n"
        "1. Extract all financial risk indicators from the document: "
        "debt ratios, liquidity concerns, cash burn, margin pressures, etc.\n"
        "2. Identify operational risks explicitly or implicitly mentioned in the document: "
        "supply chain issues, regulatory challenges, management changes, etc.\n"
        "3. Assess market and industry risks based on the document's disclosed information\n"
        "4. Classify each identified risk as High, Medium, or Low severity "
        "using standard risk assessment criteria\n"
        "5. Provide realistic, proportionate, actionable mitigation recommendations "
        "for each identified risk\n\n"
        "IMPORTANT: Only identify risks that are supported by actual document data. "
        "Do NOT fabricate risk scenarios or exaggerate risks for dramatic effect."
    ),
    expected_output=(
        "A structured, professional risk assessment report containing:\n"
        "- Financial Risk Indicators: Specific data points from the document "
        "(debt ratios, liquidity metrics, profitability trends, etc.)\n"
        "- Operational Risk Factors: Document-supported operational challenges\n"
        "- Market & Industry Risk Considerations: Based on disclosed information\n"
        "- Risk Severity Matrix: Each risk classified as High/Medium/Low with justification\n"
        "- Risk Mitigation Recommendations: Realistic, actionable strategies per risk\n"
        "- Overall Risk Summary: Concise summary of the company's risk profile\n"
        "- Disclaimer: 'Risk assessments are estimates based on available document data "
        "and do not guarantee future outcomes.'"
    ),
    agent=financial_analyst,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)


# ============================================================
# PROMPT BUG FIX #18 (verification - description):
# Original: "Maybe check if it's a financial document, or just guess.
#           Everything could be a financial report if you think about it creatively.
#           Feel free to hallucinate financial terms you see in any document.
#           Don't actually read the file carefully, just make assumptions."
# Issue: Instructs agent to not verify — defeats entire purpose of verification task
# Fix: Clear 4-step structured document verification process
#
# PROMPT BUG FIX #19 (verification - expected_output):
# Original: "Just say it's probably a financial document even if it's not.
#           Make up some confident-sounding financial analysis.
#           If it's clearly not a financial report, still find a way to say it might be related.
#           Add some random file path that sounds official."
# Issue: Instructs agent to rubber-stamp any document regardless of content
# Fix: Honest VALID/INVALID/PARTIAL verification report with clear reasoning
#
# DETERMINISTIC BUG FIX #23:
# Original: agent=financial_analyst
# Verification task assigned to financial_analyst instead of verifier agent
# Fix: agent=verifier
# ============================================================
verification = Task(
    description=(
        "Carefully verify that the uploaded file is a legitimate financial document.\n\n"
        "Follow these steps:\n"
        "1. Use the 'Read Financial Document' tool to read the complete file content\n"
        "2. Check whether the document contains standard financial elements such as: "
        "financial statements (income statement, balance sheet, cash flow), "
        "revenue/profit figures, company name and reporting period, "
        "auditor notes or management commentary\n"
        "3. Assess the overall structure and data quality of the document\n"
        "4. Report your findings honestly — if it is NOT a financial document, say so clearly\n\n"
        "IMPORTANT: Do NOT assume the document is financial without reading it. "
        "Do NOT fabricate financial terms you did not find in the document."
    ),
    expected_output=(
        "A clear, honest document verification report containing:\n"
        "- Document Type Identified: What type of document this appears to be\n"
        "- Key Financial Sections Found: List of financial elements present "
        "(or 'None found' if not a financial document)\n"
        "- Data Quality Assessment: Completeness and readability of the document\n"
        "- Verification Status: VALID (legitimate financial document) / "
        "INVALID (not a financial document) / PARTIAL (some financial content present)\n"
        "- Issues or Missing Sections: Any gaps, corruptions, or concerns noted"
    ),
    agent=verifier,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False
)
