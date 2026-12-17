import time
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.modules import auth_service


def test_password_hashing_and_verification():
    hashed = auth_service.hash_password("SuperSecret123!")
    assert hashed.startswith("pbkdf2_sha256$")
    assert "SuperSecret123!" not in hashed
    assert auth_service.verify_password("SuperSecret123!", hashed) is True
    assert auth_service.verify_password("WrongPassword", hashed) is False
    assert auth_service.verify_password("SuperSecret123!", "malformed_hash") is False


def test_auth_service_signup_verification_and_login_lifecycle(tmp_path, monkeypatch):
    db_path = tmp_path / "test_users.db"
    sent_codes = []

    def fake_send_smtp(to_email, code):
        sent_codes.append((to_email, code))
        return True, f"Mock sent to {to_email}"

    monkeypatch.setattr(auth_service, "send_smtp_email", fake_send_smtp)

    # Invalid & disposable emails rejected
    ok, code, _, _ = auth_service.register_user("bad-email", "secret123", db_path=db_path)
    assert not ok and code == 400
    ok, code, _, _ = auth_service.register_user("temp@mailinator.com", "secret123", db_path=db_path)
    assert not ok and code == 400
    ok, code, _, _ = auth_service.register_user("a@b.com", "123", db_path=db_path)
    assert not ok and code == 400

    # Start registration (sends email code, does not activate user yet)
    ok, code, _, reg_data = auth_service.register_user("Analyst@Defense.AI", "pass1234", db_path=db_path)
    assert ok and code == 202
    assert reg_data["requires_verification"] is True
    assert reg_data["auth_token"] is None
    assert len(sent_codes) == 1
    sent_email, sent_code = sent_codes[0]
    assert sent_email == "analyst@defense.ai"

    # Unverified user cannot log in yet
    ok, code, _, _ = auth_service.authenticate_user("analyst@defense.ai", "pass1234", db_path=db_path)
    assert not ok and code == 401

    # Wrong code rejected
    wrong_code = "000000" if sent_code != "000000" else "999999"
    ok, code, _, _ = auth_service.verify_registration("analyst@defense.ai", wrong_code, db_path=db_path)
    assert not ok and code == 400

    # Resend code works
    ok, code, _, _ = auth_service.resend_registration_code("analyst@defense.ai", db_path=db_path)
    assert ok and code == 200
    assert len(sent_codes) == 2
    latest_code = sent_codes[-1][1]

    # Correct code activates account & creates session
    ok, code, _, verify_data = auth_service.verify_registration("analyst@defense.ai", latest_code, db_path=db_path)
    assert ok and code == 201
    assert verify_data["email"] == "analyst@defense.ai"
    assert verify_data["auth_token"].startswith("def_sec_")

    # Duplicate registration rejected
    ok, code, _, _ = auth_service.register_user("analyst@defense.ai", "otherpass", db_path=db_path)
    assert not ok and code == 409

    # Wrong password rejected
    ok, code, _, _ = auth_service.authenticate_user("analyst@defense.ai", "wrongpass", db_path=db_path)
    assert not ok and code == 401

    # Regular sign in works with Email + Password only
    ok, code, _, login_session = auth_service.authenticate_user("ANALYST@defense.ai", "pass1234", db_path=db_path)
    assert ok and code == 200
    token = login_session["auth_token"]

    # Session verification & revocation
    user_info = auth_service.get_user_by_token(token, db_path=db_path)
    assert user_info is not None and user_info["email"] == "analyst@defense.ai"
    assert auth_service.revoke_session_token(token, db_path=db_path) is True
    assert auth_service.get_user_by_token(token, db_path=db_path) is None


def test_smtp_failure_blocks_unverified_signup(tmp_path, monkeypatch):
    db_path = tmp_path / "smtp_fail_users.db"
    monkeypatch.setattr(auth_service, "send_smtp_email", lambda to_email, code: (False, "SMTP not configured"))

    ok, code, msg, _ = auth_service.register_user("real@company.com", "pass1234", db_path=db_path)
    assert not ok and code == 503
    assert "SMTP" in msg

    # Ensure no pending registration or user was persisted
    with auth_service._get_connection(db_path) as conn:
        assert conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0
        assert conn.execute("SELECT COUNT(*) FROM pending_registrations").fetchone()[0] == 0


def test_expired_verification_and_expired_session_rejected(tmp_path, monkeypatch):
    db_path = tmp_path / "expired_users.db"
    sent_codes = []
    monkeypatch.setattr(auth_service, "send_smtp_email", lambda to_email, code: (sent_codes.append(code) or True, "ok"))

    ok, _, _, _ = auth_service.register_user("exp@defense.ai", "pass1234", db_path=db_path)
    assert ok

    with auth_service._get_connection(db_path) as conn:
        conn.execute(
            "UPDATE pending_registrations SET expires_at = ? WHERE email = ?",
            (time.time() - 10, "exp@defense.ai"),
        )
        conn.commit()

    ok, code, _, _ = auth_service.verify_registration("exp@defense.ai", sent_codes[0], db_path=db_path)
    assert not ok and code == 400

    # Re-register and verify, then expire session
    sent_codes.clear()
    ok, _, _, _ = auth_service.register_user("exp@defense.ai", "pass1234", db_path=db_path)
    assert ok
    ok, _, _, session = auth_service.verify_registration("exp@defense.ai", sent_codes[0], db_path=db_path)
    assert ok
    token_hash = auth_service._hash_token(session["auth_token"])
    with auth_service._get_connection(db_path) as conn:
        conn.execute("UPDATE sessions SET expires_at = ? WHERE token_hash = ?", (time.time() - 10, token_hash))
        conn.commit()

    assert auth_service.get_user_by_token(session["auth_token"], db_path=db_path) is None


def test_auth_api_endpoints_and_extension_routes(tmp_path, monkeypatch):
    db_path = tmp_path / "api_users.db"
    monkeypatch.setattr(auth_service, "DEFAULT_DB_PATH", db_path)
    sent_codes = []
    monkeypatch.setattr(auth_service, "send_smtp_email", lambda to_email, code: (sent_codes.append(code) or True, "ok"))

    client = TestClient(app)

    # Start registration
    reg_res = client.post(
        "/api/auth/register",
        json={"email": "operator@defense.ai", "password": "MyPassword99", "remember_me": True},
    )
    assert reg_res.status_code == 202
    reg_data = reg_res.json()
    assert reg_data["success"] is True
    assert reg_data["requires_verification"] is True
    assert reg_data["auth_token"] is None
    assert len(sent_codes) == 1

    # Resend code
    resend_res = client.post("/api/auth/resend-verification", json={"email": "operator@defense.ai"})
    assert resend_res.status_code == 200
    assert len(sent_codes) == 2

    # Verify registration
    verify_res = client.post(
        "/api/auth/verify-registration",
        json={"email": "operator@defense.ai", "code": sent_codes[-1]},
    )
    assert verify_res.status_code == 201
    verify_data = verify_res.json()
    assert verify_data["success"] is True
    assert verify_data["auth_token"].startswith("def_sec_")

    # Duplicate registration fails with 409
    dup_res = client.post(
        "/api/auth/register",
        json={"email": "operator@defense.ai", "password": "MyPassword99"},
    )
    assert dup_res.status_code == 409

    # Wrong password returns 401
    bad_login = client.post(
        "/api/auth/login",
        json={"email": "operator@defense.ai", "password": "WrongPassword"},
    )
    assert bad_login.status_code == 401

    # Valid login returns 200 and token (Email + Password only)
    good_login = client.post(
        "/api/auth/login",
        json={"email": "operator@defense.ai", "password": "MyPassword99", "remember_me": False},
    )
    assert good_login.status_code == 200
    token = good_login.json()["auth_token"]

    # /auth/me fails without token and succeeds with token
    assert client.get("/api/auth/me").status_code == 401
    me_res = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    me_data = me_res.json()
    assert me_data["authenticated"] is True
    assert me_data["email"] == "operator@defense.ai"
    assert isinstance(me_data["user_id"], int)
    assert isinstance(me_data["created_at"], float)
    assert isinstance(me_data["session_expires_at"], float)

    # Logout revokes token
    logout_res = client.post("/api/auth/logout", headers={"Authorization": f"Bearer {token}"})
    assert logout_res.status_code == 200
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"}).status_code == 401

    # Chrome extension / public scan & health endpoints remain accessible without auth
    assert client.get("/api/health").status_code == 200
    assert client.get("/api/brand-vault").status_code == 200
