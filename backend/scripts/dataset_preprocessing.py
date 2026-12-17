import io
import os
import re
import sys
import zipfile
from pathlib import Path
from typing import List, Dict, Any

import httpx
import numpy as np
import pandas as pd

# Ensure local writable cache for tldextract before importing project modules
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

RAW_DIR = PROJECT_ROOT / "backend" / "app" / "data" / "raw"
DATA_DIR = PROJECT_ROOT / "backend" / "app" / "data" / "sample_data"
LEGIT_DOMAINS_PATH = PROJECT_ROOT / "backend" / "app" / "data" / "legitimate_domains.csv"

TLD_CACHE_DIR = RAW_DIR / ".tld_cache"
TLD_CACHE_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("TLDEXTRACT_CACHE", str(TLD_CACHE_DIR))

from backend.app.modules.url_extractor import extract_url_features
from backend.app.modules.email_parser import parse_email_content

RANDOM_STATE = 42

DATASET_SOURCES = {
    "openphish": "https://openphish.com/feed.txt",
    "phiusiil_zip": "https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip",
    "malicious_urls_jsonl": "https://huggingface.co/datasets/JorgeGMM/malicious_urls/resolve/main/train_malicious_url.jsonl",
    "spam_parquet": "https://huggingface.co/datasets/Deysi/spam-detection-dataset/resolve/main/data/train-00000-of-00001-daf190ce720b3dbb.parquet",
    "seven_phish_eval": "https://huggingface.co/datasets/puyang2025/seven-phishing-email-datasets/resolve/main/eval.parquet",
    "nazario_csv": "https://huggingface.co/datasets/kudzaiprichard/aura-phishing-email-corpus/resolve/main/Nazario.csv",
    "phishing_email_csv": "https://huggingface.co/datasets/zefang-liu/phishing-email-dataset/resolve/main/Phishing_Email.csv",
}

MALWARE_EMAIL_PATTERN = re.compile(
    r"(?:\.(?:exe|scr|vbs|bat|cmd|pif|docm|xlsm|apk|zip|rar|iso)\b"
    r"|content-disposition:\s*attachment"
    r"|trojan|ransomware|malware|keylogger|worm"
    r"|virus\s+(?:alert|found|detected)"
    r"|executable|enable\s+macros)",
    re.IGNORECASE,
)


def _download_file(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {url} -> {dest.name} ...")
    with httpx.stream("GET", url, follow_redirects=True, timeout=120.0) as resp:
        resp.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in resp.iter_bytes(chunk_size=256 * 1024):
                f.write(chunk)


def ensure_raw_datasets() -> None:
    """Download real public datasets into backend/app/data/raw if missing."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    openphish_path = RAW_DIR / "openphish.txt"
    if not openphish_path.exists():
        try:
            _download_file(DATASET_SOURCES["openphish"], openphish_path)
        except Exception as exc:
            print(f"Warning: OpenPhish feed unavailable ({exc}); continuing without it.")

    phiusiil_csv = RAW_DIR / "phiusiil" / "PhiUSIIL_Phishing_URL_Dataset.csv"
    if not phiusiil_csv.exists():
        print(f"Downloading {DATASET_SOURCES['phiusiil_zip']} ...")
        resp = httpx.get(DATASET_SOURCES["phiusiil_zip"], follow_redirects=True, timeout=120.0)
        resp.raise_for_status()
        with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
            zf.extractall(RAW_DIR / "phiusiil")

    file_map = {
        RAW_DIR / "malicious_urls.jsonl": DATASET_SOURCES["malicious_urls_jsonl"],
        RAW_DIR / "spam_detection.parquet": DATASET_SOURCES["spam_parquet"],
        RAW_DIR / "seven_phish_eval.parquet": DATASET_SOURCES["seven_phish_eval"],
        RAW_DIR / "Nazario.csv": DATASET_SOURCES["nazario_csv"],
        RAW_DIR / "Phishing_Email.csv": DATASET_SOURCES["phishing_email_csv"],
    }
    for path, url in file_map.items():
        if not path.exists():
            _download_file(url, path)


def build_real_url_dataset(target_per_class: int = 6000) -> pd.DataFrame:
    """
    Build a medium-sized (~12,000 rows), 100% real URL dataset combining:
    - UCI PhiUSIIL Phishing URL Dataset (Note: PhiUSIIL uses 1=legitimate, 0=phishing)
    - Kaggle/HuggingFace Malicious URLs dataset (benign vs malicious with full paths)
    - OpenPhish live phishing feed
    - Official legitimate domains list (backend/app/data/legitimate_domains.csv)
    """
    phi_path = RAW_DIR / "phiusiil" / "PhiUSIIL_Phishing_URL_Dataset.csv"
    df_phi = pd.read_csv(phi_path, usecols=["URL", "label"]).dropna()
    # Invert PhiUSIIL label to match project convention (1 = Phishing, 0 = Legitimate)
    phi_phish = df_phi[df_phi["label"] == 0]["URL"].astype(str).tolist()
    phi_legit = df_phi[df_phi["label"] == 1]["URL"].astype(str).tolist()

    df_mal = pd.read_json(RAW_DIR / "malicious_urls.jsonl", lines=True)
    mal_bad = df_mal[df_mal["output"] == "malicious"]["input"].astype(str).tolist()
    mal_good = df_mal[df_mal["output"] == "benign"]["input"].astype(str).tolist()

    openphish_urls: List[str] = []
    openphish_path = RAW_DIR / "openphish.txt"
    if openphish_path.exists():
        openphish_urls = [
            line.strip() for line in openphish_path.read_text(encoding="utf-8", errors="ignore").splitlines()
            if line.strip().startswith(("http://", "https://"))
        ]

    official_urls: List[str] = []
    if LEGIT_DOMAINS_PATH.exists():
        df_off = pd.read_csv(LEGIT_DOMAINS_PATH)
        official_urls = [f"https://www.{d.strip()}" for d in df_off["domain"].dropna().astype(str)]

    rng = np.random.default_rng(RANDOM_STATE)

    # Sample medium-sized balanced real URLs
    n_phi_phish = min(4000, len(phi_phish))
    n_mal_bad = min(target_per_class - n_phi_phish - len(openphish_urls), len(mal_bad))
    phish_urls = (
        list(rng.choice(phi_phish, size=n_phi_phish, replace=False))
        + list(rng.choice(mal_bad, size=n_mal_bad, replace=False))
        + openphish_urls
    )

    n_phi_legit = min(4000, len(phi_legit))
    n_mal_good = min(target_per_class - n_phi_legit - len(official_urls), len(mal_good))
    legit_urls = (
        list(rng.choice(phi_legit, size=n_phi_legit, replace=False))
        + list(rng.choice(mal_good, size=n_mal_good, replace=False))
        + official_urls
    )

    rows: List[Dict[str, Any]] = []
    for url_str, label in [(u, 1) for u in phish_urls] + [(u, 0) for u in legit_urls]:
        try:
            feats = extract_url_features(url_str)
        except Exception:
            continue
        is_trusted = bool(feats.get("is_official_domain") or feats.get("is_high_authority"))
        is_imper = int(bool(feats.get("is_brand_spoofed")) and not is_trusted)
        rows.append({
            "url_length": feats["url_length"],
            "domain_length": feats["domain_length"],
            "is_https": feats["is_https"],
            "uses_ip": feats["uses_ip"],
            "subdomain_count": feats["subdomain_count"],
            "is_shortened": feats["is_shortened"],
            "is_high_risk_tld": feats["is_high_risk_tld"],
            "hyphen_count": feats["hyphen_count"],
            "entropy": feats["entropy"],
            "domain_entropy": feats["domain_entropy"],
            "special_char_count": feats["special_char_count"],
            "path_depth": feats["path_depth"],
            "is_impersonation_detected": is_imper,
            "is_typosquatted": feats["is_typosquatted"],
            "is_subdomain_nested": feats["is_subdomain_nested"],
            "suspicious_keyword_count": feats["suspicious_keyword_count"],
            "has_at_symbol": feats["has_at_symbol"],
            "has_encoded_query": feats["has_encoded_query"],
            "has_exec_extension": feats["has_exec_extension"],
            "digit_count": feats["digit_count"],
            "digit_ratio": feats["digit_ratio"],
            "letter_ratio": feats["letter_ratio"],
            "dot_count": feats["dot_count"],
            "slash_count": feats["slash_count"],
            "query_length": feats["query_length"],
            "tld_length": feats["tld_length"],
            "has_www": feats["has_www"],
            "is_free_host": feats["is_free_host"],
            "is_high_authority": int(is_trusted),
            "label": label,
        })

    df_out = pd.DataFrame(rows).sample(frac=1.0, random_state=RANDOM_STATE).reset_index(drop=True)
    return df_out


def _format_raw_email(sender: str, subject: str, body: str, max_body_chars: int = 3500) -> str:
    body_clean = (body or "").strip()[:max_body_chars]
    parts = []
    if sender and str(sender).strip():
        parts.append(f"From: {str(sender).strip()}")
    if subject and str(subject).strip():
        parts.append(f"Subject: {str(subject).strip()}")
    header_block = "\n".join(parts)
    return f"{header_block}\n\n{body_clean}".strip() if header_block else body_clean


def _extract_email_row(raw_text: str, label: str) -> Dict[str, Any]:
    parsed = parse_email_content(raw_text)
    extracted_urls = parsed.get("extracted_urls", [])[:3]

    has_phish_link = 0
    has_malware_link = 0
    for u in extracted_urls:
        try:
            uf = extract_url_features(u)
        except Exception:
            continue
        if uf.get("has_exec_extension"):
            has_malware_link = 1
        if (
            uf.get("uses_ip")
            or uf.get("is_brand_spoofed")
            or uf.get("is_typosquatted")
            or uf.get("is_subdomain_nested")
            or uf.get("is_high_risk_tld")
            or uf.get("is_shortened")
            or uf.get("suspicious_keyword_count", 0) >= 2
        ):
            has_phish_link = 1

    return {
        "text": raw_text,
        "urgency_score": float(parsed.get("urgency_score", 0.0)),
        "mismatch": int(parsed.get("from_reply_mismatch", 0)),
        "suspicious_sender": int(parsed.get("suspicious_sender_domain", 0)),
        "has_attachment": int(parsed.get("has_suspicious_attachment", 0)),
        "has_phish_link": has_phish_link,
        "has_malware_link": has_malware_link,
        "url_count": int(parsed.get("url_count", 0)),
        "label": label,
    }


def build_real_email_dataset() -> pd.DataFrame:
    """
    Build a medium-sized (~5,600 rows), 100% real 4-class email dataset:
    - Legitimate: Enron, CEAS-08, SpamAssassin, TREC ham emails (from seven_phish_eval.parquet)
    - Spam: Spam campaigns from seven_phish_eval.parquet & Deysi/spam-detection-dataset
    - Phishing: Real credential-phishing emails from Nazario Phishing Corpus
    - Malware: Real emails with executable attachments, malware links, or payload lures
    """
    df_seven = pd.read_parquet(RAW_DIR / "seven_phish_eval.parquet")
    df_spam = pd.read_parquet(RAW_DIR / "spam_detection.parquet")
    df_naz = pd.read_csv(RAW_DIR / "Nazario.csv")
    df_pe = pd.read_csv(RAW_DIR / "Phishing_Email.csv").dropna(subset=["Email Text"])

    # Clean Nazario mbox metadata artifact
    df_naz = df_naz[~df_naz["subject"].fillna("").str.contains("FOLDER INTERNAL DATA", na=False)].copy()

    # Format texts
    seven_texts = [
        _format_raw_email(s, subj, b)
        for s, subj, b in zip(
            df_seven["sender"].fillna(""),
            df_seven["subject"].fillna(""),
            df_seven["text"].fillna(""),
        )
    ]
    df_seven = df_seven.assign(formatted=seven_texts)

    naz_texts = [
        _format_raw_email(s, subj, b)
        for s, subj, b in zip(
            df_naz["sender"].fillna(""),
            df_naz["subject"].fillna(""),
            df_naz["body"].fillna(""),
        )
    ]
    df_naz = df_naz.assign(formatted=naz_texts)

    # 1. Malware: genuine real emails containing executable/malware/attachment indicators
    seven_bad = df_seven[df_seven["label"] == 1]["formatted"]
    pe_bad = df_pe[df_pe["Email Type"] == "Phishing Email"]["Email Text"].astype(str).str[:3500]
    naz_all = df_naz["formatted"]

    malware_candidates = pd.concat([
        naz_all[naz_all.str.contains(MALWARE_EMAIL_PATTERN, regex=True, na=False)],
        seven_bad[seven_bad.str.contains(MALWARE_EMAIL_PATTERN, regex=True, na=False)],
        pe_bad[pe_bad.str.contains(MALWARE_EMAIL_PATTERN, regex=True, na=False)],
    ], ignore_index=True)

    seen_keys = set()
    malware_texts: List[str] = []
    for txt in malware_candidates:
        key = re.sub(r"\s+", " ", txt[:120].lower()).strip()
        if key not in seen_keys and len(txt.strip()) > 20:
            seen_keys.add(key)
            malware_texts.append(txt)

    # 2. Phishing: remaining Nazario phishing corpus (up to 1,500)
    naz_phish = naz_all[~naz_all.str.contains(MALWARE_EMAIL_PATTERN, regex=True, na=False)]
    naz_phish = naz_phish[naz_phish.str.len() > 30].drop_duplicates()
    phishing_texts = naz_phish.sample(n=min(1500, len(naz_phish)), random_state=RANDOM_STATE).tolist()

    # 3. Spam: non-malware spam from seven_phish_eval + Deysi/spam-detection-dataset (2,000 total)
    seven_spam_pool = seven_bad[~seven_bad.str.contains(MALWARE_EMAIL_PATTERN, regex=True, na=False)]
    seven_spam_pool = seven_spam_pool[seven_spam_pool.str.len() > 30].drop_duplicates()
    deysi_spam_pool = (
        df_spam[df_spam["label"] == "spam"]["text"]
        .astype(str)
        .str.slice(0, 3500)
        .drop_duplicates()
    )
    spam_texts = (
        seven_spam_pool.sample(n=min(1200, len(seven_spam_pool)), random_state=RANDOM_STATE).tolist()
        + deysi_spam_pool.sample(n=min(800, len(deysi_spam_pool)), random_state=RANDOM_STATE).tolist()
    )

    # 4. Legitimate: real ham emails from seven_phish_eval (2,000 total)
    legit_pool = df_seven[df_seven["label"] == 0]["formatted"]
    legit_pool = legit_pool[legit_pool.str.len() > 30].drop_duplicates()
    legit_texts = legit_pool.sample(n=min(2000, len(legit_pool)), random_state=RANDOM_STATE).tolist()

    labeled_pairs = (
        [(t, "Legitimate") for t in legit_texts]
        + [(t, "Spam") for t in spam_texts]
        + [(t, "Phishing") for t in phishing_texts]
        + [(t, "Malware") for t in malware_texts]
    )

    rows = [_extract_email_row(t, lbl) for t, lbl in labeled_pairs]
    df_out = pd.DataFrame(rows).sample(frac=1.0, random_state=RANDOM_STATE).reset_index(drop=True)
    return df_out


def save_datasets() -> None:
    ensure_raw_datasets()
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    print("Extracting features from real URL datasets (medium-sized)...")
    df_url = build_real_url_dataset(target_per_class=6000)
    url_path = DATA_DIR / "phishing_url_dataset.csv"
    df_url.to_csv(url_path, index=False)
    print(f"Saved real URL Phishing dataset to {url_path} ({len(df_url)} rows)")
    print(df_url["label"].value_counts().to_dict())

    print("Extracting features from real Email datasets (medium-sized)...")
    df_email = build_real_email_dataset()
    email_path = DATA_DIR / "email_dataset.csv"
    df_email.to_csv(email_path, index=False)
    print(f"Saved real Email dataset to {email_path} ({len(df_email)} rows)")
    print(df_email["label"].value_counts().to_dict())


if __name__ == "__main__":
    save_datasets()
