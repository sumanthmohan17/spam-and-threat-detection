import os
import joblib
import numpy as np
from typing import Dict, Any, Optional

class PhishingEnsembleClassifier:
    """
    Module 1 Phishing Detection Ensemble (Random Forest + XGBoost).
    Evaluates URL structural signals, visual pHash matching, and NLP page content.
    """
    def __init__(self, model_dir: str = "backend/app/data/trained_models"):
        self.model_dir = model_dir
        self.rf_model = None
        self.xgb_model = None
        self._load_models()

    def _load_models(self):
        rf_path = os.path.join(self.model_dir, "phishing_rf.joblib")
        xgb_path = os.path.join(self.model_dir, "phishing_xgb.joblib")
        if os.path.exists(rf_path) and os.path.exists(xgb_path):
            try:
                self.rf_model = joblib.load(rf_path)
                self.xgb_model = joblib.load(xgb_path)
            except Exception as e:
                print(f"Warning: Could not load model artifacts: {e}")

    def predict(
        self,
        url_features: Dict[str, Any],
        visual_result: Dict[str, Any],
        page_text: str = "",
        domain_age: Optional[Dict[str, Any]] = None,
        ssl_cert: Optional[Dict[str, Any]] = None,
        page_text_signals: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Produce a fused threat probability score (0.0 to 1.0) and verdict.
        Evaluates lexical features, visual pHash brand matching, NLP page text,
        social engineering urgency triggers, domain age, and SSL/TLS certificate age.
        Protects legitimate high-authority and authentic brand domains from false positives.
        """
        # Official domain & high authority checks
        is_official = bool(url_features.get("is_official_domain", False))
        is_high_auth = bool(url_features.get("is_high_authority", False))
        uses_ip = bool(url_features.get("uses_ip"))
        has_at_symbol = bool(url_features.get("has_at_symbol"))
        is_brand_spoofed = bool(url_features.get("is_brand_spoofed"))
        is_typosquatted = bool(url_features.get("is_typosquatted"))
        is_subdomain_nested = bool(url_features.get("is_subdomain_nested"))
        is_shortened = bool(url_features.get("is_shortened"))
        is_high_risk_tld = bool(url_features.get("is_high_risk_tld"))
        visual_impersonation = bool(visual_result.get("is_impersonation_detected"))
        is_authentic_brand = bool(visual_result.get("is_authentic_brand", False))

        # Domain age metrics
        age_in_days = domain_age.get("age_in_days") if domain_age else None
        is_nrd = bool(domain_age.get("is_nrd")) if domain_age else False
        domain_risk = domain_age.get("risk_level", "UNKNOWN") if domain_age else "UNKNOWN"

        # SSL/TLS Certificate metrics
        ssl_cert = ssl_cert or {}
        cert_age_in_days = ssl_cert.get("cert_age_in_days")
        is_new_cert = bool(ssl_cert.get("is_newly_minted", False))
        is_self_signed = bool(ssl_cert.get("is_self_signed", False))
        has_ssl = ssl_cert.get("has_ssl", True)

        # Legitimate high authority domain baseline
        is_legitimate_authority = bool(
            (is_official or is_high_auth) and
            not uses_ip and
            not is_typosquatted and
            not is_subdomain_nested and
            not has_at_symbol and
            not is_nrd
        )

        # Individual feature risk scoring
        ip_score = 0.95 if uses_ip else 0.0
        brand_spoof_score = 0.94 if is_brand_spoofed else 0.0
        typosquat_score = 0.93 if is_typosquatted else 0.0
        subdomain_nest_score = 0.90 if is_subdomain_nested else 0.0
        shortener_score = 0.85 if is_shortened else 0.0
        high_risk_tld_score = 0.70 if is_high_risk_tld else 0.0
        visual_score = 0.96 if (visual_impersonation and not is_legitimate_authority) else 0.0
        at_score = 0.88 if has_at_symbol else 0.0

        # Domain Age Scoring (NRDs < 30 days are heavily penalized)
        if is_nrd or (age_in_days is not None and age_in_days < 30):
            domain_age_score = 0.94
        elif age_in_days is not None and age_in_days < 180:
            domain_age_score = 0.70
        elif age_in_days is not None and age_in_days >= 365:
            domain_age_score = 0.0
        else:
            domain_age_score = 0.35 if domain_risk == "UNKNOWN" else 0.20

        kw_count = url_features.get("suspicious_keyword_count", 0)
        kw_score = min(kw_count * 0.35, 0.95)

        entropy = url_features.get("entropy", 0.0)
        entropy_score = min(max(entropy - 3.5, 0.0) / 2.0, 1.0)

        subdomain_count = url_features.get("subdomain_count", 0)
        subdomain_score = min(subdomain_count / 4.0, 1.0)

        has_custom_port = 0.80 if url_features.get("has_custom_port") else 0.0
        has_exec = 0.85 if url_features.get("has_exec_extension") else 0.0

        # NLP page text urgency signals & social engineering triggers
        text_lower = (page_text or "").lower()
        nlp_phishing_keywords = [
            "urgent", "password", "suspended", "verify", "expire",
            "action required", "login", "confirm", "immediately", "account locked",
            "restore access", "unauthorized access", "billing issue", "credential"
        ]
        nlp_hits = sum(text_lower.count(kw) for kw in nlp_phishing_keywords)
        nlp_score = 0.0 if is_legitimate_authority else min(nlp_hits * 0.25, 0.90)

        # Factor in weighted social engineering score from analyze_page_text_signals
        text_signals = page_text_signals or {}
        text_risk_normalized = (text_signals.get("risk_score", 0) / 100.0)
        if not is_legitimate_authority:
            nlp_score = max(nlp_score, text_risk_normalized * 0.95)

        # Multi-factor risk calculation including domain age weight
        structural_risk = (
            0.18 * ip_score +
            0.16 * brand_spoof_score +
            0.14 * typosquat_score +
            0.12 * visual_score +
            0.12 * domain_age_score +
            0.08 * kw_score +
            0.06 * shortener_score +
            0.04 * high_risk_tld_score +
            0.03 * at_score +
            0.03 * entropy_score +
            0.02 * nlp_score +
            0.02 * has_exec
        )

        # High risk threshold logic overrides (only apply to suspicious or unverified domains)
        if uses_ip:
            structural_risk = max(structural_risk, 0.92)
        if is_brand_spoofed and not is_legitimate_authority:
            structural_risk = max(structural_risk, 0.90)
        if is_typosquatted:
            structural_risk = max(structural_risk, 0.91)
        if is_subdomain_nested:
            structural_risk = max(structural_risk, 0.88)
        if visual_impersonation and not is_legitimate_authority:
            structural_risk = max(structural_risk, 0.95)
        if is_shortened and (kw_count > 0 or is_high_risk_tld):
            structural_risk = max(structural_risk, 0.86)
        if has_at_symbol:
            structural_risk = max(structural_risk, 0.87)

        # Newly Registered Domain (< 30 days) override rule
        if is_nrd or (age_in_days is not None and age_in_days < 30):
            structural_risk = max(structural_risk, 0.91)

        # Anomaly Detection: Young / NRD Domain impersonating an established brand
        if (is_brand_spoofed or visual_impersonation or is_typosquatted) and (age_in_days is not None and age_in_days < 180) and not is_legitimate_authority:
            structural_risk = max(structural_risk, 0.96)

        # Newly Minted SSL Certificate on Suspicious or Spoofed Target
        if (is_new_cert or is_self_signed) and (is_brand_spoofed or visual_impersonation or is_typosquatted or is_nrd) and not is_legitimate_authority:
            structural_risk = max(structural_risk, 0.95)

        # High-Urgency Social Engineering Text Triggers on Suspicious / Unverified Target
        if text_signals.get("risk_score", 0) >= 40 and not is_legitimate_authority:
            structural_risk = max(structural_risk, 0.94)

        # Suppress risk for legitimate official brand domains and high authority platforms
        if is_legitimate_authority and (age_in_days is None or age_in_days >= 365):
            structural_risk = min(structural_risk, 0.03)
        elif is_authentic_brand:
            structural_risk = min(structural_risk, 0.03)
        elif is_official and not uses_ip and not has_at_symbol and not is_brand_spoofed and not visual_impersonation:
            structural_risk = min(structural_risk, 0.08)

        # Module 1 Machine Learning Ensemble (Random Forest + XGBoost on URL Structural & Visual Features)
        url_str = str(url_features.get("url", ""))
        url_len = int(url_features.get("url_length", len(url_str)))
        domain_str = str(url_features.get("domain", ""))
        domain_len = int(url_features.get("domain_length", len(domain_str)))
        is_https_val = int(1 if url_features.get("is_https") or url_str.startswith("https") else 0)
        uses_ip_val = int(uses_ip)
        subdomain_cnt = int(subdomain_count)
        is_shortened_val = int(is_shortened)
        hyphen_cnt = int(url_features.get("hyphen_count", 0))
        entropy_val = float(entropy)
        spec_char_cnt = int(url_features.get("special_char_count", 0))
        path_dep = int(url_features.get("path_depth", 0))
        is_imper_val = int((visual_impersonation or is_brand_spoofed) and not is_legitimate_authority)
        ul_safe = max(len(url_str), 1)
        digit_cnt = int(url_features.get("digit_count", sum(c.isdigit() for c in url_str)))
        letter_cnt = sum(c.isalpha() for c in url_str)

        all_feature_values = {
            "url_length": url_len,
            "domain_length": domain_len,
            "is_https": is_https_val,
            "uses_ip": uses_ip_val,
            "subdomain_count": subdomain_cnt,
            "is_shortened": is_shortened_val,
            "is_high_risk_tld": int(is_high_risk_tld),
            "hyphen_count": hyphen_cnt,
            "entropy": entropy_val,
            "domain_entropy": float(url_features.get("domain_entropy", 0.0)),
            "special_char_count": spec_char_cnt,
            "path_depth": path_dep,
            "is_impersonation_detected": is_imper_val,
            "is_typosquatted": int(is_typosquatted),
            "is_subdomain_nested": int(is_subdomain_nested),
            "suspicious_keyword_count": int(kw_count),
            "has_at_symbol": int(has_at_symbol),
            "has_encoded_query": int(url_features.get("has_encoded_query", 0)),
            "has_exec_extension": int(url_features.get("has_exec_extension", 0)),
            "digit_count": digit_cnt,
            "digit_ratio": float(url_features.get("digit_ratio", round(digit_cnt / ul_safe, 4))),
            "letter_ratio": float(url_features.get("letter_ratio", round(letter_cnt / ul_safe, 4))),
            "dot_count": int(url_features.get("dot_count", url_str.count('.'))),
            "slash_count": int(url_features.get("slash_count", url_str.count('/'))),
            "query_length": int(url_features.get("query_length", 0)),
            "tld_length": int(url_features.get("tld_length", len(str(url_features.get("tld", ""))))),
            "has_www": int(url_features.get("has_www", 0)),
            "is_free_host": int(url_features.get("is_free_host", 0)),
            "is_high_authority": int(is_official or is_high_auth),
        }

        import pandas as pd
        expected_cols = list(getattr(self.rf_model, "feature_names_in_", [])) or [
            "url_length", "domain_length", "is_https", "uses_ip", "subdomain_count",
            "is_shortened", "hyphen_count", "entropy", "special_char_count",
            "path_depth", "is_impersonation_detected"
        ]
        feature_df = pd.DataFrame([{col: all_feature_values.get(col, 0) for col in expected_cols}])

        rf_prob = structural_risk
        xgb_prob = structural_risk
        if self.rf_model is not None:
            try:
                rf_prob = float(self.rf_model.predict_proba(feature_df)[0][1])
            except Exception:
                pass
        if self.xgb_model is not None:
            try:
                xgb_prob = float(self.xgb_model.predict_proba(feature_df)[0][1])
            except Exception:
                pass

        ml_ensemble_prob = 0.5 * rf_prob + 0.5 * xgb_prob
        fused_structural = 0.40 * structural_risk + 0.60 * ml_ensemble_prob

        # Ensure high risk signals override ML conservatism
        if uses_ip or (is_brand_spoofed and not is_legitimate_authority) or (visual_impersonation and not is_legitimate_authority) or is_nrd:
            fused_structural = max(fused_structural, structural_risk)
        if is_legitimate_authority:
            fused_structural = min(fused_structural, 0.03)
        else:
            # Established, SSL-verified, non-free-host domains (>= 2 years old) with zero threat flags
            # should not be flipped to PHISHING by borderline lexical path noise (e.g. '/login-next').
            is_free_host = bool(url_features.get("is_free_host", 0))
            is_established_clean = bool(
                age_in_days is not None and age_in_days >= 730 and
                has_ssl and not is_self_signed and not is_new_cert and
                not is_free_host and not is_shortened and not uses_ip and
                not is_brand_spoofed and not is_typosquatted and not is_subdomain_nested and
                not is_high_risk_tld and not has_at_symbol and
                not url_features.get("has_exec_extension") and
                not visual_impersonation and
                text_signals.get("risk_score", 0) < 40 and
                structural_risk < 0.20
            )
            if is_established_clean:
                fused_structural = min(fused_structural, 0.22)

        phishing_prob = round(float(np.clip(fused_structural, 0.02, 0.99)), 4)
        is_phishing = bool(phishing_prob >= 0.50)

        verdict = "PHISHING" if is_phishing else "SAFE"

        return {
            "verdict": verdict,
            "phishing_probability": float(phishing_prob),
            "rf_probability": round(float(rf_prob), 4),
            "xgb_probability": round(float(xgb_prob), 4),
            "risk_factors": {
                "uses_ip": uses_ip,
                "is_brand_spoofed": is_brand_spoofed,
                "is_typosquatted": is_typosquatted,
                "is_subdomain_nested": is_subdomain_nested,
                "is_shortened": is_shortened,
                "is_high_risk_tld": is_high_risk_tld,
                "high_entropy": bool(entropy > 4.2),
                "has_suspicious_keywords": bool(kw_count > 0),
                "has_at_symbol": has_at_symbol,
                "visual_impersonation": visual_impersonation,
                "matched_brand": visual_result.get("matched_brand"),
                "target_brand": url_features.get("target_brand"),
                "is_nrd": is_nrd,
                "domain_age_days": age_in_days,
                "domain_risk_level": domain_risk,
                "ssl_has_cert": has_ssl,
                "ssl_cert_age_days": cert_age_in_days,
                "ssl_is_newly_minted": is_new_cert,
                "ssl_is_self_signed": is_self_signed,
                "ssl_issuer": ssl_cert.get("issuer_organization"),
                "text_risk_score": text_signals.get("risk_score", 0),
                "text_matched_keywords": text_signals.get("matched_keywords", []),
                "text_urgency_status": text_signals.get("status", "No text provided")
            }
        }

phishing_classifier = PhishingEnsembleClassifier()


