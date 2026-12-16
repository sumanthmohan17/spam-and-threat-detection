import pytest
from backend.app.modules.page_text_analyzer import analyze_page_text_signals

def test_analyze_page_text_empty():
    for inp in ["", "   \n\t  ", None]:
        res = analyze_page_text_signals(inp)
        assert res["risk_score"] == 0
        assert res["matched_keywords"] == []
        assert res["status"] == "No text provided"

def test_analyze_page_text_clean():
    res = analyze_page_text_signals("Welcome to our developer portal. Read our documentation for details.")
    assert res["risk_score"] == 0
    assert res["matched_keywords"] == []
    assert res["status"] == "Clean Text"

def test_analyze_page_text_moderate():
    res = analyze_page_text_signals("Your account is currently suspended.")
    assert res["risk_score"] == 25
    assert "suspended" in res["matched_keywords"]
    assert res["status"] == "Moderate Urgency"

def test_analyze_page_text_high_urgency():
    raw_text = "Security Alert: Verify identity immediately! Action required to prevent closure of your account."
    res = analyze_page_text_signals(raw_text)
    assert res["risk_score"] >= 40
    assert "verify identity" in res["matched_keywords"]
    assert "action required" in res["matched_keywords"]
    assert "security alert" in res["matched_keywords"]
    assert "prevent closure" in res["matched_keywords"]
    assert res["status"] == "High Risk Triggers Found"

def test_analyze_page_text_cap_at_100():
    # Includes every single trigger
    text = "suspended verify identity unauthorized access action required security alert login within prevent closure update password urgent notification"
    res = analyze_page_text_signals(text)
    assert res["risk_score"] == 100
    assert len(res["matched_keywords"]) == 9

