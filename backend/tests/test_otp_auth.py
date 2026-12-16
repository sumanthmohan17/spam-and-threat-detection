import pytest
from backend.app.modules.otp_service import (
    generate_otp_code,
    create_and_dispatch_otp,
    verify_otp_code,
    _OTP_STORE
)

def test_generate_otp_code():
    code = generate_otp_code()
    assert len(code) == 6
    assert code.isdigit()

def test_otp_lifecycle():
    email = "test.operator@defense.ai"
    result = create_and_dispatch_otp(email)
    assert result["email"] == email
    assert result["expires_in_seconds"] == 300
    assert email in _OTP_STORE

    stored_code = _OTP_STORE[email]["code"]

    # Test invalid code
    valid, msg, token = verify_otp_code(email, "000000" if stored_code != "000000" else "999999")
    assert not valid
    assert token is None

    # Test valid code
    valid, msg, token = verify_otp_code(email, stored_code)
    assert valid
    assert token is not None
    assert token.startswith("def_sec_")
    assert email not in _OTP_STORE  # Cleaned up after successful verification
