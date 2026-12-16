import pytest
from datetime import datetime, timezone, timedelta
from backend.app.modules.domain_age import (
    extract_base_domain,
    calculate_age_in_days,
    check_domain_age,
    get_mock_domain_age
)

def test_get_mock_domain_age_helper():
    # Test Case 1: Brand-new 2-day-old phishing simulation
    res_chase = get_mock_domain_age("chase.top")
    assert res_chase is not None
    assert res_chase["age_in_days"] == 2
    assert res_chase["source"] == "Sandbox Simulation Engine"

    res_login = get_mock_domain_age("login-update.com")
    assert res_login is not None
    assert res_login["age_in_days"] == 2

    # Test Case 2: Suspicious 12-day-old simulation
    res_paypa1 = get_mock_domain_age("paypa1.net")
    assert res_paypa1 is not None
    assert res_paypa1["age_in_days"] == 12
    assert res_paypa1["source"] == "Sandbox Simulation Engine"

    res_sec = get_mock_domain_age("security-alert-center.org")
    assert res_sec is not None
    assert res_sec["age_in_days"] == 12

    # Non-test domains safely fall back to None
    assert get_mock_domain_age("google.com") is None
    assert get_mock_domain_age("amazon.in") is None

@pytest.mark.asyncio
async def test_check_domain_age_mock_simulation():
    # chase.top forced to 2 days
    res = await check_domain_age("http://chase.top/signin")
    assert res["age_in_days"] == 2
    assert res["is_nrd"] is True
    assert res["risk_level"] == "CRITICAL"
    assert res["source"] == "Sandbox Simulation Engine"

    # paypa1 forced to 12 days
    res2 = await check_domain_age("https://paypa1.xyz/account")
    assert res2["age_in_days"] == 12
    assert res2["is_nrd"] is True
    assert res2["risk_level"] == "CRITICAL"
    assert res2["source"] == "Sandbox Simulation Engine"

def test_extract_base_domain():
    # Regular domain with subdomain
    res = extract_base_domain("https://subdomain.paypal-verify.com/login?token=abc")
    assert res["domain"] == "paypal-verify.com"
    assert res["is_ip"] is False

    # Raw IP host
    res_ip = extract_base_domain("http://192.168.1.50/paypal-verify/login.php")
    assert res_ip["domain"] == "192.168.1.50"
    assert res_ip["is_ip"] is True

    # Bare domain with port
    res_port = extract_base_domain("example.org:8080/path")
    assert res_port["domain"] == "example.org"
    assert res_port["is_ip"] is False

def test_calculate_age_in_days():
    now = datetime.now(timezone.utc)
    # 15 days ago -> 15 days
    creation = now - timedelta(days=15)
    days = calculate_age_in_days(creation)
    assert days == 15

    # Edge cases
    assert calculate_age_in_days(None) is None
    assert calculate_age_in_days("invalid") is None

@pytest.mark.asyncio
async def test_check_domain_age_raw_ip():
    res = await check_domain_age("http://192.168.1.50/login.php")
    assert res["is_ip"] is True
    assert res["is_nrd"] is True
    assert res["risk_level"] == "CRITICAL"
    assert res["age_formatted"] == "Raw IP Host"

@pytest.mark.asyncio
async def test_check_domain_age_mock_nrd():
    res = await check_domain_age("http://app1e-id-verification-account.xyz/login")
    assert res["is_nrd"] is True
    assert res["risk_level"] == "CRITICAL"
    assert res["age_in_days"] == 12

@pytest.mark.asyncio
async def test_check_domain_age_mock_established():
    res = await check_domain_age("https://github.com/torvalds/linux")
    assert res["is_nrd"] is False
    assert res["risk_level"] == "SAFE"
    assert res["age_in_days"] >= 365

