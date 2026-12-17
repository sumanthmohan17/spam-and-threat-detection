from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, File, UploadFile, Header
from fastapi.responses import JSONResponse
import base64

from backend.app.api.schemas import (
    UrlAnalysisRequest, UrlAnalysisResponse,
    EmailAnalysisRequest, EmailAnalysisResponse,
    BrandVaultEntry, HealthResponse, PhashComputeResponse,
    OtpSendRequest, OtpSendResponse, OtpVerifyRequest, OtpVerifyResponse,
    AuthRegisterRequest, AuthLoginRequest, AuthSessionResponse,
    AuthUserResponse, AuthLogoutResponse,
    AuthVerifyRegistrationRequest, AuthResendVerificationRequest
)
from backend.app.config import settings
from backend.app.modules.auth_service import (
    register_user, verify_registration, resend_registration_code,
    authenticate_user, get_user_by_token, revoke_session_token
)
from backend.app.modules.otp_service import create_and_dispatch_otp, verify_otp_code
from backend.app.modules.url_extractor import extract_url_features
from backend.app.modules.visual_hashing import (
    compute_image_phash, match_brand_visual, BRAND_VAULT
)
from backend.app.modules.email_parser import parse_email_content
from backend.app.modules.phishing_classifier import phishing_classifier
from backend.app.modules.email_classifier import email_classifier
from backend.app.modules.threat_intel import check_virustotal_url, check_google_safe_browsing, check_phishtank_async
from backend.app.modules.domain_age import check_domain_age
from backend.app.modules.ssl_tracker import inspect_ssl_certificate
from backend.app.modules.page_text_analyzer import analyze_page_text_signals
from backend.app.modules.llm_explainability import generate_threat_explanation
import asyncio

router = APIRouter()

@router.get("/health", response_model=HealthResponse)
async def get_health():
    return HealthResponse(
        status="online",
        app_name=settings.APP_NAME,
        environment=settings.APP_ENV,
        version="1.0.0"
    )

@router.post("/compute-phash", response_model=PhashComputeResponse)
async def compute_phash_from_file(file: UploadFile = File(...)):
    if not file:
        raise HTTPException(status_code=400, detail="No image file provided.")

    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="Empty file uploaded.")

    phash_hex = compute_image_phash(contents)
    if not phash_hex:
        raise HTTPException(status_code=400, detail="Could not process image file to compute perceptual hash.")

    visual_res = match_brand_visual(phash_hex)
    return PhashComputeResponse(
        phash_hex=phash_hex,
        filename=file.filename or "uploaded_image.png",
        visual_match=visual_res
    )


@router.get("/check-domain-age")
async def check_domain_age_endpoint(domain: str):
    if not domain:
        raise HTTPException(status_code=400, detail="Domain parameter cannot be empty.")
    return await check_domain_age(domain)


@router.get("/check-ssl-cert")
async def check_ssl_cert_endpoint(url: str):
    if not url:
        raise HTTPException(status_code=400, detail="URL/Domain parameter cannot be empty.")
    return await inspect_ssl_certificate(url)


@router.post("/analyze-url", response_model=UrlAnalysisResponse)
async def analyze_url(payload: UrlAnalysisRequest):
    if not payload.url:
        raise HTTPException(status_code=400, detail="URL cannot be empty.")

    # 1. Concurrently query All Threat Intel & Infrastructure Verification in parallel
    # (PhishTank blocklist, Domainee WHOIS/RDAP age, native Python SSL/TLS certificate, VirusTotal, and Google Safe Browsing)
    try:
        phishtank_res, domain_age_res, ssl_cert_res, vt_res, gsb_res = await asyncio.wait_for(
            asyncio.gather(
                check_phishtank_async(payload.url),
                check_domain_age(payload.url),
                inspect_ssl_certificate(payload.url),
                check_virustotal_url(payload.url),
                check_google_safe_browsing(payload.url),
                return_exceptions=True
            ),
            timeout=5.0
        )
        if isinstance(phishtank_res, Exception):
            phishtank_res = {"is_phishing": False, "flags": 0, "source": "Safe Intel Fallback"}
        if isinstance(domain_age_res, Exception):
            domain_age_res = {"is_nrd": False, "risk_level": "UNKNOWN", "age_in_days": None, "age_formatted": "Safe Fallback"}
        if isinstance(ssl_cert_res, Exception):
            ssl_cert_res = {"has_ssl": False, "risk_level": "UNKNOWN", "summary": "Safe Fallback"}
        if isinstance(vt_res, Exception):
            vt_res = {"status": "fallback", "total_flags": 0, "malicious_count": 0, "is_flagged": False, "message": "Threat intel safe fallback."}
        if isinstance(gsb_res, Exception):
            gsb_res = {"status": "fallback", "is_malicious": False, "threat_type": None}
    except (asyncio.TimeoutError, Exception) as net_err:
        phishtank_res = {"is_phishing": False, "flags": 0, "source": "Safe Intel Fallback"}
        domain_age_res = {"is_nrd": False, "risk_level": "UNKNOWN", "age_in_days": None, "age_formatted": "Safe Fallback"}
        ssl_cert_res = {"has_ssl": False, "risk_level": "UNKNOWN", "summary": "Safe Fallback"}
        vt_res = {"status": "fallback", "total_flags": 0, "malicious_count": 0, "is_flagged": False, "message": "Threat intel safe fallback."}
        gsb_res = {"status": "fallback", "is_malicious": False, "threat_type": None}

    # 2. Extract lexical features & analyze visible page text signals
    url_feats = extract_url_features(payload.url)
    page_text_signals_res = analyze_page_text_signals(payload.page_text)

    # 3. Compute/match visual pHash
    if payload.phash_hex:
        visual_res = match_brand_visual(payload.phash_hex, target_domain=url_feats.get("domain"))
    else:
        visual_res = {
            "computed_phash": None,
            "matched_brand": None,
            "closest_brand": None,
            "hamming_distance": 64,
            "is_impersonation_detected": False,
            "is_authentic_brand": False,
            "threshold": 12
        }

    # Fuse target brand detection from URL structural signals into visual_res if pHash isn't matched
    target_b = url_feats.get("target_brand")
    if target_b and not visual_res.get("matched_brand"):
        if url_feats.get("is_official_domain") or url_feats.get("is_high_authority"):
            visual_res["matched_brand"] = target_b.capitalize()
            visual_res["is_impersonation_detected"] = False
            visual_res["is_authentic_brand"] = True
            visual_res["impersonation_source"] = "Authentic Official Brand"
        else:
            visual_res["matched_brand"] = target_b.capitalize()
            visual_res["is_impersonation_detected"] = True
            visual_res["impersonation_source"] = "URL Domain / Subdomain Spoofing"
    elif visual_res.get("matched_brand"):
        if visual_res.get("is_authentic_brand") or url_feats.get("is_official_domain"):
            visual_res["is_authentic_brand"] = True
            visual_res["is_impersonation_detected"] = False
            visual_res["impersonation_source"] = "Authentic Official Brand"
        else:
            visual_res["impersonation_source"] = "Visual pHash Image Impersonation"

    # 4. ML Phishing Ensemble Prediction (including domain age, SSL certificate, and page text signals)
    ml_res = phishing_classifier.predict(url_feats, visual_res, payload.page_text, domain_age_res, ssl_cert_res, page_text_signals_res)

    # Escalation & Authority Protection logic
    verdict = ml_res["verdict"]
    confidence = ml_res["phishing_probability"]

    is_legitimate_authority = bool(
        (url_feats.get("is_high_authority") or url_feats.get("is_official_domain")) and
        not url_feats.get("uses_ip") and
        not url_feats.get("is_typosquatted") and
        not url_feats.get("is_subdomain_nested") and
        not url_feats.get("has_at_symbol") and
        not domain_age_res.get("is_nrd", False)
    )

    if phishtank_res.get("is_phishing") or phishtank_res.get("flags", 0) > 0 or phishtank_res.get("in_database") or phishtank_res.get("valid"):
        # PhishTank Community Verified Phishing Override
        verdict = "PHISHING"
        confidence = 0.99
    elif vt_res.get("is_flagged") or (vt_res.get("total_flags", 0) > 0) or gsb_res.get("is_malicious"):
        verdict = "PHISHING"
        confidence = max(confidence, 0.98)
    elif is_legitimate_authority:
        # High-authority and official legitimate domains (Amazon, YouTube, Google, etc.) with 0 threat flags
        verdict = "SAFE"
        confidence = min(confidence, 0.02)
    elif domain_age_res.get("is_nrd") and (visual_res.get("is_impersonation_detected") or url_feats.get("is_brand_spoofed") or ssl_cert_res.get("is_newly_minted")):
        verdict = "PHISHING"
        confidence = max(confidence, 0.96)
    elif page_text_signals_res.get("risk_score", 0) >= 40 and (visual_res.get("is_impersonation_detected") or url_feats.get("is_brand_spoofed") or domain_age_res.get("is_nrd") or ssl_cert_res.get("is_newly_minted")):
        verdict = "PHISHING"
        confidence = max(confidence, 0.95)

    # 6. Groq LLM Explanation (Non-blocking worker thread execution)
    explanation = await asyncio.to_thread(
        generate_threat_explanation,
        target_type="URL",
        target_value=payload.url,
        verdict=verdict,
        confidence=confidence,
        signals=ml_res["risk_factors"],
        vt_status=vt_res,
        domain_age=domain_age_res,
        ssl_cert=ssl_cert_res,
        page_text_signals=page_text_signals_res,
        phishtank=phishtank_res
    )

    return UrlAnalysisResponse(
        url=payload.url,
        verdict=verdict,
        confidence_score=confidence,
        url_features=url_feats,
        visual_match=visual_res,
        threat_intel=vt_res,
        domain_age=domain_age_res,
        ssl_cert=ssl_cert_res,
        page_text_signals=page_text_signals_res,
        phishtank=phishtank_res,
        explanation=explanation
    )

async def _inspect_embedded_url(u: str) -> UrlAnalysisResponse:
    """Inspect a single embedded email URL concurrently without redundant per-link LLM round-trips."""
    try:
        u_feats = extract_url_features(u)

        try:
            gather_results = await asyncio.wait_for(
                asyncio.gather(
                    check_phishtank_async(u),
                    check_domain_age(u),
                    check_virustotal_url(u),
                    inspect_ssl_certificate(u),
                    return_exceptions=True
                ),
                timeout=4.0
            )
            phishtank_u = gather_results[0] if not isinstance(gather_results[0], Exception) else {
                "is_phishing": False, "flags": 0, "source": "PhishTank Timeout Fallback"
            }
            domain_age_u = gather_results[1] if not isinstance(gather_results[1], Exception) else {
                "is_nrd": False, "risk_level": "UNKNOWN", "age_in_days": None, "age_formatted": "Unknown Age"
            }
            vt_u = gather_results[2] if not isinstance(gather_results[2], Exception) else {
                "is_flagged": False, "total_flags": 0, "malicious_count": 0, "message": "VirusTotal Timeout Fallback"
            }
            ssl_u = gather_results[3] if not isinstance(gather_results[3], Exception) else {
                "has_ssl": False, "cert_age_formatted": "Unavailable", "risk_level": "UNKNOWN"
            }
        except Exception as gather_err:
            print(f"[Async Gather Timeout/Error for URL {u}]: {gather_err}")
            phishtank_u = {"is_phishing": False, "flags": 0, "source": "Gather Fallback"}
            domain_age_u = {"is_nrd": False, "risk_level": "UNKNOWN", "age_in_days": None, "age_formatted": "Unknown Age"}
            vt_u = {"is_flagged": False, "total_flags": 0, "malicious_count": 0, "message": "Gather Fallback"}
            ssl_u = {"has_ssl": False, "cert_age_formatted": "Unavailable", "risk_level": "UNKNOWN"}

        v_res = match_brand_visual("", target_domain=u_feats.get("domain"))
        target_b = u_feats.get("target_brand")
        if target_b and not v_res.get("matched_brand"):
            if u_feats.get("is_official_domain") or u_feats.get("is_high_authority"):
                v_res["matched_brand"] = target_b.capitalize()
                v_res["is_impersonation_detected"] = False
                v_res["is_authentic_brand"] = True
                v_res["impersonation_source"] = "Authentic Official Brand"
            else:
                v_res["matched_brand"] = target_b.capitalize()
                v_res["is_impersonation_detected"] = True
                v_res["impersonation_source"] = "URL Domain / Subdomain Spoofing"

        ml_u = phishing_classifier.predict(u_feats, v_res, "", domain_age_u, ssl_u)

        u_verdict = ml_u.get("verdict", "SAFE")
        u_conf = ml_u.get("phishing_probability", 0.0)

        if phishtank_u.get("is_phishing") or phishtank_u.get("flags", 0) > 0 or phishtank_u.get("in_database") or phishtank_u.get("valid"):
            u_verdict = "PHISHING"
            u_conf = 0.99
        elif vt_u.get("is_flagged") or (vt_u.get("total_flags", 0) > 0):
            u_verdict = "PHISHING"
            u_conf = max(u_conf, 0.98)
        elif (u_feats.get("is_official_domain") or u_feats.get("is_high_authority")) and not u_feats.get("uses_ip") and not domain_age_u.get("is_nrd", False):
            u_verdict = "SAFE"
            u_conf = min(u_conf, 0.02)
        elif domain_age_u.get("is_nrd") and (u_feats.get("is_brand_spoofed") or v_res.get("is_impersonation_detected") or ssl_u.get("is_newly_minted")):
            u_verdict = "PHISHING"
            u_conf = max(u_conf, 0.96)

        u_exp = {
            "executive_summary": f"Inspected embedded link {u} with verdict {u_verdict}.",
            "reasoning": f"Automated structural, threat-intel, and ML ensemble inspection completed with verdict {u_verdict} (confidence: {u_conf * 100:.1f}%).",
            "recommended_action": "BLOCK" if u_verdict == "PHISHING" else "ALLOW"
        }

        return UrlAnalysisResponse(
            url=u,
            verdict=u_verdict,
            confidence_score=u_conf,
            url_features=u_feats,
            visual_match=v_res,
            threat_intel=vt_u,
            domain_age=domain_age_u,
            ssl_cert=ssl_u,
            phishtank=phishtank_u,
            explanation=u_exp
        )
    except Exception as single_url_err:
        print(f"[Error processing link {u}]: {single_url_err}")
        return UrlAnalysisResponse(
            url=u,
            verdict="UNKNOWN",
            confidence_score=0.5,
            url_features={"domain": u, "entropy": 0.0},
            visual_match={"hamming_distance": 64, "is_impersonation_detected": False},
            threat_intel={"is_flagged": False, "total_flags": 0, "malicious_count": 0, "message": "Inspection fell back safely"},
            domain_age={"age_formatted": "Unknown", "is_nrd": False, "risk_level": "UNKNOWN"},
            ssl_cert={"has_ssl": False, "risk_level": "UNKNOWN"},
            phishtank={"is_phishing": False, "flags": 0},
            explanation={"reasoning": f"Analysis encountered error for {u}: {str(single_url_err)}", "recommended_action": "REVIEW"}
        )


@router.post("/analyze-email", response_model=EmailAnalysisResponse)
async def analyze_email(payload: EmailAnalysisRequest):
    if not payload or not getattr(payload, "raw_email", None) or not payload.raw_email.strip():
        raise HTTPException(status_code=400, detail="Raw email content cannot be empty.")

    try:
        # 1. Parse email headers & body with internal try-except guard
        try:
            parsed = parse_email_content(payload.raw_email)
        except Exception as parse_err:
            print(f"[Email Parser Guard] Parsing failed: {parse_err}")
            from backend.app.modules.email_parser import extract_links_from_email
            fallback_urls = extract_links_from_email(payload.raw_email)
            parsed = {
                "headers": {"from": "Unknown Sender", "subject": "Raw Text Email"},
                "subject": "Raw Text Email",
                "from": "Unknown Sender",
                "reply_to": "",
                "body": payload.raw_email,
                "extracted_urls": fallback_urls,
                "url_count": len(fallback_urls),
                "urgency_keywords_found": [],
                "urgency_score": 0.0,
                "from_reply_mismatch": 0,
                "suspicious_sender_domain": 0,
                "has_suspicious_attachment": 0,
                "sender_domain": ""
            }

        # 2. Route embedded URLs concurrently through Module 1 (capped at 10 unique URLs for responsiveness)
        raw_urls = parsed.get("extracted_urls", []) if isinstance(parsed, dict) else []
        valid_urls = [u for u in raw_urls if u and isinstance(u, str)][:10]
        url_scan_results = list(await asyncio.gather(*[_inspect_embedded_url(u) for u in valid_urls])) if valid_urls else []

        # 3. Three-Pronged Email Content, Sender Allowlist & Link Telemetry Evaluation
        from backend.app.modules.email_evaluator import evaluate_email_content_and_headers
        from backend.app.modules.email_parser import compute_text_urgency_panic_metric

        raw_body_text = parsed.get("body", payload.raw_email)
        sender_address = parsed.get("from", "")
        url_dicts = [r.model_dump() for r in url_scan_results]

        # Primary Gatekeeper: Calculate Text Urgency & Panic Metric on message body
        urgency_and_panic_metric = parsed.get("urgency_and_panic_metric") or compute_text_urgency_panic_metric(raw_body_text)
        primary_text_verdict = urgency_and_panic_metric.get("primary_verdict", "LEGITIMATE SAFE")

        telemetry_payload = evaluate_email_content_and_headers(
            raw_email_text=raw_body_text,
            sender_email=sender_address,
            extracted_urls_metadata=url_dicts
        )
        telemetry_payload["urgency_and_panic_metric"] = urgency_and_panic_metric
        telemetry_payload["sender_verification"]["auth_verification"] = parsed.get("auth_verification", {})
        telemetry_payload["sender_verification"]["is_officially_authenticated"] = bool(parsed.get("is_officially_authenticated", False))

        # Flag brand spoofing anomaly in sender headers
        if telemetry_payload.get("sender_verification", {}).get("brand_spoofing_anomaly"):
            parsed["suspicious_sender_domain"] = 1

        # 4. ML Email Ensemble Prediction (Naive Bayes + XGBoost)
        try:
            email_res = email_classifier.predict(parsed, url_dicts)

            # If brand spoof anomaly is detected, flag phishing infiltration vector
            if telemetry_payload.get("sender_verification", {}).get("brand_spoofing_anomaly"):
                if email_res.get("classification_vectors"):
                    for vec in email_res["classification_vectors"]:
                        if vec["label"] == "Phishing Infiltration":
                            vec["badge"] = "CRITICAL RISK"
                            vec["risk_level"] = "CRITICAL"
                            vec["is_active"] = True
                            vec["desc"] = f"Brand Spoofing Anomaly Detected: Sender domain '{telemetry_payload['sender_verification']['domain']}' claims recognized brand identity but failed legitimate allowlist validation."
        except Exception as pred_err:
            print(f"[Email Classifier Fallback]: {pred_err}")
            is_spoof = telemetry_payload.get("sender_verification", {}).get("brand_spoofing_anomaly", False)
            email_res = {
                "category": primary_text_verdict,
                "confidence_score": 0.92 if is_spoof else 0.85,
                "signals": {"classifier_error": str(pred_err)},
                "classification_vectors": None
            }

        # 5. Secondary Downstream Link Verification Evaluation & Link-to-Text Mismatch Matrix
        link_mismatch_matrix = parsed.get("link_mismatch_matrix", {}) if isinstance(parsed, dict) else {}
        has_deceptive_anchor = bool(link_mismatch_matrix.get("has_mismatch"))

        has_malicious_link = has_deceptive_anchor or any(
            u.verdict == "PHISHING" or
            (u.phishtank and u.phishtank.get("is_phishing")) or
            (u.threat_intel and (u.threat_intel.get("is_flagged") or u.threat_intel.get("total_flags", 0) > 0)) or
            u.confidence_score >= 0.85
            for u in url_scan_results
        )
        has_malware_link = any(
            (u.url_features and u.url_features.get("has_exec_extension"))
            for u in url_scan_results
        )

        if has_deceptive_anchor:
            downstream_link_badge = "Critical Deceptive Link"
        elif has_malicious_link:
            downstream_link_badge = "Contains Phishing Infrastructure"
        elif has_malware_link:
            downstream_link_badge = "Contains Malware Payload"
        elif url_scan_results:
            downstream_link_badge = "Clean Downstream Links"
        else:
            downstream_link_badge = "No Hyperlinks Detected"

        # Update classification vector if deceptive anchor is found
        if has_deceptive_anchor and email_res.get("classification_vectors"):
            first_deceptive = link_mismatch_matrix.get("deceptive_links", [{}])[0]
            disp_d = first_deceptive.get("displayed_domain", "trusted brand")
            target_d = first_deceptive.get("target_domain", "external target")
            for vec in email_res["classification_vectors"]:
                if vec["label"] == "Phishing Infiltration":
                    vec["badge"] = "CRITICAL DECEPTIVE LINK"
                    vec["risk_level"] = "CRITICAL"
                    vec["is_active"] = True
                    vec["desc"] = f"Critical Deceptive Link Mismatch: Anchor text displays legitimate brand domain '{disp_d}' to mask hidden destination target '{target_d}'."

        telemetry_payload["link_mismatch_matrix"] = link_mismatch_matrix
        telemetry_payload["has_deceptive_link"] = has_deceptive_anchor

        is_officially_auth = bool(parsed.get("is_officially_authenticated", False))
        if (
            is_officially_auth
            and not has_malicious_link
            and not has_malware_link
            and not has_deceptive_anchor
            and not parsed.get("has_suspicious_attachment")
        ):
            primary_text_verdict = "LEGITIMATE SAFE"
            final_email_category = "Legitimate"
        elif has_malware_link or parsed.get("has_suspicious_attachment"):
            final_email_category = "Malware"
        elif has_malicious_link or has_deceptive_anchor or telemetry_payload.get("sender_verification", {}).get("brand_spoofing_anomaly"):
            final_email_category = "Phishing"
        else:
            final_email_category = email_res.get("category", "Legitimate")

        # 6. Groq LLM Explanation for Email with Text-First Sequence & Downstream Verification (non-blocking)
        url_scan_dicts = [r.model_dump() for r in url_scan_results]
        try:
            explanation = await asyncio.to_thread(
                generate_threat_explanation,
                target_type="Email Message",
                target_value=parsed.get("subject") or "No Subject",
                verdict=final_email_category,
                confidence=email_res.get("confidence_score", 0.85),
                signals=email_res.get("signals", {}),
                vt_status={"message": f"{len(url_scan_results)} embedded URLs inspected across PhishTank, VirusTotal, and Domainee."},
                email_telemetry=telemetry_payload,
                email_ensemble_metrics={
                    "category": final_email_category,
                    "confidence_score": email_res.get("confidence_score"),
                    "nb_predicted_category": email_res.get("nb_predicted_category"),
                    "xgb_predicted_category": email_res.get("xgb_predicted_category"),
                    "nb_probabilities": email_res.get("nb_probabilities"),
                    "xgb_probabilities": email_res.get("xgb_probabilities"),
                    "probabilities": email_res.get("probabilities"),
                    "ensemble_method": email_res.get("ensemble_method"),
                    "primary_text_verdict": primary_text_verdict,
                    "urgency_and_panic_metric": urgency_and_panic_metric,
                    "downstream_link_badge": downstream_link_badge,
                    "has_malicious_link": has_malicious_link
                },
                url_ensemble_results=url_scan_dicts
            )
        except Exception as exp_err:
            conf = email_res.get("confidence_score", 0.85)
            explanation = {
                "executive_summary": f"Email evaluated as {final_email_category} ({primary_text_verdict}). Downstream link layer: {downstream_link_badge}.",
                "reasoning": f"{urgency_and_panic_metric.get('verdict_reason', '')} Secondary link analysis flagged: {downstream_link_badge}.",
                "recommended_action": "BLOCK" if final_email_category in ("Phishing", "Malware") or has_malicious_link else ("REVIEW" if final_email_category == "Spam" else "SAFE TO PROCEED")
            }

        return EmailAnalysisResponse(
            email_category=primary_text_verdict,
            confidence_score=email_res.get("confidence_score", 0.90),
            parsed_headers=parsed.get("headers", {}) if isinstance(parsed, dict) else {},
            urgency_score=parsed.get("urgency_score", 0.0) if isinstance(parsed, dict) else 0.0,
            embedded_urls_scanned=len(url_scan_results),
            url_analysis_results=url_scan_results,
            classification_vectors=email_res.get("classification_vectors"),
            explanation=explanation,
            email_telemetry=telemetry_payload,
            nb_predicted_category=email_res.get("nb_predicted_category"),
            xgb_predicted_category=email_res.get("xgb_predicted_category"),
            probabilities=email_res.get("probabilities"),
            ensemble_method=email_res.get("ensemble_method"),
            primary_text_verdict=primary_text_verdict,
            urgency_and_panic_metric=urgency_and_panic_metric,
            has_malicious_link=has_malicious_link,
            downstream_link_badge=downstream_link_badge,
            link_mismatch_matrix=link_mismatch_matrix,
            has_deceptive_link=has_deceptive_anchor
        )

    except HTTPException:
        raise
    except Exception as fatal_err:
        print(f"[Fatal /api/analyze-email Error]: {fatal_err}")
        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "data": None,
                "error": f"Email Analysis Failed: {str(fatal_err)}",
                "detail": f"An unexpected error occurred during email parsing: {str(fatal_err)}",
                "email_category": "Unknown",
                "confidence_score": 0.0,
                "embedded_urls_scanned": 0,
                "url_analysis_results": []
            }
        )

@router.get("/brand-vault", response_model=List[BrandVaultEntry])
@router.get("/brands", response_model=List[BrandVaultEntry])
@router.get("/vault", response_model=List[BrandVaultEntry])
async def get_brand_vault():
    vault_list = []
    for brand, data in BRAND_VAULT.items():
        vault_list.append(
            BrandVaultEntry(
                brand_name=brand,
                hash_hex=data["hash_hex"],
                description=data["description"],
                threshold=data["threshold"],
                category=data.get("category", "Technology & Cloud"),
                official_domains=data.get("official_domains", [])
            )
        )
    return vault_list


@router.post("/auth/send-otp", response_model=OtpSendResponse)
async def send_otp_endpoint(req: OtpSendRequest):
    """
    Generate and dispatch a 2FA OTP code to the requested email.
    Dispatches via configured SMTP server (Gmail) or provides simulation output.
    """
    if not req.email or "@" not in req.email:
        raise HTTPException(status_code=400, detail="Invalid email address provided.")

    try:
        # Run synchronous email dispatch in thread pool to avoid blocking async loop
        result = await asyncio.to_thread(create_and_dispatch_otp, req.email)

        return OtpSendResponse(
            success=True,
            email=result["email"],
            message=result["message"],
            expires_in_seconds=result["expires_in_seconds"],
            dispatched_via_smtp=result.get("dispatched_via_smtp", False),
            delivery_channel=result.get("delivery_channel", "browser_push"),
            notification_otp=result.get("notification_otp")
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to dispatch verification code: {str(e)}")


@router.post("/auth/verify-otp", response_model=OtpVerifyResponse)
async def verify_otp_endpoint(req: OtpVerifyRequest):
    """
    Validate the 2FA OTP code provided by the operator.
    """
    if not req.email or not req.otp:
        raise HTTPException(status_code=400, detail="Email and OTP code are required.")

    is_valid, msg, token = verify_otp_code(req.email, req.otp)
    if not is_valid:
        return OtpVerifyResponse(
            success=False,
            message=msg,
            email=req.email
        )

    return OtpVerifyResponse(
        success=True,
        message=msg,
        auth_token=token,
        email=req.email,
        role="Security Analyst"
    )


def _extract_bearer_token(authorization: Optional[str]) -> Optional[str]:
    if not authorization:
        return None
    parts = authorization.strip().split(" ", 1)
    if len(parts) == 2 and parts[0].lower() == "bearer":
        return parts[1].strip()
    return None


@router.post("/auth/register", response_model=AuthSessionResponse, status_code=202)
async def register_user_endpoint(req: AuthRegisterRequest):
    """
    Start registration by emailing a 6-digit verification code via SMTP.
    Account is activated once the code is verified at /auth/verify-registration.
    """
    ok, status_code, msg, data = await asyncio.to_thread(
        register_user, req.email, req.password, req.remember_me
    )
    if not ok:
        raise HTTPException(status_code=status_code, detail=msg)

    return AuthSessionResponse(
        success=True,
        message=msg,
        requires_verification=bool(data.get("requires_verification", True)),
        auth_token=data.get("auth_token"),
        email=data.get("email"),
        role=data.get("role", "Security Analyst"),
        expires_in_seconds=data.get("expires_in_seconds"),
    )


@router.post("/auth/verify-registration", response_model=AuthSessionResponse, status_code=201)
async def verify_registration_endpoint(req: AuthVerifyRegistrationRequest):
    """
    Verify the 6-digit email code for a pending sign-up, activate the user
    account in SQLite, and issue an authenticated session token.
    """
    ok, status_code, msg, session_data = await asyncio.to_thread(
        verify_registration, req.email, req.code
    )
    if not ok:
        raise HTTPException(status_code=status_code, detail=msg)

    return AuthSessionResponse(
        success=True,
        message=msg,
        requires_verification=False,
        auth_token=session_data["auth_token"],
        email=session_data["email"],
        role=session_data["role"],
        expires_in_seconds=session_data["expires_in_seconds"],
    )


@router.post("/auth/resend-verification", response_model=AuthSessionResponse)
async def resend_verification_endpoint(req: AuthResendVerificationRequest):
    """
    Resend a 6-digit verification email for a pending sign-up.
    """
    ok, status_code, msg, data = await asyncio.to_thread(
        resend_registration_code, req.email
    )
    if not ok:
        raise HTTPException(status_code=status_code, detail=msg)

    return AuthSessionResponse(
        success=True,
        message=msg,
        requires_verification=True,
        email=data.get("email"),
        expires_in_seconds=data.get("expires_in_seconds"),
    )


@router.post("/auth/login", response_model=AuthSessionResponse)
async def login_user_endpoint(req: AuthLoginRequest):
    """
    Verify user email and password against SQLite and issue a session token.
    """
    ok, status_code, msg, session_data = await asyncio.to_thread(
        authenticate_user, req.email, req.password, req.remember_me
    )
    if not ok:
        raise HTTPException(status_code=status_code, detail=msg)

    return AuthSessionResponse(
        success=True,
        message=msg,
        auth_token=session_data["auth_token"],
        email=session_data["email"],
        role=session_data["role"],
        expires_in_seconds=session_data["expires_in_seconds"],
    )


@router.get("/auth/me", response_model=AuthUserResponse)
async def get_current_user_endpoint(authorization: Optional[str] = Header(default=None)):
    """
    Verify the current Bearer session token against SQLite.
    """
    token = _extract_bearer_token(authorization)
    user = await asyncio.to_thread(get_user_by_token, token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid or expired session token.")

    return AuthUserResponse(
        success=True,
        authenticated=True,
        user_id=user.get("user_id"),
        email=user["email"],
        role=user["role"],
        created_at=user.get("created_at"),
        session_expires_at=user.get("expires_at"),
    )


@router.post("/auth/logout", response_model=AuthLogoutResponse)
async def logout_user_endpoint(authorization: Optional[str] = Header(default=None)):
    """
    Revoke the current Bearer session token in SQLite.
    """
    token = _extract_bearer_token(authorization)
    if token:
        await asyncio.to_thread(revoke_session_token, token)

    return AuthLogoutResponse(
        success=True,
        message="Signed out successfully."
    )

