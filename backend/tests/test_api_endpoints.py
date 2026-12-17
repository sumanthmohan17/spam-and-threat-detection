import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"

def test_brand_vault_endpoint():
    for endpoint in ["/api/brand-vault", "/api/brands", "/api/vault"]:
        response = client.get(endpoint)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 37, f"Expected 37 brands on {endpoint}, got {len(data)}"
        brand_names = [b["brand_name"] for b in data]
        assert "PayPal" in brand_names
        assert "Microsoft" in brand_names
        assert "Amazon" in brand_names
        assert "Shopify" in brand_names
        assert "eBay" in brand_names

def test_analyze_url_phishing():
    payload = {
        "url": "http://192.168.1.50/paypal-login/verify.php",
        "page_text": "Urgent password reset required immediately.",
        "phash_hex": "b865c79ecac39c41"
    }
    response = client.post("/api/analyze-url", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["verdict"] == "PHISHING"
    assert data["confidence_score"] >= 0.80
    assert data["visual_match"]["is_impersonation_detected"] is True
    assert "explanation" in data
    assert "reasoning" in data["explanation"]

def test_analyze_url_safe():
    payload = {
        "url": "https://www.google.com",
        "page_text": "Google Search"
    }
    response = client.post("/api/analyze-url", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["verdict"] == "SAFE"

def test_analyze_email_phishing():
    payload = {
        "raw_email": """From: support@paypal-alert-security.net
Reply-To: attacker@hacker.io
Subject: Immediate Action Required: Account Suspended

Your PayPal account has been locked. Verify immediately at http://192.168.1.99/login.
"""
    }
    response = client.post("/api/analyze-email", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["email_category"] in ["Phishing", "SPAM"]
    assert data["embedded_urls_scanned"] == 1
    assert len(data["url_analysis_results"]) == 1
    assert data["url_analysis_results"][0]["verdict"] == "PHISHING"

def test_compute_phash_endpoint():
    import io
    from PIL import Image
    
    # Create a simple test image in memory
    img = Image.new('RGB', (100, 100), color='red')
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='PNG')
    img_bytes = img_byte_arr.getvalue()

    response = client.post(
        "/api/compute-phash",
        files={"file": ("test_logo.png", img_bytes, "image/png")}
    )
    assert response.status_code == 200
    data = response.json()
    assert "phash_hex" in data
    assert data["phash_hex"] is not None
    assert len(data["phash_hex"]) == 16
    assert "visual_match" in data

def test_analyze_email_missing_headers_clean_response():
    # Email with zero headers, just plain text and a link
    payload = {
        "raw_email": "Urgent alert: Please sign into your account at http://example.com/login."
    }
    response = client.post("/api/analyze-email", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "email_category" in data
    assert "confidence_score" in data
    assert "parsed_headers" in data
    assert "embedded_urls_scanned" in data
    assert "explanation" in data


def test_analyze_official_meta_email_legitimate():
    payload = {
        "raw_email": """Authentication-Results: mx.google.com;
       dkim=pass header.i=@email.meta.com header.s=s2048-2022-q3 header.b=abc;
       spf=pass smtp.mailfrom=noreply@email.meta.com;
       dmarc=pass header.from=email.meta.com
From: "Meta" <noreply@email.meta.com>
Reply-To: noreply <noreply@account.meta.com>
Subject: We updated you to a Meta Account on Facebook
MIME-Version: 1.0
Content-Transfer-Encoding: quoted-printable
Content-Type: text/html; charset="UTF-8"

<html><body>
<p>Your Meta Account is here. Unlock convenient login and manage settings.</p>
<a href=3D"https://www.meta.com/account/">Discover Meta Accounts</a>
</body></html>
"""
    }
    response = client.post("/api/analyze-email", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["email_category"] == "LEGITIMATE SAFE"
    assert data["primary_text_verdict"] == "LEGITIMATE SAFE"
    assert data["probabilities"]["Legitimate"] >= 0.85
    assert data["has_malicious_link"] is False
    assert data["email_telemetry"]["sender_verification"]["is_whitelisted"] is True
    assert data["email_telemetry"]["sender_verification"]["brand_spoofing_anomaly"] is False


def test_analyze_official_linkedin_job_alert_legitimate():
    payload = {
        "raw_email": """Authentication-Results: mx.google.com;
       dkim=pass header.i=@linkedin.com header.s=d2048-202308-00 header.b=abc;
       spf=pass smtp.mailfrom=bounce@bounce.linkedin.com;
       dmarc=pass header.from=linkedin.com
From: LinkedIn <jobs-noreply@linkedin.com>
Subject: New jobs similar to Java Backend developer at CGI
MIME-Version: 1.0
Content-Type: text/html; charset="UTF-8"

<html><body>
<p>Jobs similar to Java Backend developer at CGI</p>
<a href="https://www.linkedin.com/comm/jobs/view/4460986436/">Software Engineer - Java Apple · Bengaluru</a>
</body></html>
"""
    }
    response = client.post("/api/analyze-email", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["email_category"] == "LEGITIMATE SAFE"
    assert data["primary_text_verdict"] == "LEGITIMATE SAFE"
    assert data["has_deceptive_link"] is False
    assert data["has_malicious_link"] is False
    assert data["probabilities"]["Legitimate"] >= 0.90
    assert data["explanation"]["recommended_action"] == "SAFE TO PROCEED"


