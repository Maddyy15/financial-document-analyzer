# ============================================================
# DETERMINISTIC BUG FIX #24:
# Original: import asyncio
# asyncio was imported but never used anywhere in the file
# Unused imports add clutter and confusion → removed
# ============================================================
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
import os
import uuid

from crewai import Crew, Process
from agents import financial_analyst
from task import analyze_financial_document

# ============================================================
# DETERMINISTIC BUG FIX #25:
# Original: app = FastAPI(title="Financial Document Analyzer")
# No description or version provided → poor API documentation
# Fix: Added description and version for proper API docs
# ============================================================
app = FastAPI(
    title="Financial Document Analyzer",
    description=(
        "AI-powered financial document analysis system using CrewAI agents. "
        "Upload any financial PDF and receive structured investment insights, "
        "risk assessments, and data-driven analysis."
    ),
    version="1.0.0"
)


# ============================================================
# DETERMINISTIC BUG FIX #26:
# Original: result = financial_crew.kickoff({'query': query})
# file_path is accepted as a parameter but NEVER passed to kickoff
# → agents always read the default 'data/sample.pdf' regardless of what was uploaded
# Fix: Pass both query AND file_path in inputs dict using keyword argument
# ============================================================
def run_crew(query: str, file_path: str = "data/sample.pdf"):
    """Run the CrewAI crew to analyze the uploaded financial document."""
    financial_crew = Crew(
        agents=[financial_analyst],
        tasks=[analyze_financial_document],
        process=Process.sequential,
        verbose=True
    )

    result = financial_crew.kickoff(inputs={
        'query': query,
        'file_path': file_path
    })
    return result


@app.get("/")
async def root():
    """Health check endpoint — confirms API is running."""
    return {
        "message": "Financial Document Analyzer API is running",
        "status": "healthy",
        "version": "1.0.0"
    }


# ============================================================
# DETERMINISTIC BUG FIX #27:
# Original: async def analyze_financial_document(...)
# Function name 'analyze_financial_document' is IDENTICAL to the imported Task object
# Python silently overwrites the imported Task with this function
# → financial_crew.kickoff() fails because the task no longer exists as a Task object
# Fix: Rename route handler to 'analyze_document'
# ============================================================
@app.post("/analyze")
async def analyze_document(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights")
):
    """
    Upload and analyze a financial PDF document.

    - **file**: A PDF financial document (earnings report, balance sheet, etc.)
    - **query**: Your specific question or analysis request about the document
    """

    # ============================================================
    # DETERMINISTIC BUG FIX #28:
    # Original: No file type validation at all
    # Any file (images, text files, executables) could be uploaded
    # → PyPDFLoader would crash or return garbage for non-PDF files
    # Fix: Validate .pdf extension before processing
    # ============================================================
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Only PDF files are supported."
        )

    file_id = str(uuid.uuid4())
    file_path = f"data/financial_document_{file_id}.pdf"

    try:
        os.makedirs("data", exist_ok=True)
        os.makedirs("outputs", exist_ok=True)

        with open(file_path, "wb") as f:
            content = await file.read()

            # ============================================================
            # DETERMINISTIC BUG FIX #29:
            # Original: No empty file check
            # Empty PDF uploads were written to disk and passed to agents
            # → PyPDFLoader returns empty string, agents produce useless output
            # Fix: Check file size before writing, return 400 immediately
            # ============================================================
            if len(content) == 0:
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded file is empty. Please upload a valid PDF document."
                )
            f.write(content)

        # Sanitize and default the query if empty
        if not query or not query.strip():
            query = "Analyze this financial document for investment insights"

        # Run CrewAI analysis
        response = run_crew(query=query.strip(), file_path=file_path)

        return {
            "status": "success",
            "query": query.strip(),
            "analysis": str(response),
            "file_processed": file.filename
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing financial document: {str(e)}"
        )

    finally:
        # Always clean up the uploaded file after processing
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception:
                pass


if __name__ == "__main__":
    import uvicorn
    # ============================================================
    # DETERMINISTIC BUG FIX #30:
    # Original: uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
    # reload=True is a development-only feature — it watches for file changes
    # In production: causes unnecessary restarts, performance overhead,
    # and potential security issues with file system watching
    # Fix: reload=False for production deployment
    # ============================================================
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)
