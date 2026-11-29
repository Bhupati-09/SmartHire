
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.encoders import jsonable_encoder
import json
import os

from src.predict import predict_candidate
from src.document_parser import extract_text


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="SmartHire API",
    description="AI-powered Resume and Job Description Matching API",
    version="1.0.0"
)

MAX_UPLOAD_BYTES = 5 * 1024 * 1024
FRONTEND_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "FRONTEND_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# REQUEST MODEL
# --------------------------------------------------

class TextAnalysisRequest(BaseModel):
    resume_text: str
    job_description: str


# --------------------------------------------------
# HELPER: RUN PREDICTION
# --------------------------------------------------

def analyze_candidate(resume_text, job_description):

    if not resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Resume text cannot be empty."
        )

    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty."
        )

    try:
        result = predict_candidate(
            resume_text,
            job_description
        )

        # Convert the requirements DataFrame into JSON records.
        requirements = result.get("requirements")

        if hasattr(requirements, "to_json"):
            result["requirements"] = json.loads(
                requirements.to_json(orient="records")
            )

        # Convert NumPy values, if any, into JSON-compatible values.
        result = jsonable_encoder(result)

        return result

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(error)}"
        )


# --------------------------------------------------
# ROOT ENDPOINT
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to SmartHire API",
        "status": "running",
        "version": "1.0.0"
    }


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "SmartHire Backend"
    }


# --------------------------------------------------
# ANALYZE TEXT ENDPOINT
# --------------------------------------------------

@app.post("/analyze-text")
def analyze_text(request: TextAnalysisRequest):

    return analyze_candidate(
        request.resume_text,
        request.job_description
    )


# --------------------------------------------------
# ANALYZE UPLOADED DOCUMENTS ENDPOINT
# --------------------------------------------------

@app.post("/analyze")
async def analyze_files(
    resume: UploadFile = File(...),
    job_description: UploadFile = File(...)
):

    allowed_extensions = {".pdf", ".docx", ".txt"}

    resume_name = resume.filename or ""
    jd_name = job_description.filename or ""

    if not any(resume_name.lower().endswith(ext) for ext in allowed_extensions):
        raise HTTPException(
            status_code=400,
            detail="Resume must be PDF, DOCX or TXT."
        )

    if not any(jd_name.lower().endswith(ext) for ext in allowed_extensions):
        raise HTTPException(
            status_code=400,
            detail="Job description must be PDF, DOCX or TXT."
        )

    try:
        resume_bytes = await resume.read(MAX_UPLOAD_BYTES + 1)
        jd_bytes = await job_description.read(MAX_UPLOAD_BYTES + 1)

        if len(resume_bytes) > MAX_UPLOAD_BYTES:
            raise HTTPException(
                status_code=413,
                detail="Resume file must be 5 MB or smaller.",
            )

        if len(jd_bytes) > MAX_UPLOAD_BYTES:
            raise HTTPException(
                status_code=413,
                detail="Job description file must be 5 MB or smaller.",
            )

        resume_text = extract_text(
            resume_name,
            resume_bytes
        )

        jd_text = extract_text(
            jd_name,
            jd_bytes
        )

        return analyze_candidate(
            resume_text,
            jd_text
        )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"Document processing failed: {str(error)}"
        )

