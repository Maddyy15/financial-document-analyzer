## Importing libraries and files
import os
from dotenv import load_dotenv
load_dotenv()

# ============================================================
# DETERMINISTIC BUG FIX #1:
# Original: from crewai_tools import tools
# 'tools' module does not exist in crewai_tools → ImportError
# ============================================================
# DETERMINISTIC BUG FIX #2:
# Original: from crewai_tools.tools.serper_dev_tool import SerperDevTool
# Overly specific internal path — breaks on version updates
# Fix: Import directly from top-level crewai_tools
# ============================================================
from crewai_tools import SerperDevTool

# ============================================================
# DETERMINISTIC BUG FIX #3:
# Original: docs = Pdf(file_path=path).load()
# 'Pdf' class was never imported anywhere → NameError at runtime
# Fix: Import PyPDFLoader from langchain_community
# ============================================================
from langchain_community.document_loaders import PyPDFLoader

from crewai.tools import tool

## Creating search tool
search_tool = SerperDevTool()

## Creating custom pdf reader tool
class FinancialDocumentTool():

    # ============================================================
    # DETERMINISTIC BUG FIX #4:
    # Original: async def read_data_tool(...)
    # CrewAI tools must be synchronous — async returns a coroutine
    # object instead of actual data, breaking agent tool-calling
    # ============================================================
    # DETERMINISTIC BUG FIX #5:
    # Original: No @tool decorator on read_data_tool
    # CrewAI requires @tool decorator to register the method
    # as a callable tool for agents
    # ============================================================
    @tool("Read Financial Document")
    def read_data_tool(path: str = 'data/sample.pdf') -> str:
        """Tool to read data from a pdf file from a given path.
        Use this tool to extract the full text content of a financial PDF document.

        Args:
            path (str): Path of the pdf file. Defaults to 'data/sample.pdf'.

        Returns:
            str: Full Financial Document file content as clean text.
        """
        try:
            loader = PyPDFLoader(file_path=path)
            docs = loader.load()

            full_report = ""
            for data in docs:
                content = data.page_content
                while "\n\n" in content:
                    content = content.replace("\n\n", "\n")
                full_report += content + "\n"

            return full_report if full_report.strip() else "No content found in the document."

        except Exception as e:
            return f"Error reading document: {str(e)}"


## Creating Investment Analysis Tool
class InvestmentTool:

    # ============================================================
    # DETERMINISTIC BUG FIX #6:
    # Original: async def analyze_investment_tool(...)
    # CrewAI tools must be synchronous — async breaks agent execution
    # ============================================================
    # DETERMINISTIC BUG FIX #7:
    # Original: No @tool decorator on analyze_investment_tool
    # CrewAI won't register or call this tool without the decorator
    # ============================================================
    @tool("Analyze Investment Data")
    def analyze_investment_tool(financial_document_data: str) -> str:
        """Cleans and preprocesses raw financial document text for investment analysis.
        Use this to prepare financial data before detailed analysis.

        Args:
            financial_document_data (str): Raw financial document text.

        Returns:
            str: Cleaned financial data ready for analysis.
        """
        processed_data = financial_document_data
        i = 0
        while i < len(processed_data):
            if processed_data[i:i+2] == "  ":
                processed_data = processed_data[:i] + processed_data[i+1:]
            else:
                i += 1
        return processed_data if processed_data.strip() else "No investment data to analyze."


## Creating Risk Assessment Tool
class RiskTool:

    # ============================================================
    # DETERMINISTIC BUG FIX #8:
    # Original: async def create_risk_assessment_tool(...)
    # CrewAI tools must be synchronous
    # ============================================================
    # DETERMINISTIC BUG FIX #9:
    # Original: No @tool decorator on create_risk_assessment_tool
    # Without @tool decorator, CrewAI agents cannot use this tool
    # ============================================================
    @tool("Create Risk Assessment")
    def create_risk_assessment_tool(financial_document_data: str) -> str:
        """Scans financial document text for risk indicators and returns a preliminary risk summary.
        Use this to identify risk factors before detailed risk analysis.

        Args:
            financial_document_data (str): Raw financial document text.

        Returns:
            str: Risk indicator summary based on document content.
        """
        if not financial_document_data or not financial_document_data.strip():
            return "No financial data provided for risk assessment."

        risk_keywords = [
            "loss", "decline", "decrease", "risk", "debt", "liability",
            "negative", "deficit", "volatility", "uncertainty", "lawsuit",
            "investigation", "default", "impairment", "write-off", "restructuring"
        ]

        found_risks = []
        lower_data = financial_document_data.lower()
        for keyword in risk_keywords:
            if keyword in lower_data:
                found_risks.append(keyword)

        if found_risks:
            return (
                f"Risk indicators found in document: {', '.join(found_risks)}.\n"
                f"These terms require detailed analysis for complete risk assessment."
            )
        return "No major risk indicators detected in document. Standard market risk applies."
