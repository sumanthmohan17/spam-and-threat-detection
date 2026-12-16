import pytest
import numpy as np
from backend.app.modules.email_classifier import (
    email_classifier, EmailTfidfWrapper, EmailEnsembleClassifier, CATEGORIES
)

def test_tfidf_wrapper_text_preparation():
    wrapper = EmailTfidfWrapper()
    parsed_sample = {
        "subject": "Action Required: Account Verification",
        "from": "security@paypal-alert.net",
        "reply_to": "attacker@hacker.io",
        "headers": {"x-mailer": "PHPMailer 6.0"},
        "body": "Please log in to restore your account access."
    }
    prepared = wrapper.prepare_text(parsed_sample)
    assert "Subject: Action Required: Account Verification" in prepared
    assert "From: security@paypal-alert.net" in prepared
    assert "Reply-To: attacker@hacker.io" in prepared
    assert "Please log in to restore your account access." in prepared

def test_email_ensemble_four_categories():
    assert CATEGORIES == ["Legitimate", "Spam", "Phishing", "Malware"]

def test_email_ensemble_predict_phishing():
    parsed = {
        "subject": "Immediate Action Required: Account Suspended",
        "from": "security@paypal-alert-security.net",
        "reply_to": "attacker@hacker.io",
        "body": "Your PayPal account has been locked due to unauthorized activity. Verify immediately at http://192.168.1.99/login.",
        "urgency_score": 0.85,
        "from_reply_mismatch": 1,
        "suspicious_sender_domain": 1,
        "has_suspicious_attachment": 0,
        "url_count": 1
    }
    url_scans = [
        {"verdict": "PHISHING", "confidence_score": 0.99, "phishtank": {"is_phishing": True}}
    ]

    res = email_classifier.predict(parsed, url_scans)
    assert res["category"] == "Phishing"
    assert res["confidence_score"] >= 0.90
    assert "nb_predicted_category" in res
    assert "xgb_predicted_category" in res
    assert "probabilities" in res
    assert set(res["probabilities"].keys()) == set(CATEGORIES)
    assert res["signals"]["embedded_phishing_link_detected"] is True

def test_email_ensemble_predict_legitimate():
    parsed = {
        "subject": "Engineering Sprint Review Notes",
        "from": "engineer@company.com",
        "reply_to": "",
        "body": "Hi team, here are the updated notes and task list for this week's sprint review. All unit tests pass.",
        "urgency_score": 0.0,
        "from_reply_mismatch": 0,
        "suspicious_sender_domain": 0,
        "has_suspicious_attachment": 0,
        "url_count": 0
    }
    res = email_classifier.predict(parsed, [])
    assert res["category"] == "Legitimate"
    assert res["confidence_score"] >= 0.80
    assert res["probabilities"]["Legitimate"] > res["probabilities"]["Phishing"]
    legit_vec = next(v for v in res["classification_vectors"] if v["label"] == "Legitimate Correspondence")
    assert legit_vec["badge"] == "VERIFIED CLEAN"
    assert legit_vec["is_active"] is True

def test_email_ensemble_predict_spam():
    parsed = {
        "subject": "CONGRATULATIONS! You won $10,000!",
        "from": "promo@win-big-lottery.com",
        "reply_to": "",
        "body": "Claim your free cash prize now by visiting http://win-big-today.net/claim. 100% free cash bonus winner!",
        "urgency_score": 0.2,
        "from_reply_mismatch": 0,
        "suspicious_sender_domain": 0,
        "has_suspicious_attachment": 0,
        "url_count": 1
    }
    res = email_classifier.predict(parsed, [])
    assert res["category"] == "Spam"
    assert res["confidence_score"] >= 0.85
    spam_vec = next(v for v in res["classification_vectors"] if v["label"] == "Spam Campaigns")
    assert spam_vec["badge"] == "HIGH RISK"
    assert spam_vec["is_active"] is True

def test_email_ensemble_predict_malware():
    parsed = {
        "subject": "Overdue Invoice Payment",
        "from": "billing@vendor-corp.com",
        "reply_to": "",
        "body": "Please find attached invoice executable file invoice_statement.pdf.exe for full breakdown.",
        "urgency_score": 0.65,
        "from_reply_mismatch": 0,
        "suspicious_sender_domain": 0,
        "has_suspicious_attachment": 1,
        "url_count": 0
    }
    res = email_classifier.predict(parsed, [])
    assert res["category"] == "Malware"
    assert res["confidence_score"] >= 0.90
    mal_vec = next(v for v in res["classification_vectors"] if v["label"] == "Malware Delivery")
    assert mal_vec["badge"] == "CRITICAL THREAT"
    assert mal_vec["is_active"] is True

