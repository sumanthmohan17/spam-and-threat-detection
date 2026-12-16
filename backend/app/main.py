import traceback
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.middleware.cors import CORSMiddleware
import csv
from pathlib import Path
from backend.app.config import settings
from backend.app.api.endpoints import router as api_router

# ====================================================================
# Legitimate Domains CSV Allowlist
# ====================================================================
CSV_PATH = Path(__file__).resolve().parent / "data" / "legitimate_domains.csv"
WHITELISTED_DOMAINS = set()
if CSV_PATH.exists():
    try:
        with open(CSV_PATH, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                d = row.get("domain", "").strip().lower()
                if d:
                    WHITELISTED_DOMAINS.add(d)
    except Exception as e:
        print(f"Warning: Could not parse legitimate_domains.csv: {e}")

# Fallback defaults if CSV is not found
if not WHITELISTED_DOMAINS:
    WHITELISTED_DOMAINS = {
        "paypal.com", "paypal.me", "microsoft.com", "office.com", "outlook.com",
        "google.com", "gmail.com", "apple.com", "icloud.com", "amazon.com",
        "amazon.in", "netflix.com", "chase.com", "wellsfargo.com", "github.com",
        "stripe.com", "ebay.com", "spotify.com", "dhl.com", "fedex.com", "ups.com"
    }

app = FastAPI(
    title=settings.APP_NAME,
    description="Unified Phishing and Email Spam Detection System API with Multi-Signal Vision, Ensemble ML, and Groq LLM Explainability.",
    version="1.0.0"
)

# Global Fault-Tolerance & Exception Middleware
@app.middleware("http")
async def global_resilience_middleware(request: Request, call_next):
    try:
        response = await call_next(request)
        return response
    except Exception as exc:
        tb = traceback.format_exc()
        error_msg = f"Unhandled Gateway Error: {str(exc)}"
        print(f"[API Gateway Exception]: {error_msg}\n{tb}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "data": None,
                "error": error_msg,
                "detail": error_msg,
                "trace": tb,
                "status_code": 500
            }
        )

# Centralized Standard Error Handlers
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "data": None,
            "error": str(exc.detail),
            "detail": str(exc.detail),
            "trace": None,
            "status_code": exc.status_code
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    error_msg = f"Validation Error: {exc.errors()}"
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "data": None,
            "error": error_msg,
            "detail": error_msg,
            "trace": None,
            "status_code": 422
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    tb = traceback.format_exc()
    error_msg = f"Internal Server Error: {str(exc)}"
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "data": None,
            "error": error_msg,
            "detail": error_msg,
            "trace": tb,
            "status_code": 500
        }
    )

# CORS Middleware Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Router
app.include_router(api_router, prefix="/api")

@app.get("/")
async def root():
    return {
        "success": True,
        "data": {
            "message": "Welcome to the Unified Phishing & Email Spam Detection API Command Center",
            "health_check": "/api/health",
            "docs": "/docs"
        },
        "message": "Welcome to the Unified Phishing & Email Spam Detection API Command Center",
        "health_check": "/api/health",
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host=settings.HOST, port=settings.PORT, reload=True)
