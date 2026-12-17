import re
import urllib.parse
from typing import Dict, Any, List

def evaluate_email_content_and_headers(raw_email_text: str, sender_email: str, extracted_urls_metadata: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyzes an email for text urgency, credential traps, sender spoofing, 
    and incorporates pre-scanned link data to build a complete Groq context payload.
    """
    email_lower = (raw_email_text or "").lower()
    sender_lower = (sender_email or "").lower()
    
    # 1. HEURISTIC WORD CHECKERS (word-boundary matched to avoid 'unlock' matching 'lock')
    urgency_indicators = ["urgent", "immediate action", "suspended", "expire", "unauthorized", "restrict", "within 24 hours", "lock"]
    credential_indicators = ["password", "credential", "login", "verify your id", "ssn", "passcode", "security phrase"]

    matched_urgency = [word for word in urgency_indicators if re.search(rf'\b{re.escape(word)}\b', email_lower)]
    matched_credentials = [word for word in credential_indicators if re.search(rf'\b{re.escape(word)}\b', email_lower)]

    # Calculate text risk baseline
    has_urgency = len(matched_urgency) > 0
    asks_for_creds = len(matched_credentials) > 0

    # 2. SENDER IDENTITY SPOOF CHECK
    # (Extract the core domain from the sender email string)
    sender_domain = sender_lower.split('@')[-1] if '@' in sender_lower else sender_lower
    sender_domain = sender_domain.strip().replace("www.", "").rstrip(">").strip()

    # Cross-verify against CSV Allowlist (supporting exact domain AND official subdomains like email.meta.com)
    is_sender_officially_legit = False
    try:
        from backend.app.main import WHITELISTED_DOMAINS
        if sender_domain in WHITELISTED_DOMAINS or any(sender_domain.endswith("." + d) for d in WHITELISTED_DOMAINS):
            is_sender_officially_legit = True
    except Exception:
        if (
            sender_domain in ("microsoft.com", "paypal.com", "meta.com")
            or sender_domain.endswith((".microsoft.com", ".paypal.com", ".meta.com"))
        ):
            is_sender_officially_legit = True

    # Detect high-risk lookalike domains (e.g., sender says "microsoft-365.com" but isn't on the safe list)
    brand_spoof_detected = False
    if not is_sender_officially_legit:
        known_brands = ["microsoft", "paypal", "chase", "apple", "netflix", "google", "amazon", "wellsfargo", "bankofamerica", "binance", "coinbase", "meta", "facebook"]
        for brand in known_brands:
            if brand in sender_domain:
                brand_spoof_detected = True # Brand keyword matches, but it failed the trusted CSV allowlist validation

    # 3. CONSTRUCT ULTIMATE TELEMETRY STRUCTURE FOR GROQ AI
    telemetry_payload = {
        "text_analysis": {
            "has_urgency_phrases": has_urgency,
            "matched_urgency_words": matched_urgency,
            "solicits_credentials": asks_for_creds,
            "matched_credential_words": matched_credentials
        },
        "sender_verification": {
            "sender_address": sender_email,
            "domain": sender_domain,
            "is_whitelisted": is_sender_officially_legit,
            "brand_spoofing_anomaly": brand_spoof_detected
        },
        "embedded_links_scanned": extracted_urls_metadata
    }
    
    return telemetry_payload
