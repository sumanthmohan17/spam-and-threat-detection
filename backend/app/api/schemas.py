from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class UrlAnalysisRequest(BaseModel):
    url: str = Field(..., json_schema_extra={"example": "https://verify-account-paypal.com/login"})
    page_text: Optional[str] = Field(default="", json_schema_extra={"example": "Urgent: Verify your PayPal account immediately."})
    phash_hex: Optional[str] = Field(default=None, json_schema_extra={"example": "8f0f0f0f0f0f0f0f"})

class EmailAnalysisRequest(BaseModel):
    raw_email: str = Field(
        ...,
        json_schema_extra={"example": "From: security@paypal-alerts.net\nSubject: Account Suspended\n\nPlease verify your login immediately at http://192.168.1.1/login.php"}
    )


class UrlAnalysisResponse(BaseModel):
    success: bool = Field(default=True, description="API execution status")
    data: Optional[Dict[str, Any]] = Field(default=None, description="Optional nested payload container")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    trace: Optional[str] = Field(default=None, description="Diagnostic trace if failed")
    url: str
    verdict: str
    confidence_score: float
    url_features: Dict[str, Any]
    visual_match: Dict[str, Any]
    threat_intel: Dict[str, Any]
    domain_age: Optional[Dict[str, Any]] = Field(default=None, description="Domain age metrics and NRD evaluation")
    ssl_cert: Optional[Dict[str, Any]] = Field(default=None, description="SSL/TLS certificate metadata and age analysis")
    page_text_signals: Optional[Dict[str, Any]] = Field(default=None, description="Page text heuristic risk score and matched high-urgency keywords")
    phishtank: Optional[Dict[str, Any]] = Field(default=None, description="PhishTank community blocklist verification")
    explanation: Dict[str, Any]

class EmailAnalysisResponse(BaseModel):
    success: bool = Field(default=True, description="API execution status")
    data: Optional[Dict[str, Any]] = Field(default=None, description="Optional nested payload container")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    trace: Optional[str] = Field(default=None, description="Diagnostic trace if failed")
    email_category: str
    confidence_score: float
    parsed_headers: Dict[str, Any]
    urgency_score: float
    embedded_urls_scanned: int
    url_analysis_results: List[UrlAnalysisResponse]
    explanation: Dict[str, Any]
    classification_vectors: Optional[List[Dict[str, Any]]] = None
    email_telemetry: Optional[Dict[str, Any]] = None
    nb_predicted_category: Optional[str] = None
    xgb_predicted_category: Optional[str] = None
    probabilities: Optional[Dict[str, float]] = None
    ensemble_method: Optional[str] = None
    primary_text_verdict: Optional[str] = Field(default="LEGITIMATE SAFE", description="Primary message-body validation verdict: SPAM, PROMOTIONAL, or LEGITIMATE SAFE")
    urgency_and_panic_metric: Optional[Dict[str, Any]] = Field(default=None, description="Word repetition density and high-pressure panic coercion metric")
    has_malicious_link: bool = Field(default=False, description="Whether downstream phishing engines flagged any embedded link")
    downstream_link_badge: Optional[str] = Field(default=None, description="Downstream link verification status badge")
    link_mismatch_matrix: Optional[Dict[str, Any]] = Field(default=None, description="Link-to-Text Anchor Mismatch Matrix evaluating visible brand text vs hidden href targets")
    has_deceptive_link: bool = Field(default=False, description="Whether any link exhibits a deceptive anchor mismatch anomaly")

class BrandVaultEntry(BaseModel):
    brand_name: str
    hash_hex: str
    description: str
    threshold: int
    category: Optional[str] = "Technology & Cloud"
    official_domains: Optional[List[str]] = Field(default_factory=list)

class HealthResponse(BaseModel):
    success: bool = Field(default=True, description="API execution status")
    data: Optional[Dict[str, Any]] = Field(default=None, description="Optional nested payload container")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    trace: Optional[str] = Field(default=None, description="Diagnostic trace if failed")
    status: str
    app_name: str
    environment: str
    version: str

class PhashComputeResponse(BaseModel):
    success: bool = Field(default=True, description="API execution status")
    data: Optional[Dict[str, Any]] = Field(default=None, description="Optional nested payload container")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    trace: Optional[str] = Field(default=None, description="Diagnostic trace if failed")
    phash_hex: Optional[str]
    filename: str
    visual_match: Dict[str, Any]

class UnifiedApiResponse(BaseModel):
    success: bool = True
    data: Optional[Any] = None
    error: Optional[str] = None
    detail: Optional[str] = None
    trace: Optional[str] = None
    status_code: int = 200

# ==========================================
# 2FA / OTP Authentication Schemas
# ==========================================

class OtpSendRequest(BaseModel):
    email: str = Field(..., description="Target email to receive verification code")

class OtpSendResponse(BaseModel):
    success: bool = True
    email: str
    message: str
    expires_in_seconds: int = 300
    dispatched_via_smtp: bool = False
    delivery_channel: str = "browser_push"
    notification_otp: Optional[str] = None

class OtpVerifyRequest(BaseModel):
    email: str = Field(..., description="Target email that received code")
    otp: str = Field(..., description="6-digit verification code entered by user")

class OtpVerifyResponse(BaseModel):
    success: bool
    message: str
    auth_token: Optional[str] = None
    email: Optional[str] = None
    role: str = "Security Analyst"


# ==========================================
# Email + Password Authentication Schemas
# ==========================================

class AuthRegisterRequest(BaseModel):
    email: str = Field(..., description="User email address")
    password: str = Field(..., description="User password (min 6 characters)")
    remember_me: bool = Field(default=True, description="Extend session lifetime")

class AuthLoginRequest(BaseModel):
    email: str = Field(..., description="Registered email address")
    password: str = Field(..., description="Account password")
    remember_me: bool = Field(default=True, description="Extend session lifetime")

class AuthSessionResponse(BaseModel):
    success: bool = True
    message: str
    requires_verification: bool = False
    auth_token: Optional[str] = None
    email: Optional[str] = None
    role: str = "Security Analyst"
    expires_in_seconds: Optional[int] = None

class AuthVerifyRegistrationRequest(BaseModel):
    email: str = Field(..., description="Pending registration email address")
    code: str = Field(..., description="6-digit verification code from email")

class AuthResendVerificationRequest(BaseModel):
    email: str = Field(..., description="Pending registration email address")

class AuthUserResponse(BaseModel):
    success: bool = True
    authenticated: bool
    user_id: Optional[int] = None
    email: Optional[str] = None
    role: str = "Security Analyst"
    created_at: Optional[float] = None
    session_expires_at: Optional[float] = None

class AuthLogoutResponse(BaseModel):
    success: bool = True
    message: str

