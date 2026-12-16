import os
import json
import numpy as np
import pandas as pd
from typing import Tuple

DATA_DIR = "backend/app/data/sample_data"

def generate_phishing_url_dataset(num_samples: int = 1200) -> pd.DataFrame:
    """
    Generate synthetic benchmark dataset for URL Phishing ensemble training.
    Features:
    - url_length (int)
    - domain_length (int)
    - is_https (0 or 1)
    - uses_ip (0 or 1)
    - subdomain_count (int)
    - is_shortened (0 or 1)
    - hyphen_count (int)
    - entropy (float)
    - special_char_count (int)
    - path_depth (int)
    - is_impersonation_detected (0 or 1)
    - label (1 for Phishing, 0 for Legitimate)
    """
    np.random.seed(42)

    # Half legitimate, half phishing
    n_half = num_samples // 2

    # Legitimate features
    legit_data = {
        "url_length": np.random.randint(15, 45, n_half),
        "domain_length": np.random.randint(8, 20, n_half),
        "is_https": np.random.choice([1, 0], n_half, p=[0.92, 0.08]),
        "uses_ip": np.zeros(n_half, dtype=int),
        "subdomain_count": np.random.choice([0, 1, 2], n_half, p=[0.7, 0.25, 0.05]),
        "is_shortened": np.zeros(n_half, dtype=int),
        "hyphen_count": np.random.choice([0, 1], n_half, p=[0.85, 0.15]),
        "entropy": np.round(np.random.uniform(2.8, 3.8, n_half), 4),
        "special_char_count": np.random.randint(0, 3, n_half),
        "path_depth": np.random.randint(0, 3, n_half),
        "is_impersonation_detected": np.zeros(n_half, dtype=int),
        "label": np.zeros(n_half, dtype=int)
    }

    # Phishing features
    phish_data = {
        "url_length": np.random.randint(45, 120, n_half),
        "domain_length": np.random.randint(15, 35, n_half),
        "is_https": np.random.choice([1, 0], n_half, p=[0.40, 0.60]),
        "uses_ip": np.random.choice([1, 0], n_half, p=[0.35, 0.65]),
        "subdomain_count": np.random.choice([2, 3, 4, 5], n_half, p=[0.4, 0.3, 0.2, 0.1]),
        "is_shortened": np.random.choice([1, 0], n_half, p=[0.45, 0.55]),
        "hyphen_count": np.random.randint(1, 5, n_half),
        "entropy": np.round(np.random.uniform(4.0, 5.2, n_half), 4),
        "special_char_count": np.random.randint(3, 10, n_half),
        "path_depth": np.random.randint(2, 6, n_half),
        "is_impersonation_detected": np.random.choice([1, 0], n_half, p=[0.50, 0.50]),
        "label": np.ones(n_half, dtype=int)
    }

    df_legit = pd.DataFrame(legit_data)
    df_phish = pd.DataFrame(phish_data)
    df = pd.concat([df_legit, df_phish], ignore_index=True).sample(frac=1.0, random_state=42).reset_index(drop=True)
    return df

def generate_email_dataset(num_samples: int = 1200) -> pd.DataFrame:
    """
    Generate synthetic benchmark dataset for 4-category email classification.
    Categories: Legitimate, Spam, Phishing, Malware
    Features: text, urgency_score, mismatch, suspicious_sender, has_attachment, has_phish_link, has_malware_link, url_count, label
    """
    categories = ["Legitimate", "Spam", "Phishing", "Malware"]
    data = []

    samples_per_cat = num_samples // 4

    # 1. Legitimate Emails
    legit_templates = [
        "From: engineer@company.com\nSubject: Engineering Sprint Review Notes\n\nHi team, here are the updated notes and task list for this week's sprint review. All unit tests pass.",
        "From: manager@enterprise.org\nSubject: Weekly Status Report\n\nWeekly status report: all project deliverables are on track for release next Friday.",
        "From: calendar@workplace.net\nSubject: Team Sync Agenda\n\nReminder: quarterly team sync is scheduled for tomorrow at 10 AM in Conference Room B.",
        "From: dev@opensource.org\nSubject: Pull Request Approved\n\nCode review completed for feature PR #402. Great job on the clean test coverage.",
        "From: docs@techfirm.com\nSubject: Updated Technical Documentation\n\nThanks for sending over the updated documentation. I'll review it by end of day.",
        "From: support@github.com\nSubject: Your GitHub repository build succeeded\n\nThe continuous integration workflow has completed successfully for branch main."
    ]
    for _ in range(samples_per_cat):
        t = np.random.choice(legit_templates)
        data.append({
            "text": t,
            "urgency_score": 0.0,
            "mismatch": 0,
            "suspicious_sender": 0,
            "has_attachment": 0,
            "has_phish_link": 0,
            "has_malware_link": 0,
            "url_count": int(np.random.choice([0, 1], p=[0.7, 0.3])),
            "label": "Legitimate"
        })

    # 2. Spam Emails
    spam_templates = [
        "From: promo@win-big-lottery.com\nSubject: CONGRATULATIONS! You won $10,000!\n\nClaim your cash prize now by visiting http://win-big-today.net/claim. 100% free cash bonus winner!",
        "From: deals@megasoft-discounts.top\nSubject: Special discount: 90% off all software licenses\n\nSpecial discount: Get 90% off all software licenses today only! Click here to order.",
        "From: offers@crypto-wealth-income.biz\nSubject: Earn passive income from home easily\n\nEarn passive income from home easily with no initial investment required. Sign up today and get free tokens!",
        "From: luxury@vip-watches-outlet.cam\nSubject: Unbelievable deal on luxury watches and gadgets\n\nUnbelievable deal on luxury watches and gadgets! Limited stock remaining, order now for exclusive savings.",
        "From: rewards@survey-bonus-giftcards.click\nSubject: Free gift card bonus available\n\nFree gift card bonus available for selected participants. Click the link to claim your reward instantly.",
        "From: casino@vegas-jackpot-spins.top\nSubject: Claim 500 Free Spins & Double Deposit\n\nExclusive casino offer: Claim 500 free spins and double deposit cash bonus now."
    ]
    for _ in range(samples_per_cat):
        t = np.random.choice(spam_templates)
        data.append({
            "text": t,
            "urgency_score": float(np.random.uniform(0.1, 0.35)),
            "mismatch": 0,
            "suspicious_sender": int(np.random.choice([0, 1], p=[0.4, 0.6])),
            "has_attachment": 0,
            "has_phish_link": 0,
            "has_malware_link": 0,
            "url_count": int(np.random.choice([1, 2], p=[0.6, 0.4])),
            "label": "Spam"
        })

    # 3. Phishing Emails
    phish_templates = [
        "From: security@paypal-alert-security.net\nReply-To: attacker@hacker.io\nSubject: Immediate Action Required: Account Suspended\n\nYour PayPal account has been locked due to unauthorized activity. Verify immediately at http://192.168.1.99/login to restore access.",
        "From: support@microsoft-365.com\nSubject: Urgent: Password Expiration Notice\n\nYour Microsoft 365 password will expire in 2 hours. Update your credentials at https://bit.ly/ms365-reset-credentials.",
        "From: security-dept@suspicious-domain.com\nReply-To: attacker@external-server.com\nSubject: Immediate Account Action Required\n\nDear Customer, your account is scheduled for deactivation due to suspicious logins. Click here to prevent closure: https://amazon.com.billing-update.click/checkout",
        "From: alert@chase-bank-verify.top\nSubject: Security Alert: Unauthorized login attempt detected\n\nAction Required: Security alert for your Chase banking account. Please click here to restore account access and verify identity.",
        "From: account-security@appleid-verify.click\nSubject: Apple ID Locked Notice\n\nPassword Reset Notice: Unusual login detected from an unknown device. Update your credentials now at http://app1e-id-verification-account.xyz/login.",
        "From: billing-update@credit-card-verify.net\nSubject: Immediate action needed: Confirm credit card details\n\nImmediate action needed: Confirm your credit card verification details to unblock pending transactions."
    ]
    for _ in range(samples_per_cat):
        t = np.random.choice(phish_templates)
        data.append({
            "text": t,
            "urgency_score": float(np.random.uniform(0.6, 1.0)),
            "mismatch": int(np.random.choice([0, 1], p=[0.3, 0.7])),
            "suspicious_sender": 1,
            "has_attachment": 0,
            "has_phish_link": 1,
            "has_malware_link": 0,
            "url_count": int(np.random.choice([1, 2, 3], p=[0.6, 0.3, 0.1])),
            "label": "Phishing"
        })

    # 4. Malware Emails
    malware_templates = [
        "From: billing@vendor-corp.com\nSubject: Overdue Invoice Payment\nAttachment: Invoice_October_2026.pdf.exe\n\nPlease find the attached invoice executable file invoice_statement.pdf.exe for full breakdown.",
        "From: logistics@dhl-tracking-delivery.info\nSubject: Urgent shipping notification: package delivery failed\n\nUrgent shipping notification: package delivery failed. Run update_installer.exe to reschedule delivery.",
        "From: hr-dept@corporate-payroll-portal.net\nSubject: Payroll update document attached: bonus_details.zip\n\nPayroll update document attached: bonus_details.zip. Execute macro to view earnings report.",
        "From: sysadmin@urgent-system-patch.xyz\nSubject: Security update patch required immediately for system stability\n\nCritical security update patch required immediately for system stability. Download security_patch.exe.",
        "From: accounts@document-scanner-service.top\nSubject: Attached scan document: document_scan_invoice.vbs\n\nAttached scan document: document_scan_invoice.vbs. Open to view your billing receipt."
    ]
    for _ in range(samples_per_cat):
        t = np.random.choice(malware_templates)
        data.append({
            "text": t,
            "urgency_score": float(np.random.uniform(0.4, 0.9)),
            "mismatch": int(np.random.choice([0, 1], p=[0.7, 0.3])),
            "suspicious_sender": int(np.random.choice([0, 1], p=[0.5, 0.5])),
            "has_attachment": 1,
            "has_phish_link": 0,
            "has_malware_link": int(np.random.choice([0, 1], p=[0.7, 0.3])),
            "url_count": int(np.random.choice([0, 1], p=[0.6, 0.4])),
            "label": "Malware"
        })

    df = pd.DataFrame(data).sample(frac=1.0, random_state=42).reset_index(drop=True)
    return df

def save_datasets():
    os.makedirs(DATA_DIR, exist_ok=True)
    df_url = generate_phishing_url_dataset()
    url_path = os.path.join(DATA_DIR, "phishing_url_dataset.csv")
    df_url.to_csv(url_path, index=False)
    print(f"Saved URL Phishing dataset to {url_path} ({len(df_url)} rows)")

    df_email = generate_email_dataset()
    email_path = os.path.join(DATA_DIR, "email_dataset.csv")
    df_email.to_csv(email_path, index=False)
    print(f"Saved Email dataset to {email_path} ({len(df_email)} rows)")

if __name__ == "__main__":
    save_datasets()
