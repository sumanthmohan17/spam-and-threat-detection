import time
import secrets
import smtplib
import ssl
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import parseaddr
from typing import Dict, Any, Optional, Tuple
from backend.app.config import settings

logger = logging.getLogger(__name__)

# In-memory store for active OTPs
# Key: email (lowercased), Value: dict
_OTP_STORE: Dict[str, Dict[str, Any]] = {}

OTP_EXPIRY_SECONDS = 300  # 5 minutes
MAX_ATTEMPTS = 5


def generate_otp_code() -> str:
    """Generate a cryptographically secure 6-digit numeric OTP."""
    code = secrets.randbelow(900000) + 100000
    return str(code)


def format_otp_email(email: str, otp_code: str) -> Tuple[str, str]:
    """Return (plain_text, html_body) for the 2FA verification email."""
    plain_text = (
        f"Unified Threat Defense Command Center\n\n"
        f"Your 2FA Security Verification Code is: {otp_code}\n\n"
        f"This code will expire in 5 minutes.\n"
        f"If you did not initiate this authentication request, please immediately contact your security operations team."
    )

    html_body = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>Security Verification Code</title>
</head>
<body style="margin: 0; padding: 0; background-color: #0b0f19; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #f1f5f9;">
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background-color: #0b0f19; padding: 40px 15px;">
    <tr>
      <td align="center">
        <table role="presentation" width="100%" style="max-width: 520px; background: #131b2e; border: 1px solid #1e293b; border-radius: 18px; overflow: hidden; box-shadow: 0 20px 40px rgba(0,0,0,0.5);">
          <!-- Header Bar -->
          <tr>
            <td style="padding: 32px 36px 20px 36px; text-align: center; border-bottom: 1px solid #1e293b; background: linear-gradient(180deg, #18223c 0%, #131b2e 100%);">
              <div style="display: inline-block; width: 48px; height: 48px; line-height: 48px; border-radius: 14px; background: rgba(99, 102, 241, 0.15); border: 1px solid rgba(99, 102, 241, 0.4); text-align: center; font-size: 24px;">
                🛡️
              </div>
              <h1 style="margin: 14px 0 4px 0; font-size: 19px; font-weight: 700; color: #ffffff; letter-spacing: -0.02em;">
                Threat Command Center
              </h1>
              <p style="margin: 0; font-size: 12px; color: #94a3b8; font-weight: 500;">
                Identity Verification &amp; Two-Factor Authentication
              </p>
            </td>
          </tr>

          <!-- Main Body -->
          <tr>
            <td style="padding: 32px 36px;">
              <p style="margin: 0 0 16px 0; font-size: 13.5px; line-height: 1.6; color: #cbd5e1;">
                Hello Operator,
              </p>
              <p style="margin: 0 0 24px 0; font-size: 13.5px; line-height: 1.6; color: #cbd5e1;">
                A sign-in request was initiated for your analyst account (<strong style="color: #818cf8;">{email}</strong>). Use the one-time passcode below to verify your session:
              </p>

              <!-- OTP Display Box -->
              <div style="background: #0f172a; border: 1px solid #312e81; border-radius: 14px; padding: 22px 16px; text-align: center; margin: 0 0 24px 0;">
                <div style="font-size: 11px; text-transform: uppercase; letter-spacing: 0.12em; color: #818cf8; font-weight: 700; margin-bottom: 8px;">
                  Your 6-Digit Passcode
                </div>
                <div style="font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, Courier, monospace; font-size: 34px; font-weight: 800; letter-spacing: 0.28em; color: #60a5fa; text-shadow: 0 0 16px rgba(96, 165, 250, 0.35);">
                  {otp_code}
                </div>
                <div style="font-size: 11px; color: #64748b; margin-top: 8px;">
                  Expires in <strong style="color: #cbd5e1;">5 minutes</strong>
                </div>
              </div>

              <div style="background: rgba(239, 68, 68, 0.08); border-left: 3px solid #ef4444; border-radius: 6px; padding: 10px 14px; margin-bottom: 20px;">
                <p style="margin: 0; font-size: 11.5px; color: #fca5a5; line-height: 1.5;">
                  <strong>Security Advisory:</strong> Never share this verification code with anyone. Operations staff will never ask for your 2FA token.
                </p>
              </div>

              <p style="margin: 0; font-size: 12px; color: #64748b; line-height: 1.5;">
                If you did not attempt to sign in, someone may know your password. Please immediately notify your security administrator.
              </p>
            </td>
          </tr>

          <!-- Footer -->
          <tr>
            <td style="padding: 16px 36px 24px 36px; text-align: center; border-top: 1px solid #1e293b; background: #0b0f19;">
              <p style="margin: 0; font-size: 10.5px; color: #475569; font-family: 'SFMono-Regular', Consolas, monospace;">
                Zero-Trust Defense Gateway · TLS 256-Bit Protection
              </p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""

    return plain_text, html_body


def send_smtp_email(to_email: str, otp_code: str) -> Tuple[bool, str]:
    """
    Attempt to send email via SMTP server configured in settings.
    Returns (success: bool, info_message: str).
    """
    smtp_host = settings.SMTP_HOST
    smtp_port = settings.SMTP_PORT
    smtp_user = settings.SMTP_USER
    smtp_password = settings.SMTP_PASSWORD
    from_addr = settings.SMTP_FROM or smtp_user or "noreply@threat-defense.ai"

    # Check if credentials are configured
    if not smtp_user or not smtp_password:
        return False, "SMTP credentials not configured in .env. Please set SMTP_USER and SMTP_PASSWORD (e.g. Gmail address and Google App Password) to send live verification emails."

    plain_text, html_body = format_otp_email(to_email, otp_code)
    envelope_from = parseaddr(from_addr)[1] or from_addr

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"Your Verification Code: {otp_code} - Threat Defense Gateway"
    msg["From"] = from_addr
    msg["To"] = to_email

    part1 = MIMEText(plain_text, "plain")
    part2 = MIMEText(html_body, "html")
    msg.attach(part1)
    msg.attach(part2)

    try:
        if smtp_port == 465:
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL(smtp_host, smtp_port, context=context, timeout=10) as server:
                server.login(smtp_user, smtp_password)
                server.sendmail(envelope_from, [to_email], msg.as_string())
        else:
            with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
                if settings.SMTP_USE_TLS:
                    context = ssl.create_default_context()
                    server.starttls(context=context)
                server.login(smtp_user, smtp_password)
                server.sendmail(envelope_from, [to_email], msg.as_string())

        logger.info(f"[OTP Service] Successfully dispatched OTP email to {to_email} via SMTP {smtp_host}")
        return True, f"OTP dispatched to {to_email} via {smtp_host}"
    except Exception as exc:
        logger.error(f"[OTP Service] SMTP delivery failed to {to_email}: {exc}")
        return False, f"SMTP dispatch failed: {str(exc)}"


def create_and_dispatch_otp(email: str) -> Dict[str, Any]:
    """
    Generate an OTP, store it in memory, and dispatch it via SMTP (or fallback).
    """
    clean_email = email.strip().lower()
    code = generate_otp_code()
    now = time.time()

    # Store OTP record
    _OTP_STORE[clean_email] = {
        "code": code,
        "created_at": now,
        "expires_at": now + OTP_EXPIRY_SECONDS,
        "attempts": 0,
        "verified": False,
    }

    print(f"\n==================================================")
    print(f"[SECURITY 2FA GATEWAY] Generated OTP for: {clean_email}")
    print(f"[SECURITY 2FA GATEWAY] Verification Code: {code}")
    print(f"[SECURITY 2FA GATEWAY] Valid for: 5 minutes")
    print(f"==================================================\n")

    dispatched_via_smtp, info_message = send_smtp_email(clean_email, code)

    if dispatched_via_smtp:
        return {
            "email": clean_email,
            "dispatched_via_smtp": True,
            "delivery_channel": "smtp",
            "expires_in_seconds": OTP_EXPIRY_SECONDS,
            "message": f"Verification code sent to {clean_email} via SMTP.",
            "notification_otp": None,
        }
    else:
        # Option 2: Browser Desktop Push Notification
        return {
            "email": clean_email,
            "dispatched_via_smtp": False,
            "delivery_channel": "browser_push",
            "expires_in_seconds": OTP_EXPIRY_SECONDS,
            "message": "Desktop 2FA notification dispatched to your workstation.",
            "notification_otp": code,
        }


def verify_otp_code(email: str, user_code: str) -> Tuple[bool, str, Optional[str]]:
    """
    Validate provided OTP code against stored record.
    Returns (is_valid: bool, error_or_success_message: str, auth_token: Optional[str]).
    """
    clean_email = email.strip().lower()
    clean_code = user_code.strip()

    record = _OTP_STORE.get(clean_email)
    if not record:
        return False, "No active verification code found for this email. Please request a new code.", None

    now = time.time()
    if now > record["expires_at"]:
        _OTP_STORE.pop(clean_email, None)
        return False, "Verification code has expired. Please request a new code.", None

    if record["attempts"] >= MAX_ATTEMPTS:
        _OTP_STORE.pop(clean_email, None)
        return False, "Maximum verification attempts exceeded. Please request a new code.", None

    record["attempts"] += 1

    # Constant-time comparison
    if secrets.compare_digest(record["code"], clean_code):
        record["verified"] = True
        # Generate authenticated session token
        auth_token = f"def_sec_{secrets.token_hex(24)}"
        _OTP_STORE.pop(clean_email, None)
        return True, "Verification successful. Authenticated session created.", auth_token

    remaining = MAX_ATTEMPTS - record["attempts"]
    return False, f"Invalid verification code. {remaining} attempt(s) remaining.", None
