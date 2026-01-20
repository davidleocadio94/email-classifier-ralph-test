"""
FastAPI Web Layer for Email Classifier

Exposes the email classification functionality via REST API.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, ValidationError
from openai import OpenAI

from src.main import EmailClassification, classify_email

# Create FastAPI app instance
app = FastAPI(
    title="Email Classifier API",
    description="AI-powered email classification via REST API",
    version="1.0.0"
)

# Configure CORS - allow all origins for demo
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files directory
app.mount("/static", StaticFiles(directory="src/static"), name="static")


class ClassifyRequest(BaseModel):
    """Request model for email classification."""
    email_text: str = Field(..., min_length=1, max_length=5000, description="Email text to classify")


@app.get("/", include_in_schema=False)
async def read_root():
    """Serve the HTML frontend."""
    return FileResponse("src/static/index.html")


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post(
    "/classify",
    response_model=EmailClassification,
    tags=["Classification"],
    summary="Classify an email",
    description="Classify an email using AI to extract category, priority, sentiment, and action items"
)
async def classify_email_endpoint(request: ClassifyRequest):
    """
    Classify an email based on the provided text.

    - **email_text**: The email content to classify

    Returns structured classification with category, priority, sentiment, summary, and action items.
    """
    try:
        # Create OpenAI client (reads OPENAI_API_KEY from environment)
        client = OpenAI()

        # Classify email using existing logic
        classification = classify_email(client, request.email_text)

        return classification

    except ValidationError as e:
        raise HTTPException(status_code=422, detail=f"Validation error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")
