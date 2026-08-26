from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.api.routes import upload, processing, assessment

settings = get_settings()

app = FastAPI(
    title="Handwritten Text Extractor API",
    description="AI Assessment Extraction & Answer Mapping",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router)
app.include_router(processing.router)
app.include_router(assessment.router)


@app.get("/")
def root():
    return {"status": "ok", "service": "handwritten-text-extractor-api"}


@app.get("/health")
def health():
    return {"status": "healthy"}