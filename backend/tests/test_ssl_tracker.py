import pytest
from backend.app.modules.ssl_tracker import (
    extract_hostname,
    get_ssl_certificate_sync,
    inspect_ssl_certificate
)

def test_extract_hostname():
    assert extract_hostname("https://www.google.com/search?q=test") == "www.google.com"
    assert extract_hostname("http://example.org:8443/login") == "example.org"
    assert extract_hostname("paypa1.xyz") == "paypa1.xyz"
    assert extract_hostname("") == ""

def test_ssl_certificate_mock_simulation():
    # Test Case 1: Brand-new 2-day-old phishing simulation
    res_chase = get_ssl_certificate_sync("chase.top")
    assert res_chase["has_ssl"] is True
    assert res_chase["cert_age_in_days"] == 2
    assert res_chase["is_newly_minted"] is True
    assert res_chase["risk_level"] == "HIGH"
    assert res_chase["issuer_organization"] == "Let's Encrypt"
    assert res_chase["source"] == "Sandbox Simulation Engine"

    # Test Case 2: Suspicious 5-day-old simulation
    res_paypa1 = get_ssl_certificate_sync("paypa1.net")
    assert res_paypa1["has_ssl"] is True
    assert res_paypa1["cert_age_in_days"] == 5
    assert res_paypa1["is_newly_minted"] is True
    assert res_paypa1["risk_level"] == "HIGH"
    assert res_paypa1["issuer_organization"] == "ZeroSSL"

def test_ssl_certificate_invalid_or_offline_host():
    # Non-existent invalid host should handle gracefully without crashing
    res = get_ssl_certificate_sync("invalid-offline-host-12345.nonexistent")
    assert res["has_ssl"] is False
    assert res["cert_age_in_days"] is None
    assert "summary" in res

def test_ssl_certificate_live_google():
    # Real live SSL connection using native python ssl and socket
    res = get_ssl_certificate_sync("google.com", timeout=4.0)
    assert res["has_ssl"] is True
    assert res["cert_age_in_days"] is not None
    assert res["cert_age_in_days"] >= 0
    assert res["not_before"] is not None
    assert "Google" in (res["issuer_organization"] or "") or "GTS" in (res["issuer_common_name"] or "")
    assert res["source"] == "Native Python SSL/TLS Engine"

@pytest.mark.asyncio
async def test_inspect_ssl_certificate_async():
    res = await inspect_ssl_certificate("https://chase.top/auth")
    assert res["has_ssl"] is True
    assert res["cert_age_in_days"] == 2
    assert res["is_newly_minted"] is True

