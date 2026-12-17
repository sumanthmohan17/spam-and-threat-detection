import pytest
from backend.app.modules.email_parser import parse_email_content, extract_urls_from_text, extract_links_from_email
from backend.app.modules.email_classifier import email_classifier

def test_extract_urls_from_text():
    sample_text = "Please verify your account at http://phishing-site.com/login and check https://google.com."
    urls = extract_links_from_email(sample_text)
    assert len(urls) == 2
    assert "http://phishing-site.com/login" in urls
    assert "https://google.com" in urls

    urls_alias = extract_urls_from_text(sample_text)
    assert urls == urls_alias

def test_parse_email_content_phishing():
    raw_email = """From: security@bank-alert.com
Reply-To: attacker@hacker.ru
Subject: URGENT: Account Suspended

Action Required: Your online banking account has been temporarily suspended due to unauthorized access.
Please verify your credentials immediately at http://192.168.1.100/verify.php to restore access.
"""
    parsed = parse_email_content(raw_email)

    assert parsed["subject"] == "URGENT: Account Suspended"
    assert parsed["from_reply_mismatch"] == 1
    assert parsed["urgency_score"] > 0.3
    assert len(parsed["extracted_urls"]) == 1
    assert parsed["extracted_urls"][0] == "http://192.168.1.100/verify.php"

def test_parse_email_content_legitimate():
    raw_email = """From: team@company.com
Subject: Sprint Review Notes

Hi team, here are the meeting notes from today's engineering sprint review.
"""
    parsed = parse_email_content(raw_email)

    assert parsed["from_reply_mismatch"] == 0
    assert parsed["urgency_score"] == 0.0
    assert len(parsed["extracted_urls"]) == 0

def test_parse_email_suspicious_sender():
    raw_email = """From: security-dept@suspicious-domain.com
Subject: Notice: Suspicious Login Detected

Please confirm your login immediately.
"""
    parsed = parse_email_content(raw_email)

    assert parsed["suspicious_sender_domain"] == 1
    pred = email_classifier.predict(parsed, [])
    assert pred["category"] == "Phishing"
    assert pred["signals"]["suspicious_sender_domain"] is True
    # Check that classification_vectors flips Phishing Infiltration to critical
    phish_vec = next(v for v in pred["classification_vectors"] if v["label"] == "Phishing Infiltration")
    assert phish_vec["badge"] == "CRITICAL RISK"
    assert phish_vec["is_active"] is True

def test_parse_email_malware_attachment():
    raw_email = """From: billing@vendor-corp.com
Subject: Overdue Invoice Payment
Attachment: Invoice_October_2026.pdf.exe

Please find the attached invoice executable file.
"""
    parsed = parse_email_content(raw_email)

    assert parsed["has_suspicious_attachment"] == 1
    pred = email_classifier.predict(parsed, [])
    assert pred["category"] == "Malware"
    malware_vec = next(v for v in pred["classification_vectors"] if v["label"] == "Malware Delivery")
    assert malware_vec["badge"] == "CRITICAL THREAT"
    assert malware_vec["is_active"] is True

def test_parse_email_missing_headers_and_malformed():
    # Test Case 1: Plain body text without any headers
    plain_text = "Hey John, please check out the document at http://192.168.1.1/doc.pdf."
    parsed = parse_email_content(plain_text)
    assert parsed["body"] is not None
    assert parsed["subject"] == ""
    assert parsed["from"] == ""
    assert len(parsed["extracted_urls"]) == 1
    assert parsed["extracted_urls"][0] == "http://192.168.1.1/doc.pdf"

    # Test Case 2: Malformed headers with empty keys and unusual colons
    malformed = """:::
From: 
Subject: 
: Empty header key
X-Custom-Data: value1:value2:value3
Just body text without empty line break
http://example.com/test
"""
    parsed2 = parse_email_content(malformed)
    assert isinstance(parsed2, dict)
    assert "headers" in parsed2
    assert "extracted_urls" in parsed2
    assert len(parsed2["extracted_urls"]) == 1

    # Test Case 3: Empty / None / non-string input
    assert parse_email_content(None)["url_count"] == 0
    assert parse_email_content("")["url_count"] == 0
    assert parse_email_content(12345)["url_count"] == 0

def test_link_text_mismatch_brand_domain_paypal():
    raw_email = """From: service@paypal-update.com
Subject: Account Verification Required

Please verify your account details by visiting your official portal:
<a href="http://evil-phish-portal.com/login">https://www.paypal.com/signin</a>
"""
    parsed = parse_email_content(raw_email)
    matrix = parsed.get("link_mismatch_matrix")

    assert matrix is not None
    assert matrix["has_mismatch"] is True
    assert parsed["has_deceptive_link"] is True
    assert matrix["mismatch_count"] == 1
    assert matrix["badge"] == "Critical Deceptive Link"
    deceptive = matrix["deceptive_links"][0]
    assert deceptive["displayed_domain"] == "paypal.com"
    assert deceptive["target_domain"] == "evil-phish-portal.com"
    assert deceptive["matched_brand"] == "PayPal"
    assert deceptive["risk_level"] == "CRITICAL"

def test_link_text_mismatch_brand_domain_microsoft():
    raw_email = """From: support@office365-alert.com
Subject: Password Expired

Update credentials:
<a href="http://credential-trap.xyz/auth">microsoft.com</a>
"""
    parsed = parse_email_content(raw_email)
    matrix = parsed.get("link_mismatch_matrix")

    assert matrix is not None
    assert matrix["has_mismatch"] is True
    deceptive = matrix["deceptive_links"][0]
    assert deceptive["displayed_domain"] == "microsoft.com"
    assert deceptive["target_domain"] == "credential-trap.xyz"
    assert deceptive["matched_brand"] == "Microsoft"

def test_link_text_clean_matching_anchor():
    raw_email = """From: service@paypal.com
Subject: Receipt for your payment

View transaction details:
<a href="https://www.paypal.com/myaccount">https://www.paypal.com/myaccount</a>
"""
    parsed = parse_email_content(raw_email)
    matrix = parsed.get("link_mismatch_matrix")

    assert matrix is not None
    assert matrix["has_mismatch"] is False
    assert parsed["has_deceptive_link"] is False
    assert len(matrix["deceptive_links"]) == 0

def test_link_text_generic_text_no_brand():
    raw_email = """From: info@example.com
Subject: Weekly Newsletter

Click here to read:
<a href="http://example.com/newsletter">Click here</a>
"""
    parsed = parse_email_content(raw_email)
    matrix = parsed.get("link_mismatch_matrix")

    assert matrix is not None
    assert matrix["has_mismatch"] is False


def test_parse_official_meta_mime_eml_not_flagged():
    raw_eml = """Authentication-Results: mx.google.com;
       dkim=pass header.i=@email.meta.com header.s=s2048-2022-q3 header.b=eHpeU4oa;
       spf=pass (google.com: domain of noreply@email.meta.com designates 69.171.232.142 as permitted sender) smtp.mailfrom=noreply@email.meta.com;
       dmarc=pass (p=REJECT sp=REJECT dis=NONE) header.from=email.meta.com
From: "Meta" <noreply@email.meta.com>
Reply-To: noreply <noreply@account.meta.com>
Subject: We updated you to a Meta Account on Facebook
MIME-Version: 1.0
Content-Transfer-Encoding: quoted-printable
Content-Type: text/html; charset="UTF-8"

<html><body>
<p>Your Meta Account is here. Use a passkey instead of a password and unlock convenient login across Meta apps.</p>
<a href=3D"https://www.meta.com/account/?utm_medium=3Demail">Discover Meta Accounts</a>
<a href=3D"https://www.meta.com/help/">Meta Help Centre</a>
</body></html>
"""
    parsed = parse_email_content(raw_eml)
    assert parsed["from_reply_mismatch"] == 0
    assert parsed["suspicious_sender_domain"] == 0
    assert parsed["auth_verification"]["all_passed"] is True
    assert parsed["is_officially_authenticated"] is True
    assert parsed["primary_text_verdict"] == "LEGITIMATE SAFE"
    assert parsed["urgency_and_panic_metric"]["panic_score"] == 0
    assert parsed["extracted_urls"] == [
        "https://www.meta.com/account/?utm_medium=email",
        "https://www.meta.com/help/"
    ]


def test_parse_authenticated_linkedin_job_alert_not_flagged():
    raw_eml = """Authentication-Results: mx.google.com;
       dkim=pass header.i=@linkedin.com header.s=d2048-202308-00 header.b=abc;
       spf=pass smtp.mailfrom=bounce@bounce.linkedin.com;
       dmarc=pass header.from=linkedin.com
From: LinkedIn <jobs-noreply@linkedin.com>
Subject: New jobs similar to Java Backend developer at CGI
MIME-Version: 1.0
Content-Type: text/html; charset="UTF-8"

<html><body>
<a href="https://www.linkedin.com/comm/jobs/view/4460986436/">Software Engineer - Java, Spring Boot and Microservices Apple · Bengaluru</a>
<a href="https://www.linkedin.com/comm/jobs/view/4474282316/">Java SpringBoot Developer Infosys · Bengaluru East</a>
</body></html>
"""
    parsed = parse_email_content(raw_eml)
    assert parsed["suspicious_sender_domain"] == 0
    assert parsed["is_officially_authenticated"] is True
    assert parsed["has_deceptive_link"] is False
    assert parsed["link_mismatch_matrix"]["has_mismatch"] is False


def test_parse_unauthenticated_linkedin_spoof_still_flagged():
    raw_eml = """From: jobs-noreply@linkedin-alerts-verify.xyz
Subject: Apple Security Alert
MIME-Version: 1.0
Content-Type: text/html; charset="UTF-8"

<html><body>
<a href="https://www.linkedin.com/comm/jobs/view/123/">Apple Account Verification</a>
</body></html>
"""
    parsed = parse_email_content(raw_eml)
    assert parsed["is_officially_authenticated"] is False
    assert parsed["suspicious_sender_domain"] == 1
    assert parsed["has_deceptive_link"] is True


