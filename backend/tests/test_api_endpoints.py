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
        "phash_hex": "8f0f0f0f0f0f0f0f"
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

