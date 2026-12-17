import pytest
from backend.app.modules.url_extractor import extract_url_features, calculate_shannon_entropy, is_ip_address

def test_is_ip_address():
    assert is_ip_address("192.168.1.1") is True
    assert is_ip_address("10.0.0.255") is True
    assert is_ip_address("google.com") is False
    assert is_ip_address("paypal-verify.account.com") is False

def test_calculate_shannon_entropy():
    # Constant string has entropy 0
    assert calculate_shannon_entropy("aaaaa") == 0.0
    # High entropy string
    high_ent = calculate_shannon_entropy("a8f9z1k2x7q0m3p")
    assert high_ent > 3.0

def test_extract_url_features_suspicious():
    suspicious_url = "http://192.168.1.1/login.php?user=admin&token=xyz@bit.ly"
    feats = extract_url_features(suspicious_url)

    assert feats["uses_ip"] == 1
    assert feats["is_https"] == 0
    assert feats["special_char_count"] >= 3
    assert feats["url_length"] > 30
    assert feats["entropy"] > 3.0

def test_extract_url_features_legitimate():
    legit_url = "https://www.google.com/search?q=cybersecurity"
    feats = extract_url_features(legit_url)

    assert feats["uses_ip"] == 0
    assert feats["is_https"] == 1
    assert feats["is_shortened"] == 0
    assert feats["domain"] == "google.com"
    assert feats["is_official_domain"] is True

def test_typosquatting_and_tlds():
    typo_url = "http://paypa1-security-update.xyz/verify.php"
    feats = extract_url_features(typo_url)

    assert feats["is_typosquatted"] == 1
    assert feats["is_high_risk_tld"] == 1
    assert feats["target_brand"] == "paypal"
    assert feats["is_official_domain"] is False

def test_subdomain_brand_nesting():
    nested_url = "https://paypal.com.verify-user-token.click/login"
    feats = extract_url_features(nested_url)

    assert feats["is_subdomain_nested"] == 1
    assert feats["is_high_risk_tld"] == 1
    assert feats["is_official_domain"] is False


def test_enriched_lexical_url_features_and_free_host():
    free_host_phish = "https://service-mitld-8841.firebaseapp.com/login?token=abc"
    feats = extract_url_features(free_host_phish)
    assert feats["is_free_host"] == 1
    assert feats["digit_count"] >= 4
    assert feats["digit_ratio"] > 0.0
    assert feats["letter_ratio"] > 0.0
    assert feats["domain_entropy"] > 2.5
    assert feats["query_length"] == len("token=abc")
    assert feats["tld_length"] == len("com")
    assert feats["has_www"] == 0

    legit_www = "https://www.google.com/search?q=phishing"
    feats_legit = extract_url_features(legit_www)
    assert feats_legit["has_www"] == 1
    assert feats_legit["is_free_host"] == 0
    assert feats_legit["is_high_authority"] is True


