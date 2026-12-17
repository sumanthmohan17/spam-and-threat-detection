import re
import math
from typing import Dict, Any
from urllib.parse import urlparse
import tldextract

KNOWN_SHORTENERS = {
    "bit.ly", "goo.gl", "tinyurl.com", "ow.ly", "t.co", "is.gd", "buff.ly",
    "adf.ly", "bit.do", "mcaf.ee", "su.pr", "cutt.ly", "shorturl.at", "rb.gy", "urlr.me"
}

HIGH_RISK_TLDS = {
    "xyz", "top", "tk", "ml", "ga", "cf", "gq", "work", "click", "link",
    "zip", "mov", "cc", "ru", "su", "monster", "buzz", "space", "site",
    "online", "tech", "icu", "website", "shop", "cfd", "vip", "fit", "rest", "cam"
}

FREE_HOSTING_SUFFIXES = (
    "firebaseapp.com", "web.app", "weeblysite.com", "000webhostapp.com",
    "blogspot.com", "herokuapp.com", "vercel.app", "netlify.app", "pages.dev",
    "duckdns.org", "ngrok.io", "xsph.ru", "lima-city.de", "wixsite.com",
    "godaddysites.com", "workers.dev", "repl.co", "glitch.me"
)

OFFICIAL_BRAND_DOMAINS = {
    "paypal": ["paypal.com", "paypal.me", "paypal-community.com"],
    "microsoft": ["microsoft.com", "office.com", "live.com", "outlook.com", "azure.com", "office365.com", "msn.com", "windows.com", "bing.com", "microsoftonline.com", "sharepoint.com", "onedrive.com", "teams.microsoft.com", "xbox.com"],
    "google": ["google.com", "youtube.com", "youtu.be", "gmail.com", "gstatic.com", "blogger.com", "android.com", "chromium.org", "googledrive.com", "googleusercontent.com"],
    "apple": ["apple.com", "icloud.com", "appleid.apple.com", "itunes.com", "me.com"],
    "github": ["github.com", "github.io", "githubusercontent.com", "github.blog"],
    "gitlab": ["gitlab.com", "gitlab.io"],
    "stripe": ["stripe.com", "stripe.network"],
    "amazon": ["amazon.com", "amazon.in", "amazon.co.uk", "amazon.de", "amazon.fr", "amazon.ca", "amazon.es", "amazon.it", "amazon.co.jp", "aws.amazon.com", "primevideo.com", "media-amazon.com", "amazon.jobs"],
    "netflix": ["netflix.com", "nflxext.com", "nflximg.net", "nflxvideo.net"],
    "youtube": ["youtube.com", "youtu.be"],
    "chase": ["chase.com", "jpmorgan.com", "jpmorganchase.com"],
    "wellsfargo": ["wellsfargo.com", "wf.com"],
    "bankofamerica": ["bankofamerica.com", "bofa.com"],
    "citibank": ["citi.com", "citibank.com", "citigroup.com"],
    "americanexpress": ["americanexpress.com", "amex.com", "aexp.com"],
    "binance": ["binance.com", "binance.us", "binance.me"],
    "coinbase": ["coinbase.com", "coinbase.pro"],
    "kraken": ["kraken.com"],
    "meta": ["facebook.com", "instagram.com", "whatsapp.com", "meta.com", "messenger.com", "fb.com", "threads.net", "oculus.com"],
    "twitter": ["twitter.com", "x.com", "t.co", "twimg.com"],
    "linkedin": ["linkedin.com", "licdn.com"],
    "adobe": ["adobe.com", "behance.net"],
    "dropbox": ["dropbox.com", "dropboxstatic.com"],
    "salesforce": ["salesforce.com", "force.com"],
    "zoom": ["zoom.us", "zoomgov.com"],
    "slack": ["slack.com", "slack-edge.com"],
    "yahoo": ["yahoo.com", "ymail.com"],
    "reddit": ["reddit.com", "redd.it", "redditstatic.com"],
    "wikipedia": ["wikipedia.org", "wikimedia.org", "wiktionary.org"],
    "steam": ["steampowered.com", "steamcommunity.com", "valvesoftware.com"],
    "shopify": ["shopify.com", "myshopify.com"],
    "ebay": ["ebay.com", "ebay.co.uk", "ebay.de", "ebay.in", "ebaystatic.com"],
    "spotify": ["spotify.com", "scdn.co"],
    "dhl": ["dhl.com", "dhl.de", "dhl-express.com"],
    "fedex": ["fedex.com"],
    "ups": ["ups.com"],
    "usps": ["usps.com"],
    "nptel": ["nptel.ac.in", "nptel.iitm.ac.in", "iitm.ac.in"]
}

HIGH_AUTHORITY_LEGITIMATE_DOMAINS = {
    "youtube.com", "google.com", "wikipedia.org", "wikimedia.org", "reddit.com",
    "linkedin.com", "apple.com", "microsoft.com", "amazon.com", "netflix.com",
    "github.com", "gitlab.com", "twitter.com", "x.com", "facebook.com", "instagram.com",
    "whatsapp.com", "spotify.com", "zoom.us", "cloudflare.com", "stackoverflow.com",
    "yahoo.com", "bbc.com", "cnn.com", "nytimes.com", "medium.com", "dropbox.com",
    "twitch.tv", "pinterest.com", "quora.com", "imdb.com", "wordpress.org",
    "adobe.com", "salesforce.com", "ebay.com", "shopify.com", "craigslist.org",
    "espn.com", "weather.com", "archive.org", "duckduckgo.com",
    "nptel.ac.in", "nptel.iitm.ac.in", "iitm.ac.in", "iitkgp.ac.in", "swayam.gov.in"
}

HIGH_AUTHORITY_LEGITIMATE_SLDS = {
    "youtube", "google", "wikipedia", "wikimedia", "reddit", "linkedin",
    "apple", "microsoft", "amazon", "netflix", "github", "gitlab", "twitter",
    "facebook", "instagram", "whatsapp", "spotify", "zoom", "cloudflare",
    "stackoverflow", "yahoo", "bbc", "cnn", "nytimes", "medium", "dropbox",
    "twitch", "pinterest", "quora", "imdb", "wordpress", "adobe", "salesforce",
    "ebay", "shopify", "paypal", "stripe", "chase", "bankofamerica", "wellsfargo",
    "citi", "americanexpress", "binance", "coinbase", "kraken", "dhl", "fedex",
    "ups", "usps", "slack", "steam", "steampowered", "archive", "duckduckgo"
}

SUSPICIOUS_KEYWORDS = [
    "login", "verify", "secure", "account", "update", "banking",
    "password", "credential", "signin", "confirm", "token", "webscr",
    "cmd", "auth", "validation", "suspended", "wallet", "checkout",
    "billing", "restore", "resolve", "unauthorized", "activity", "notice",
    "support", "service", "security", "re-activate", "verification"
]

def calculate_shannon_entropy(text: str) -> float:
    """Calculate Shannon entropy of a given string."""
    if not text:
        return 0.0
    prob = [float(text.count(c)) / len(text) for c in set(text)]
    return round(-sum(p * math.log2(p) for p in prob), 4)

def is_ip_address(hostname: str) -> bool:
    """Check if the hostname is a raw IPv4 or IPv6 address or octal/hex IP."""
    ip_pattern = r"^(\d{1,3}\.){3}\d{1,3}$"
    if re.match(ip_pattern, hostname):
        return True
    if hostname.startswith("0x") or hostname.startswith("0o"):
        return True
    return False

def levenshtein_distance(s1: str, s2: str) -> int:
    """Calculate Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)

    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    return previous_row[-1]

def detect_brand_spoofing(url_str: str, domain_str: str, subdomain_str: str, domain_label: str = "", tld: str = "", is_ip: bool = False) -> Dict[str, Any]:
    """
    Detect if URL deceptively impersonates or references a protected brand.
    Accurately isolates genuine attacks (subdomain nesting, typosquatting, compound domains, IP hosts)
    while never false-flagging official international brand properties (e.g. amazon.in, google.de, apple.ca, github.com).
    """
    url_lower = url_str.lower()
    domain_lower = domain_str.lower()
    subdomain_lower = subdomain_str.lower()
    parsed_path = urlparse(url_str if url_str.startswith(("http://", "https://")) else "http://" + url_str).path.lower()

    if not domain_label:
        domain_parts = domain_lower.split('.')
        domain_label = domain_parts[0] if len(domain_parts) > 0 else domain_lower

    # 0. Global Authentic Property Check:
    # If the domain is an official domain of ANY brand in our vault or high-authority platform,
    # it is an authentic enterprise asset and cannot be typosquatting or spoofing another brand.
    for b_name, b_domains in OFFICIAL_BRAND_DOMAINS.items():
        clean_b = b_name.lower().replace(" ", "")
        if (
            any(domain_lower == off or domain_lower.endswith('.' + off) for off in b_domains) or
            (domain_label == clean_b and tld not in HIGH_RISK_TLDS and not is_ip)
        ):
            return {
                "is_brand_spoofed": False,
                "is_typosquatted": False,
                "is_subdomain_nested": False,
                "target_brand": None
            }

    spoof_detected = False
    typosquat_detected = False
    subdomain_nesting = False
    target_brand = None

    for brand, official_domains in OFFICIAL_BRAND_DOMAINS.items():
        brand_clean = brand.lower().replace(" ", "")

        # 1. Authentic Official Domain Check:
        # Matches official domains list OR primary brand SLD on a standard, non-high-risk TLD
        is_official = (
            any(domain_lower == off or domain_lower.endswith('.' + off) for off in official_domains) or
            (domain_label == brand_clean and tld not in HIGH_RISK_TLDS and not is_ip)
        )
        if is_official:
            continue

        # 2. Subdomain Brand Nesting (e.g. paypal.com.verify-user.xyz, amazon.com.billing-update.click)
        if brand_clean in subdomain_lower or any(off in subdomain_lower for off in official_domains):
            subdomain_nesting = True
            spoof_detected = True
            target_brand = brand_clean

        # 3. Typosquatting / Homoglyph Token Analysis (e.g. paypa1, micros0ft, g00gle, app1e)
        tokens = re.split(r'[-_.]+', domain_label)
        for tok in tokens:
            if not tok or len(tok) < 4:
                continue
            dist = levenshtein_distance(tok, brand_clean)
            if 1 <= dist <= 2:
                typosquat_detected = True
                spoof_detected = True
                target_brand = brand_clean

        # 4. Deceptive Compound Brand Domain (e.g. amazon-verify.com, chase-security-login.top)
        if brand_clean in domain_label and domain_label != brand_clean:
            spoof_detected = True
            target_brand = brand_clean

        # 5. Raw IP Host with Brand Lure in Path (e.g. http://192.168.1.50/paypal-verify/login.php)
        if is_ip and brand_clean in url_lower:
            spoof_detected = True
            target_brand = brand_clean

        # 6. High-Risk TLD Burner Domain with Brand in Path or Domain (e.g. http://attacker.xyz/paypal/)
        if tld in HIGH_RISK_TLDS and brand_clean in url_lower:
            spoof_detected = True
            target_brand = brand_clean

        # 7. Unverified Domain with Brand Name + Credential Harvesting Path
        credential_lures = ["login", "verify", "signin", "password", "credential", "account", "banking", "wallet", "suspended", "checkout"]
        if brand_clean in url_lower and any(lure in parsed_path for lure in credential_lures):
            spoof_detected = True
            target_brand = brand_clean

    return {
        "is_brand_spoofed": spoof_detected,
        "is_typosquatted": typosquat_detected,
        "is_subdomain_nested": subdomain_nesting,
        "target_brand": target_brand
    }

def extract_url_features(url: str) -> Dict[str, Any]:
    """
    Extract comprehensive structural, lexical, and behavioral threat features from a URL.
    """
    if not url.startswith(("http://", "https://")):
        url_formatted = "http://" + url
    else:
        url_formatted = url

    parsed = urlparse(url_formatted)
    extracted = tldextract.extract(url_formatted)

    domain = f"{extracted.domain}.{extracted.suffix}" if extracted.suffix else extracted.domain
    domain_label = extracted.domain.lower() if extracted.domain else ""
    subdomain = extracted.subdomain
    subdomain_count = len(subdomain.split('.')) if subdomain else 0
    tld = extracted.suffix.lower() if extracted.suffix else ""

    hostname = parsed.netloc.split(':')[0]
    try:
        port_num = parsed.port
    except ValueError:
        port_num = None
    has_custom_port = 1 if port_num and port_num not in [80, 443] else 0
    uses_ip = 1 if is_ip_address(hostname) else 0

    is_shortened = 1 if domain.lower() in KNOWN_SHORTENERS or hostname.lower() in KNOWN_SHORTENERS else 0
    is_high_risk_tld = 1 if tld in HIGH_RISK_TLDS else 0

    special_chars = sum(url.count(c) for c in ['@', '-', '_', '?', '=', '%', '&', '$', '!'])
    path_segments = [p for p in parsed.path.split('/') if p]

    url_lower = url.lower()
    suspicious_keyword_count = sum(url_lower.count(kw) for kw in SUSPICIOUS_KEYWORDS)

    brand_res = detect_brand_spoofing(url, domain, subdomain, domain_label=domain_label, tld=tld, is_ip=bool(uses_ip))
    has_at_symbol = 1 if '@' in url else 0

    # Query & path signals
    has_encoded_query = 1 if re.search(r'(token|auth|id|email|redirect)=', url_lower) else 0
    has_exec_extension = 1 if re.search(r'\.(exe|apk|scr|zip|vbs|iso|php|cgi|aspx)$', parsed.path.lower()) else 0

    # Check if official brand or high-authority domain
    is_official_domain = False
    for brand, official_domains in OFFICIAL_BRAND_DOMAINS.items():
        brand_clean = brand.lower().replace(" ", "")
        if (
            any(domain.lower() == off or domain.lower().endswith('.' + off) for off in official_domains) or
            (domain_label == brand_clean and tld not in HIGH_RISK_TLDS and not uses_ip)
        ):
            is_official_domain = True
            break

    is_high_authority = bool(
        is_official_domain or
        domain.lower() in HIGH_AUTHORITY_LEGITIMATE_DOMAINS or
        any(domain.lower().endswith("." + d) for d in HIGH_AUTHORITY_LEGITIMATE_DOMAINS) or
        (domain_label in HIGH_AUTHORITY_LEGITIMATE_SLDS and tld not in HIGH_RISK_TLDS and not uses_ip) or
        tld in ["gov", "edu", "mil"]
    )

    url_len_safe = max(len(url), 1)
    digit_count = sum(c.isdigit() for c in url)
    letter_count = sum(c.isalpha() for c in url)
    domain_lower = domain.lower()
    is_free_host = int(
        any(domain_lower == h or domain_lower.endswith("." + h) for h in FREE_HOSTING_SUFFIXES)
        or ("ipfs.io/ipfs/" in url_lower)
    )

    return {
        "url": str(url),
        "url_length": int(len(url)),
        "domain_length": int(len(domain)),
        "is_https": int(1 if parsed.scheme == "https" else 0),
        "uses_ip": int(uses_ip),
        "subdomain_count": int(subdomain_count),
        "is_shortened": int(is_shortened),
        "is_high_risk_tld": int(is_high_risk_tld),
        "hyphen_count": int(domain.count('-')),
        "entropy": float(calculate_shannon_entropy(url)),
        "domain_entropy": float(calculate_shannon_entropy(domain_lower)),
        "special_char_count": int(special_chars),
        "path_depth": int(len(path_segments)),
        "is_brand_spoofed": int(1 if brand_res["is_brand_spoofed"] else 0),
        "is_typosquatted": int(1 if brand_res["is_typosquatted"] else 0),
        "is_subdomain_nested": int(1 if brand_res["is_subdomain_nested"] else 0),
        "target_brand": brand_res["target_brand"],
        "suspicious_keyword_count": int(suspicious_keyword_count),
        "has_at_symbol": int(has_at_symbol),
        "has_custom_port": int(has_custom_port),
        "has_encoded_query": int(has_encoded_query),
        "has_exec_extension": int(has_exec_extension),
        "digit_count": int(digit_count),
        "digit_ratio": round(digit_count / url_len_safe, 4),
        "letter_ratio": round(letter_count / url_len_safe, 4),
        "dot_count": int(url.count('.')),
        "slash_count": int(url.count('/')),
        "query_length": int(len(parsed.query)),
        "tld_length": int(len(tld)),
        "has_www": int(1 if subdomain.lower().startswith("www") else 0),
        "is_free_host": int(is_free_host),
        "is_official_domain": bool(is_official_domain),
        "is_high_authority": bool(is_high_authority),
        "domain": str(domain),
        "subdomain": str(subdomain),
        "hostname": str(hostname),
        "tld": str(tld)
    }


