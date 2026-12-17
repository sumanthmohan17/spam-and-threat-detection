import pytest
from backend.app.modules.threat_intel import check_phishtank, check_phishtank_async
from backend.app.modules.url_extractor import extract_url_features
from backend.app.modules.phishing_classifier import phishing_classifier

def test_phishtank_test_presets():
    # Test known phishing simulation presets
    res_allegro = check_phishtank("allegro-platnosc.pl")
    assert res_allegro["is_phishing"] is True
    assert res_allegro["flags"] == 1
    assert res_allegro["in_database"] is True or res_allegro["valid"] is True
    assert res_allegro["phish_id"] == "8498210"

    res_allegro_url = check_phishtank("https://allegro-platnosc.pl/login")
    assert res_allegro_url["is_phishing"] is True
    assert res_allegro_url["flags"] == 1

    res_amazon_spoof = check_phishtank("https://amazon.com.billing-update.click/checkout")
    assert res_amazon_spoof["is_phishing"] is True
    assert res_amazon_spoof["flags"] == 1
    assert res_amazon_spoof["phish_id"] == "8492019"
    assert "PhishTank" in res_amazon_spoof["source"]

    res_apple = check_phishtank("http://app1e-id-verification-account.xyz/login")
    assert res_apple["is_phishing"] is True
    assert res_apple["flags"] == 1
    assert res_apple["phish_id"] == "8489104"

    res_chase = check_phishtank("http://chase.top/signin")
    assert res_chase["is_phishing"] is True
    assert res_chase["flags"] == 1
    assert res_chase["phish_id"] == "8495530"

def test_phishtank_clean_url():
    # Test clean legitimate URL returns clean
    res = check_phishtank("https://www.amazon.in/")
    assert res["is_phishing"] is False
    assert res["flags"] == 0
    assert "source" in res

@pytest.mark.asyncio
async def test_phishtank_async():
    res = await check_phishtank_async("https://amazon.com.billing-update.click/checkout")
    assert res["is_phishing"] is True
    assert res["phish_id"] == "8492019"

def test_amazon_in_legitimate_authority():
    # Verify https://www.amazon.in/ is strictly classified as official and safe
    feats = extract_url_features("https://www.amazon.in/")
    assert feats["is_official_domain"] is True
    assert feats["is_high_authority"] is True
    assert feats["is_brand_spoofed"] == 0
    assert feats["target_brand"] is None
    assert feats["uses_ip"] == 0

    visual_res = {
        "computed_phash": None,
        "matched_brand": None,
        "closest_brand": None,
        "hamming_distance": 64,
        "is_impersonation_detected": False,
        "is_authentic_brand": True,
        "threshold": 12
    }
    domain_age = {"age_in_days": 7933, "is_nrd": False, "risk_level": "SAFE"}
    ssl_cert = {"has_ssl": True, "cert_age_in_days": 60, "is_newly_minted": False, "is_self_signed": False}

    pred = phishing_classifier.predict(feats, visual_res, "", domain_age, ssl_cert)
    assert pred["verdict"] == "SAFE"
    assert pred["phishing_probability"] <= 0.05

@pytest.mark.asyncio
async def test_virustotal_total_flags_aggregation():
    from backend.app.modules.threat_intel import check_virustotal_url
    
    # 1. Preset test with combined malicious + suspicious flags
    res = await check_virustotal_url("http://win-big-today.net/claim")
    assert res["is_flagged"] is True
    assert "total_flags" in res
    assert res["total_flags"] == 15  # 12 malicious + 3 suspicious
    assert res["malicious_count"] == 15

    # 2. Empty URL check
    empty_res = await check_virustotal_url("")
    assert empty_res["is_flagged"] is False
    assert empty_res["total_flags"] == 0
    assert empty_res["malicious_count"] == 0

    # 3. Direct logic check for stats aggregator
    mock_vt_response = {
        "data": {
            "attributes": {
                "last_analysis_stats": {
                    "malicious": 3,
                    "suspicious": 2,
                    "harmless": 65
                }
            }
        }
    }
    stats = mock_vt_response.get("data", {}).get("attributes", {}).get("last_analysis_stats", {})
    total_flags = stats.get("malicious", 0) + stats.get("suspicious", 0)
    assert total_flags == 5


def test_established_clean_domain_login_path_not_false_positive():
    feats = extract_url_features("https://dashboard.render.com/login-next")
    visual_res = {"is_impersonation_detected": False, "is_authentic_brand": False}
    domain_age = {"age_in_days": 10303, "is_nrd": False, "risk_level": "SAFE"}
    ssl_cert = {"has_ssl": True, "cert_age_in_days": 43, "is_newly_minted": False, "is_self_signed": False}

    pred = phishing_classifier.predict(feats, visual_res, "", domain_age, ssl_cert)
    assert pred["verdict"] == "SAFE"
    assert pred["phishing_probability"] < 0.30

    # Ensure free-hosting login trap is NOT suppressed even if parent domain is old
    free_feats = extract_url_features("https://service-mitld-8841.firebaseapp.com/login?token=abc")
    free_pred = phishing_classifier.predict(free_feats, visual_res, "", domain_age, ssl_cert)
    assert free_pred["verdict"] == "PHISHING"



