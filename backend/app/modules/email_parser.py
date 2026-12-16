import re
import urllib.parse
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
import tldextract

URGENCY_KEYWORDS = [
    "urgent", "immediately", "account suspended", "verify your account",
    "unauthorized access", "action required", "update credentials",
    "click here", "bank alert", "password reset", "login to restore",
    "limited time", "security breach", "suspended", "security notice",
    "account locked", "unauthorized attempt", "billing failure", "verify identity",
    "tax refund", "wire transfer", "confirm payment", "unusual activity"
]

FREE_EMAIL_DOMAINS = {"gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "aol.com", "mail.com", "proton.me", "yandex.com"}

BRAND_KEYWORDS = ["paypal", "microsoft", "google", "apple", "amazon", "chase", "wellsfargo", "bank", "stripe", "dhl", "fedex", "usps", "netflix"]

# Reference dictionary of recognized brands and their legitimate official domains
KNOWN_BRAND_DOMAINS: Dict[str, List[str]] = {
    "paypal": ["paypal.com", "paypal.me", "paypal-community.com"],
    "microsoft": ["microsoft.com", "office.com", "live.com", "outlook.com", "office365.com", "microsoftonline.com", "azure.com"],
    "google": ["google.com", "gmail.com", "googlemail.com", "accounts.google.com"],
    "apple": ["apple.com", "icloud.com"],
    "amazon": ["amazon.com", "aws.amazon.com", "amazon.co.uk", "amazon.de"],
    "chase": ["chase.com", "jpmorgan.com", "jpmorganchase.com"],
    "netflix": ["netflix.com"],
    "facebook": ["facebook.com", "fb.com", "meta.com"],
    "instagram": ["instagram.com"],
    "stripe": ["stripe.com", "stripe.network"],
    "wellsfargo": ["wellsfargo.com", "wf.com"],
    "bankofamerica": ["bankofamerica.com", "bofa.com"],
    "citibank": ["citi.com", "citibank.com"],
    "dhl": ["dhl.com"],
    "fedex": ["fedex.com"],
    "usps": ["usps.com"],
}

def compute_text_urgency_panic_metric(email_text: str) -> Dict[str, Any]:
    """
    Computes a specific 'Text Urgency & Panic Metric' by tracking word repetition density
    and high-pressure coercive words (e.g., 'suspended', 'immediate action', 'expire', 'lock').
    Classifies the raw body communication pattern into: [SPAM, PROMOTIONAL, LEGITIMATE SAFE].
    """
    from collections import Counter

    text_lower = (email_text or "").lower()
    words = re.findall(r'[a-z]{3,}', text_lower)
    total_word_count = len(words)

    panic_keywords = {
        "immediate action": 25, "suspended": 25, "expire": 20, "expiring": 20,
        "account locked": 25, "lock": 15, "locked": 15, "unauthorized activity": 25,
        "unauthorized access": 25, "action required": 20, "security alert": 20,
        "urgent": 15, "immediately": 15, "prevent closure": 25, "within 24 hours": 20,
        "terminate": 20, "update password": 15, "verify identity": 20, "unusual activity": 20,
        "final notice": 20, "account suspended": 30
    }

    promotional_keywords = {
        "special discount": 25, "discount": 15, "limited stock": 20, "order now": 20,
        "free gift card": 25, "free gift": 20, "exclusive offer": 20, "90% off": 25,
        "deal": 15, "deals": 15, "coupon": 20, "shop now": 15, "sale": 15, "bonus": 15,
        "500 free spins": 25, "jackpot": 20, "lottery": 25, "winner": 25,
        "congratulations": 25, "cash prize": 25, "earn passive income": 25, "claim now": 20
    }

    matched_panic = [p for p in panic_keywords if p in text_lower]
    panic_score_raw = sum(panic_keywords[p] for p in matched_panic)

    matched_promo = [p for p in promotional_keywords if p in text_lower]
    promo_score_raw = sum(promotional_keywords[p] for p in matched_promo)

    word_counts = Counter(words)
    repeated_focus = [
        w for w, cnt in word_counts.items()
        if cnt >= 2 and any(w in k for k in list(panic_keywords.keys()) + list(promotional_keywords.keys()))
    ]
    repeated_instances = sum(cnt for w, cnt in word_counts.items() if cnt >= 2)
    # Calculate true percentage for repetition density (e.g. 15.4%)
    repetition_density = round((repeated_instances / max(total_word_count, 1)) * 100, 1) if total_word_count > 0 else 0.0

    panic_score = min(panic_score_raw + (len(repeated_focus) * 5), 100)
    promo_score = min(promo_score_raw + (len(repeated_focus) * 5), 100)
    dominant_score = max(panic_score, promo_score)

    # Primary verdict gatekeeper based strictly on email body content:
    # [SPAM, PROMOTIONAL, LEGITIMATE SAFE]
    if panic_score >= 30:
        primary_verdict = "SPAM"
        urgency_level = "HIGH PANIC / PRESSURE"
        reason = f"High-pressure coercive terminology detected ({', '.join(matched_panic[:3])}) attempting to induce panic."
    elif promo_score >= 25:
        primary_verdict = "PROMOTIONAL"
        urgency_level = "COMMERCIAL / MARKETING FATIGUE"
        reason = f"Promotional sales token density detected ({', '.join(matched_promo[:3])}) matching mass marketing."
    elif panic_score >= 15:
        primary_verdict = "SPAM"
        urgency_level = "MODERATE PANIC"
        reason = f"Urgency indicators detected ({', '.join(matched_panic[:2])})."
    elif promo_score >= 15:
        primary_verdict = "PROMOTIONAL"
        urgency_level = "MODERATE PROMOTION"
        reason = f"Promotional offer vocabulary detected ({', '.join(matched_promo[:2])})."
    else:
        primary_verdict = "LEGITIMATE SAFE"
        urgency_level = "CLEAN / LOW PRESSURE"
        reason = "Standard communication vocabulary density without coercive panic triggers or marketing fatigue."

    return {
        "primary_verdict": primary_verdict,
        "panic_score": panic_score,
        "promo_score": promo_score,
        "dominant_score": dominant_score,
        "urgency_level": urgency_level,
        "high_pressure_words_matched": matched_panic,
        "promotional_words_matched": matched_promo,
        "repeated_focus_words": repeated_focus,
        "repetition_density": repetition_density,
        "total_words_analyzed": total_word_count,
        "verdict_reason": reason
    }

# Brand display names map
BRAND_DISPLAY_NAMES = {
    "paypal": "PayPal",
    "microsoft": "Microsoft",
    "google": "Google",
    "apple": "Apple",
    "amazon": "Amazon",
    "chase": "Chase",
    "netflix": "Netflix",
    "facebook": "Facebook",
    "instagram": "Instagram",
    "stripe": "Stripe",
    "wellsfargo": "Wells Fargo",
    "bankofamerica": "Bank of America",
    "citibank": "Citibank",
    "dhl": "DHL",
    "fedex": "FedEx",
    "usps": "USPS",
}

def extract_domain_from_string(text: str) -> str:
    """
    Extracts a registered domain or IPv4 address from text containing URLs, hostnames, or brand domains.
    e.g. 'https://www.paypal.com/signin' -> 'paypal.com'
         'paypal.com' -> 'paypal.com'
         'http://192.168.1.99/auth' -> '192.168.1.99'
    """
    if not text:
        return ""
    text_clean = text.strip()
    match = re.search(
        r'(?:https?://)?(?:www\.)?([a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(?:\.[a-zA-Z]{2,})+|(?:\d{1,3}\.){3}\d{1,3})',
        text_clean,
        re.IGNORECASE
    )
    if match:
        cand = match.group(1).lower().rstrip('/')
        ext = tldextract.extract(cand)
        reg_domain = getattr(ext, "top_domain_under_public_suffix", None) or ext.registered_domain
        if reg_domain:
            return reg_domain.lower()
        return cand
    return ""

def extract_link_text_mismatch_matrix(raw_email: str) -> Dict[str, Any]:
    """
    Parses HTML anchor tags using BeautifulSoup and evaluates Link-to-Text identity consistency.
    Compares the visible text string of every link against its actual hidden href target attribute.
    If the text string displays a legitimate brand domain (like 'paypal.com' or 'microsoft.com')
    or any recognizable brand identity while the hidden href points to an external/unrelated domain,
    flags an immediate identity mismatch anomaly ('Critical Deceptive Link').
    """
    if not raw_email or not isinstance(raw_email, str):
        return {
            "has_mismatch": False,
            "mismatch_count": 0,
            "total_anchors_evaluated": 0,
            "deceptive_links": [],
            "all_anchors": [],
            "matrix_status": "NO HYPERLINKS DETECTED",
            "badge": None
        }

    anchors_data = []
    seen_pairs = set()

    # 1. Parse HTML <a> tags using BeautifulSoup
    try:
        soup = BeautifulSoup(raw_email, "html.parser")
        for a in soup.find_all("a"):
            href = (a.get("href") or "").strip()
            visible_text = a.get_text(separator=" ", strip=True)
            if not href or href.startswith(("mailto:", "tel:", "javascript:", "#")):
                continue
            pair_key = (visible_text, href)
            if pair_key not in seen_pairs:
                seen_pairs.add(pair_key)
                anchors_data.append({
                    "visible_text": visible_text,
                    "href": href,
                    "source": "html_anchor"
                })
    except Exception as bs_err:
        print(f"[BeautifulSoup Parse Warning]: {bs_err}")

    # 2. Also check Markdown-style links: [visible_text](href)
    md_matches = re.findall(r'\[([^\]]+)\]\(((?:https?://|www\.)[^\s\)]+)\)', raw_email, re.IGNORECASE)
    for v_text, href in md_matches:
        v_text_clean = v_text.strip()
        href_clean = href.strip()
        pair_key = (v_text_clean, href_clean)
        if pair_key not in seen_pairs:
            seen_pairs.add(pair_key)
            anchors_data.append({
                "visible_text": v_text_clean,
                "href": href_clean,
                "source": "markdown_anchor"
            })

    total_evaluated = len(anchors_data)
    deceptive_links = []
    all_evaluated = []

    for item in anchors_data:
        visible_text = item["visible_text"]
        href = item["href"]

        # Normalize href scheme for parsing
        normalized_href = href if href.startswith(("http://", "https://")) else f"http://{href}"
        target_domain = extract_domain_from_string(normalized_href)
        if not target_domain:
            try:
                parsed_u = urllib.parse.urlparse(normalized_href)
                target_domain = parsed_u.netloc.split(":")[0].lower()
            except Exception:
                target_domain = normalized_href.split("/")[0].lower()

        # Extract domain from visible text
        displayed_domain = extract_domain_from_string(visible_text)
        visible_lower = visible_text.lower()

        # Identify any recognized brand referenced in visible text or displayed domain
        matched_brand_name = None
        matched_brand_key = None
        for brand_key, official_domains in KNOWN_BRAND_DOMAINS.items():
            disp_matches = displayed_domain and any(displayed_domain == od or displayed_domain.endswith("." + od) for od in official_domains)
            text_matches = brand_key in visible_lower
            if disp_matches or text_matches:
                matched_brand_key = brand_key
                matched_brand_name = BRAND_DISPLAY_NAMES.get(brand_key, brand_key.capitalize())
                break

        is_mismatch = False
        anomaly_type = "CONSISTENT"
        reason = "Visible text and hidden destination target match expected identity."

        # Case A: Visible text displays a domain explicitly (e.g. 'paypal.com' or 'https://www.paypal.com/signin')
        if displayed_domain:
            if matched_brand_key:
                official_domains = KNOWN_BRAND_DOMAINS[matched_brand_key]
                is_target_legit = any(target_domain == od or target_domain.endswith("." + od) for od in official_domains)
                if not is_target_legit:
                    is_mismatch = True
                    anomaly_type = "BRAND_DOMAIN_DECEPTION"
                    reason = f"Visible link text displays legitimate brand domain '{displayed_domain}' ({matched_brand_name}), but concealed href secretly routes to untrusted destination '{target_domain}'."
            else:
                # Generic domain discrepancy
                if displayed_domain != target_domain and not target_domain.endswith("." + displayed_domain):
                    is_mismatch = True
                    anomaly_type = "DOMAIN_TARGET_MISMATCH"
                    reason = f"Visible link text displays domain '{displayed_domain}', but concealed href directs user to different domain '{target_domain}'."

        # Case B: Visible text specifically mentions a recognized brand name without domain extension (e.g. 'PayPal Secure Login')
        elif matched_brand_key:
            official_domains = KNOWN_BRAND_DOMAINS[matched_brand_key]
            is_target_legit = any(target_domain == od or target_domain.endswith("." + od) for od in official_domains)
            if not is_target_legit:
                is_mismatch = True
                anomaly_type = "BRAND_NAME_IMPERSONATION"
                reason = f"Visible link text asserts '{matched_brand_name}' identity, but concealed href routes to unverified domain '{target_domain}'."

        record = {
            "visible_text": visible_text,
            "href": href,
            "displayed_domain": displayed_domain or (matched_brand_name.lower() + ".com" if matched_brand_name else "N/A"),
            "target_domain": target_domain,
            "matched_brand": matched_brand_name,
            "is_mismatch": is_mismatch,
            "anomaly_type": anomaly_type,
            "risk_level": "CRITICAL" if is_mismatch else "SAFE",
            "badge": "Critical Deceptive Link" if is_mismatch else "Consistent Anchor",
            "reason": reason
        }

        all_evaluated.append(record)
        if is_mismatch:
            deceptive_links.append(record)

    has_mismatch = len(deceptive_links) > 0
    return {
        "has_mismatch": has_mismatch,
        "mismatch_count": len(deceptive_links),
        "total_anchors_evaluated": total_evaluated,
        "deceptive_links": deceptive_links,
        "all_anchors": all_evaluated,
        "matrix_status": "CRITICAL DECEPTIVE LINK DETECTED" if has_mismatch else ("CONSISTENT ANCHORS" if total_evaluated > 0 else "NO HYPERLINKS DETECTED"),
        "badge": "Critical Deceptive Link" if has_mismatch else None
    }

def extract_links_from_email(email_text: str) -> List[str]:
    """
    Matches http:// or https:// patterns, www. links, and domain paths inside raw text bodies using regex,
    as well as extracting actual href attributes from HTML anchor tags using BeautifulSoup.
    Excludes email addresses and deduplicates URLs while preserving chronological appearance.
    """
    if not email_text:
        return []

    # 1. Extract hrefs from HTML anchor tags via BeautifulSoup
    html_hrefs = []
    try:
        soup = BeautifulSoup(email_text, "html.parser")
        for a in soup.find_all("a"):
            href = (a.get("href") or "").strip()
            if href and not href.startswith(("mailto:", "tel:", "javascript:", "#")):
                formatted_h = href if href.startswith(("http://", "https://")) else f"http://{href}"
                html_hrefs.append(formatted_h)
    except Exception:
        pass

    # 2. Mask out email addresses so their domains are not falsely extracted as links
    cleaned_text = re.sub(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', ' ', email_text)

    # Matches URLs with http(s)://, www., or domain strings with common TLDs (e.g. win-big-today.net/claim)
    url_pattern = r'(?:https?://|www\.)[^\s<>"\'\)\]\}]+|(?:\b[a-zA-Z0-9-]+\.)+(?:com|net|org|xyz|top|click|info|biz|club|online|site|live|shop|me|co|app|dev|io|ly|cc)(?:/[^\s<>"\'\)\]\}]*)?'
    raw_matches = re.findall(url_pattern, cleaned_text, re.IGNORECASE)

    # Deduplicate while preserving order (HTML href targets prioritized)
    seen = set()
    unique_urls = []
    for u in html_hrefs + raw_matches:
        cleaned = u.rstrip('.,;)"\'')
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            formatted = cleaned if cleaned.startswith(("http://", "https://")) else f"http://{cleaned}"
            unique_urls.append(formatted)
    return unique_urls

# Alias for backwards compatibility
extract_urls_from_text = extract_links_from_email

def parse_email_content(raw_email: str) -> Dict[str, Any]:
    """
    Parse email text into header components, body, embedded URLs, and NLP threat signals.
    Guarded with robust try-except handling to ensure no header parsing anomaly crashes the server.
    """
    if not raw_email or not isinstance(raw_email, str):
        return {
            "headers": {},
            "subject": "",
            "from": "",
            "reply_to": "",
            "body": "",
            "extracted_urls": [],
            "url_count": 0,
            "urgency_keywords_found": [],
            "urgency_score": 0.0,
            "from_reply_mismatch": 0,
            "suspicious_sender_domain": 0,
            "has_suspicious_attachment": 0,
            "sender_domain": ""
        }

    try:
        headers = {}
        lines = raw_email.splitlines()
        body_lines = []
        in_headers = True

        for line in lines:
            if in_headers:
                if not line.strip():
                    in_headers = False
                    continue
                if ":" in line:
                    key, val = line.split(":", 1)
                    k_clean = key.strip().lower()
                    if k_clean:
                        headers[k_clean] = val.strip()
                else:
                    body_lines.append(line)
            else:
                body_lines.append(line)

        body_text = "\n".join(body_lines) if body_lines else raw_email

        # Extract header fields safely with fallbacks
        subject = headers.get("subject", "")
        from_header = headers.get("from", "")
        reply_to = headers.get("reply-to", "")

        # Combine subject, all headers, and body text for full threat analysis
        headers_concat = " ".join(f"{k}: {v}" for k, v in headers.items())
        full_text = f"{subject} {headers_concat} {body_text}".lower()

        # Calculate urgency score
        urgency_matches = [kw for kw in URGENCY_KEYWORDS if kw in full_text]
        urgency_score = min(len(urgency_matches) / 3.0, 1.0)

        # Extract hyperlinks from entire email text (body and headers)
        extracted_urls = extract_links_from_email(raw_email)

        # Detect header mismatch & suspicious sender spoofing
        from_reply_mismatch = 0
        if from_header and reply_to and from_header.lower() != reply_to.lower():
            from_reply_mismatch = 1

        # Suspicious sender check
        from_lower = from_header.lower()
        reply_to_lower = reply_to.lower()
        sender_domain = from_lower.split('@')[-1].rstrip('>').strip() if '@' in from_lower else ""

        SUSPICIOUS_SENDER_PATTERNS = [
            "suspicious-domain", "suspicious", "hacker", "phish", "spoof", "alert-security",
            "verify-account", "security-update", "auth-update", "billing-update", "account-alert",
            "paypal-alert", "microsoft-365.com", "service-notification"
        ]
        HIGH_RISK_SENDER_TLDS = ["xyz", "top", "click", "work", "cfd", "buzz", "cam", "fit", "rest"]

        brand_in_header_or_subject = any(b in full_text for b in BRAND_KEYWORDS)
        is_free_email_sender = sender_domain in FREE_EMAIL_DOMAINS
        sender_tld = sender_domain.split('.')[-1].lower() if '.' in sender_domain else ""

        suspicious_sender_domain = 0
        # Explicit check for suspicious sender domains or keywords
        if any(p in from_lower or p in reply_to_lower for p in SUSPICIOUS_SENDER_PATTERNS):
            suspicious_sender_domain = 1
        elif sender_tld in HIGH_RISK_SENDER_TLDS:
            suspicious_sender_domain = 1
        elif brand_in_header_or_subject and is_free_email_sender:
            suspicious_sender_domain = 1
        elif brand_in_header_or_subject and sender_domain and not any(b in sender_domain for b in BRAND_KEYWORDS):
            suspicious_sender_domain = 1

        # Attachment detection in text/headers
        has_suspicious_attachment = 0
        attachment_patterns = [
            r'\.(exe|scr|vbs|js|zip|rar|iso|docm|xlsm|apk)\b',
            r'\.pdf\.exe\b',
            r'attachment:',
            r'content-disposition:\s*attachment'
        ]
        if any(re.search(pat, full_text) for pat in attachment_patterns):
            has_suspicious_attachment = 1

        # Compute specific Text Urgency & Panic Metric
        urgency_and_panic_metric = compute_text_urgency_panic_metric(full_text)

        # Compute Link-to-Text Mismatch Matrix via BeautifulSoup
        link_mismatch_matrix = extract_link_text_mismatch_matrix(raw_email)

        return {
            "headers": headers,
            "subject": subject,
            "from": from_header,
            "reply_to": reply_to,
            "body": body_text,
            "extracted_urls": extracted_urls,
            "url_count": len(extracted_urls),
            "urgency_keywords_found": urgency_matches,
            "urgency_score": round(urgency_score, 2),
            "from_reply_mismatch": from_reply_mismatch,
            "suspicious_sender_domain": suspicious_sender_domain,
            "has_suspicious_attachment": has_suspicious_attachment,
            "sender_domain": sender_domain,
            "urgency_and_panic_metric": urgency_and_panic_metric,
            "primary_text_verdict": urgency_and_panic_metric["primary_verdict"],
            "link_mismatch_matrix": link_mismatch_matrix,
            "has_deceptive_link": link_mismatch_matrix.get("has_mismatch", False)
        }
    except Exception as parse_error:
        print(f"[Safe Email Parser Fallback] Encountered exception: {parse_error}")
        urls = extract_links_from_email(str(raw_email))
        fallback_panic = compute_text_urgency_panic_metric(str(raw_email))
        fallback_mismatch = extract_link_text_mismatch_matrix(str(raw_email))
        return {
            "headers": {},
            "subject": "",
            "from": "",
            "reply_to": "",
            "body": str(raw_email),
            "extracted_urls": urls,
            "url_count": len(urls),
            "urgency_keywords_found": [],
            "urgency_score": 0.0,
            "from_reply_mismatch": 0,
            "suspicious_sender_domain": 0,
            "has_suspicious_attachment": 0,
            "sender_domain": "",
            "urgency_and_panic_metric": fallback_panic,
            "primary_text_verdict": fallback_panic["primary_verdict"],
            "link_mismatch_matrix": fallback_mismatch,
            "has_deceptive_link": fallback_mismatch.get("has_mismatch", False)
        }

