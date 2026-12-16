import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_live_health():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "online"
    assert "version" in data

def test_live_brand_vault():
    resp = client.get("/api/brand-vault")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) >= 5
    brands = [b["brand_name"] for b in data]
    for expected in ["PayPal", "Apple", "Microsoft", "Amazon", "Chase"]:
        assert expected in brands

@pytest.mark.parametrize("label,url,text,phash,expected_verdict,expected_risk", [
    ("PayPal Raw IP", "http://192.168.1.50/paypal-verify/login.php", "Urgent: Verify your PayPal account password immediately.", "8f0f0f0f0f0f0f0f", "PHISHING", "CRITICAL"),
    ("Apple Typosquat", "http://app1e-id-verification-account.xyz/login", "Security Alert: Apple ID locked due to unauthorized login.", "aaaa5555aaaa5555", "PHISHING", "CRITICAL"),
    ("Amazon Deceptive", "https://amazon.com.billing-update.click/checkout", "Urgent: Amazon Prime payment method update required.", "00ff00ff00ff00ff", "PHISHING", "CRITICAL"),
    ("Microsoft Harvest", "https://login-microsoft365-verify.auth-update.com", "Action Required: Your Outlook mailbox is expiring.", "a5a5a5a55a5a5a5a", "PHISHING", "CRITICAL"),
    ("Chase Bank Spoof", "http://chase-bank-security-verify.top/signin", "Verify your Chase banking credentials to unlock card.", "cc33cc33cc33cc33", "PHISHING", "CRITICAL"),
    ("GitHub Legitimate", "https://github.com/torvalds/linux", "Linux kernel source tree repository.", None, "SAFE", "SAFE"),
    ("Amazon India Legitimate", "https://www.amazon.in/", "", None, "SAFE", "SAFE"),
    ("YouTube Legitimate", "https://www.youtube.com/", "", None, "SAFE", "SAFE"),
])
def test_all_url_presets_and_domain_age(label, url, text, phash, expected_verdict, expected_risk):
    payload = {"url": url, "page_text": text, "phash_hex": phash}
    resp = client.post("/api/analyze-url", json=payload)
    assert resp.status_code == 200, f"Failed on {label}"
    data = resp.json()
    assert data["verdict"] == expected_verdict, f"Verdict mismatch on {label}: got {data['verdict']}"
    assert "domain_age" in data, f"domain_age missing on {label}"
    d_age = data["domain_age"]
    assert d_age["risk_level"] == expected_risk, f"Risk mismatch on {label}: got {d_age['risk_level']}"
    assert "age_formatted" in d_age
    assert "explanation" in data
    assert "executive_summary" in data["explanation"] or "reasoning" in data["explanation"]

def test_live_compute_phash():
    from io import BytesIO
    from PIL import Image
    # Create test image
    img = Image.new("RGB", (64, 64), color="blue")
    buf = BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    
    response = client.post(
        "/api/compute-phash",
        files={"file": ("test.png", buf, "image/png")}
    )
    assert response.status_code == 200
    data = response.json()
    assert "phash_hex" in data
    assert len(data["phash_hex"]) == 16
    assert "visual_match" in data

def test_live_email_analysis_all_cases():
    emails = [
        ("Phishing (Coercive/Urgent body)", "From: security@paypal-alert-security.net\nReply-To: attacker@hacker.io\nSubject: Account Locked\n\nVerify immediately at http://192.168.1.99/login to prevent permanent account suspension.", "SPAM"),
        ("Clean", "From: engineer@company.com\nSubject: Sprint Notes\n\nNotes from sprint planning meeting. All code reviews done.", "LEGITIMATE SAFE"),
        ("Spam/Promotional", "From: promo@win-big-lottery.com\nSubject: CONGRATULATIONS! You won $10,000!\n\nClaim your free cash prize now! 100% free discount winner bonus.", "PROMOTIONAL"),
    ]
    for label, raw_email, expected_cat in emails:
        resp = client.post("/api/analyze-email", json={"raw_email": raw_email})
        assert resp.status_code == 200, f"Failed on {label}"
        data = resp.json()
        assert data["email_category"] == expected_cat, f"Category mismatch on {label}: got {data['email_category']}"
        assert "explanation" in data
        assert "link_mismatch_matrix" in data
