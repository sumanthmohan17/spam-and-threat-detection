import pytest
from backend.app.modules.email_evaluator import evaluate_email_content_and_headers

def test_evaluate_email_urgency_and_credentials():
    raw_text = "Immediate action required! Your account has been suspended. Please login to verify your id and password within 24 hours."
    sender = "security-team@random-domain.xyz"
    links = [{"url": "http://example.com", "verdict": "SAFE"}]

    telemetry = evaluate_email_content_and_headers(raw_text, sender, links)

    t_analysis = telemetry["text_analysis"]
    assert t_analysis["has_urgency_phrases"] is True
    assert "immediate action" in t_analysis["matched_urgency_words"]
    assert "suspended" in t_analysis["matched_urgency_words"]
    assert "within 24 hours" in t_analysis["matched_urgency_words"]

    assert t_analysis["solicits_credentials"] is True
    assert "password" in t_analysis["matched_credential_words"]
    assert "login" in t_analysis["matched_credential_words"]
    assert "verify your id" in t_analysis["matched_credential_words"]

def test_evaluate_email_brand_spoof_anomaly():
    raw_text = "Please check your account invoice."
    sender = "support@microsoft-365.com"  # Brand keyword present, but not on CSV allowlist
    links = []

    telemetry = evaluate_email_content_and_headers(raw_text, sender, links)
    s_ver = telemetry["sender_verification"]

    assert s_ver["domain"] == "microsoft-365.com"
    assert s_ver["is_whitelisted"] is False
    assert s_ver["brand_spoofing_anomaly"] is True

def test_evaluate_email_whitelisted_sender():
    raw_text = "Here is your monthly statement."
    sender = "service@paypal.com"  # Officially on CSV allowlist
    links = []

    telemetry = evaluate_email_content_and_headers(raw_text, sender, links)
    s_ver = telemetry["sender_verification"]

    assert s_ver["domain"] == "paypal.com"
    assert s_ver["is_whitelisted"] is True
    assert s_ver["brand_spoofing_anomaly"] is False

def test_evaluate_email_unrelated_domain_no_spoof():
    raw_text = "Meeting at 3 PM today."
    sender = "john@standard-business.org"
    links = []

    telemetry = evaluate_email_content_and_headers(raw_text, sender, links)
    s_ver = telemetry["sender_verification"]

    assert s_ver["domain"] == "standard-business.org"
    assert s_ver["is_whitelisted"] is False
    assert s_ver["brand_spoofing_anomaly"] is False


def test_evaluate_official_subdomain_whitelisted_and_unlock_not_panic():
    raw_text = "Your Meta Account can unlock convenient login using a passkey."
    sender = '"Meta" <noreply@email.meta.com>'
    telemetry = evaluate_email_content_and_headers(raw_text, sender, [])

    assert telemetry["sender_verification"]["domain"] == "email.meta.com"
    assert telemetry["sender_verification"]["is_whitelisted"] is True
    assert telemetry["sender_verification"]["brand_spoofing_anomaly"] is False
    assert telemetry["text_analysis"]["has_urgency_phrases"] is False


