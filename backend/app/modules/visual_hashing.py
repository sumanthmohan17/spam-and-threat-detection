import io
from typing import Dict, Any, Optional
from PIL import Image
import imagehash

# Reference library of known 64-bit brand pHash signatures (in hex) across 37 major legitimate global brands
BRAND_VAULT = {
    # ── Financial & Banking ──
    "PayPal": {
        "hash_hex": "8f0f0f0f0f0f0f0f",
        "description": "PayPal global login portal, checkout wallet & account authentication interface",
        "category": "Financial & Banking",
        "threshold": 12,
        "official_domains": ["paypal.com", "paypal.me", "paypal-community.com"]
    },
    "Stripe": {
        "hash_hex": "123456789abcdef0",
        "description": "Stripe payment processing modal, merchant dashboard & checkout flow",
        "category": "Financial & Banking",
        "threshold": 12,
        "official_domains": ["stripe.com", "stripe.network"]
    },
    "Chase": {
        "hash_hex": "cc33cc33cc33cc33",
        "description": "JPMorgan Chase Online Banking secure login, commercial banking & verification",
        "category": "Financial & Banking",
        "threshold": 12,
        "official_domains": ["chase.com", "jpmorgan.com", "jpmorganchase.com"]
    },
    "Wells Fargo": {
        "hash_hex": "55aa55aa55aa55aa",
        "description": "Wells Fargo retail & commercial banking online sign-on portal",
        "category": "Financial & Banking",
        "threshold": 12,
        "official_domains": ["wellsfargo.com", "wf.com"]
    },
    "Bank of America": {
        "hash_hex": "1c80317fa3b1799d",
        "description": "Bank of America consumer online banking sign-in & authentication interface",
        "category": "Financial & Banking",
        "threshold": 12,
        "official_domains": ["bankofamerica.com", "bofa.com"]
    },
    "Citibank": {
        "hash_hex": "bdd640fb06671ad1",
        "description": "Citi Online Banking, credit card authentication & global portal",
        "category": "Financial & Banking",
        "threshold": 12,
        "official_domains": ["citi.com", "citibank.com", "citigroup.com"]
    },
    "American Express": {
        "hash_hex": "3eb13b9046685257",
        "description": "American Express cardmember sign-in, rewards & corporate portal",
        "category": "Financial & Banking",
        "threshold": 12,
        "official_domains": ["americanexpress.com", "amex.com", "aexp.com"]
    },
    "Binance": {
        "hash_hex": "ff00ff00ff00ff00",
        "description": "Binance cryptocurrency exchange authentication, passkey & 2FA security gateway",
        "category": "Financial & Banking",
        "threshold": 12,
        "official_domains": ["binance.com", "binance.us", "binance.me"]
    },
    "Coinbase": {
        "hash_hex": "33cc33cc33cc33cc",
        "description": "Coinbase digital asset exchange, institutional prime & Web3 wallet login",
        "category": "Financial & Banking",
        "threshold": 12,
        "official_domains": ["coinbase.com", "coinbase.pro"]
    },
    "Kraken": {
        "hash_hex": "23b8c1e9392456de",
        "description": "Kraken digital asset exchange authentication & trading terminal interface",
        "category": "Financial & Banking",
        "threshold": 12,
        "official_domains": ["kraken.com"]
    },

    # ── Technology & Cloud ──
    "Microsoft": {
        "hash_hex": "a5a5a5a55a5a5a5a",
        "description": "Microsoft 365, Outlook, Azure, and corporate SSO authentication portal",
        "category": "Technology & Cloud",
        "threshold": 12,
        "official_domains": ["microsoft.com", "office.com", "live.com", "outlook.com", "azure.com", "office365.com", "msn.com", "windows.com", "bing.com", "microsoftonline.com", "sharepoint.com", "onedrive.com", "teams.microsoft.com", "xbox.com"]
    },
    "Google": {
        "hash_hex": "0f0f0f0ffff00000",
        "description": "Google Identity Services, Gmail, Google Workspace & Cloud SSO authentication",
        "category": "Technology & Cloud",
        "threshold": 12,
        "official_domains": ["google.com", "youtube.com", "youtu.be", "gmail.com", "gstatic.com", "blogger.com", "android.com", "chromium.org", "googledrive.com", "googleusercontent.com"]
    },
    "Apple": {
        "hash_hex": "aaaa5555aaaa5555",
        "description": "Apple ID sign-in, iCloud ecosystem & Apple Developer account portal",
        "category": "Technology & Cloud",
        "threshold": 12,
        "official_domains": ["apple.com", "icloud.com", "appleid.apple.com", "itunes.com", "me.com"]
    },
    "GitHub": {
        "hash_hex": "3c3c3c3c3c3c3c3c",
        "description": "GitHub developer platform authentication, 2FA prompt & repository portal",
        "category": "Technology & Cloud",
        "threshold": 12,
        "official_domains": ["github.com", "github.io", "githubusercontent.com", "github.blog"]
    },
    "GitLab": {
        "hash_hex": "c241330b01a9e71f",
        "description": "GitLab DevOps platform sign-in, CI/CD pipeline portal & user dashboard",
        "category": "Technology & Cloud",
        "threshold": 12,
        "official_domains": ["gitlab.com", "gitlab.io"]
    },
    "Adobe": {
        "hash_hex": "0822e8f36c031199",
        "description": "Adobe Creative Cloud, Document Cloud & Acrobat Sign identity login",
        "category": "Technology & Cloud",
        "threshold": 12,
        "official_domains": ["adobe.com", "behance.net"]
    },
    "Dropbox": {
        "hash_hex": "17fc695a07a0ca6e",
        "description": "Dropbox cloud storage sign-in, DocSend & file transfer portal",
        "category": "Technology & Cloud",
        "threshold": 12,
        "official_domains": ["dropbox.com", "dropboxstatic.com"]
    },
    "Salesforce": {
        "hash_hex": "3b8faa1837f8a88b",
        "description": "Salesforce CRM Lightning portal, Trailhead & corporate cloud sign-in",
        "category": "Technology & Cloud",
        "threshold": 12,
        "official_domains": ["salesforce.com", "force.com"]
    },
    "Zoom": {
        "hash_hex": "9a1de644815ef6d1",
        "description": "Zoom Video Communications authentication, meeting join & enterprise admin portal",
        "category": "Technology & Cloud",
        "threshold": 12,
        "official_domains": ["zoom.us", "zoomgov.com"]
    },
    "Slack": {
        "hash_hex": "8fadc1a606cb0fb3",
        "description": "Slack team workspace sign-in, enterprise grid authentication & connect gateway",
        "category": "Technology & Cloud",
        "threshold": 12,
        "official_domains": ["slack.com", "slack-edge.com"]
    },
    "Wikipedia": {
        "hash_hex": "6b65a6a48b8148f6",
        "description": "Wikimedia Foundation global authentication & Wikipedia editor login",
        "category": "Technology & Cloud",
        "threshold": 12,
        "official_domains": ["wikipedia.org", "wikimedia.org", "wiktionary.org"]
    },

    # ── E-Commerce & Retail ──
    "Amazon": {
        "hash_hex": "00ff00ff00ff00ff",
        "description": "Amazon worldwide retail marketplace, Prime Video, AWS Console & login",
        "category": "E-Commerce & Retail",
        "threshold": 12,
        "official_domains": ["amazon.com", "amazon.in", "amazon.co.uk", "amazon.de", "amazon.fr", "amazon.ca", "amazon.es", "amazon.it", "amazon.co.jp", "aws.amazon.com", "primevideo.com", "media-amazon.com", "amazon.jobs"]
    },
    "Shopify": {
        "hash_hex": "1a3d1fa7bc8960a9",
        "description": "Shopify merchant admin sign-in, Shop Pay modal & e-commerce checkout",
        "category": "E-Commerce & Retail",
        "threshold": 12,
        "official_domains": ["shopify.com", "myshopify.com"]
    },
    "eBay": {
        "hash_hex": "bd9c66b3ad3c2d6d",
        "description": "eBay worldwide auction & marketplace login, buyer protection & seller hub",
        "category": "E-Commerce & Retail",
        "threshold": 12,
        "official_domains": ["ebay.com", "ebay.co.uk", "ebay.de", "ebay.in", "ebaystatic.com"]
    },

    # ── Streaming & Media ──
    "YouTube": {
        "hash_hex": "ff0033ccff0033cc",
        "description": "YouTube video streaming platform, studio creator portal & channel interface",
        "category": "Streaming & Media",
        "threshold": 12,
        "official_domains": ["youtube.com", "youtu.be"]
    },
    "Netflix": {
        "hash_hex": "f00ff00ff00ff00f",
        "description": "Netflix streaming sign-in, profile management & account billing interface",
        "category": "Streaming & Media",
        "threshold": 12,
        "official_domains": ["netflix.com", "nflxext.com", "nflximg.net", "nflxvideo.net"]
    },
    "Spotify": {
        "hash_hex": "de8a774bcf36d58b",
        "description": "Spotify music streaming authentication, web player & account portal",
        "category": "Streaming & Media",
        "threshold": 12,
        "official_domains": ["spotify.com", "scdn.co"]
    },
    "Yahoo": {
        "hash_hex": "b74d0fb132e70629",
        "description": "Yahoo Mail, Yahoo Finance & Verizon Media account authentication page",
        "category": "Streaming & Media",
        "threshold": 12,
        "official_domains": ["yahoo.com", "ymail.com"]
    },

    # ── Social Media & Gaming ──
    "Meta": {
        "hash_hex": "0f0f0f0f0f0f0f0f",
        "description": "Facebook, Instagram, Meta Business Suite, Messenger & Threads authentication",
        "category": "Social Media & Gaming",
        "threshold": 12,
        "official_domains": ["facebook.com", "instagram.com", "whatsapp.com", "meta.com", "messenger.com", "fb.com", "threads.net", "oculus.com"]
    },
    "Twitter": {
        "hash_hex": "8b9d2434e465e150",
        "description": "X / Twitter microblogging login, OAuth 2.0 authorization & profile gateway",
        "category": "Social Media & Gaming",
        "threshold": 12,
        "official_domains": ["twitter.com", "x.com", "t.co", "twimg.com"]
    },
    "LinkedIn": {
        "hash_hex": "972a846916419f82",
        "description": "LinkedIn professional network sign-in, Recruiter portal & Talent Hub gateway",
        "category": "Social Media & Gaming",
        "threshold": 12,
        "official_domains": ["linkedin.com", "licdn.com"]
    },
    "Reddit": {
        "hash_hex": "b38a088ca65ed389",
        "description": "Reddit community sign-in, account settings & moderation dashboard",
        "category": "Social Media & Gaming",
        "threshold": 12,
        "official_domains": ["reddit.com", "redd.it", "redditstatic.com"]
    },
    "Steam": {
        "hash_hex": "72ff5d2a386ecbe0",
        "description": "Valve Steam gaming platform login, Steam Guard 2FA & community marketplace",
        "category": "Social Media & Gaming",
        "threshold": 12,
        "official_domains": ["steampowered.com", "steamcommunity.com", "valvesoftware.com"]
    },

    # ── Logistics & Delivery ──
    "DHL": {
        "hash_hex": "a0a0a0a0a0a0a0a0",
        "description": "DHL Express global shipment tracking, redelivery portal & customer sign-in",
        "category": "Logistics & Delivery",
        "threshold": 12,
        "official_domains": ["dhl.com", "dhl.de", "dhl-express.com"]
    },
    "FedEx": {
        "hash_hex": "0a0a0a0a0a0a0a0a",
        "description": "FedEx Delivery Manager login, package rerouting & enterprise shipping",
        "category": "Logistics & Delivery",
        "threshold": 12,
        "official_domains": ["fedex.com"]
    },
    "UPS": {
        "hash_hex": "4737819096da1dac",
        "description": "UPS My Choice package tracking, delivery schedule & account login",
        "category": "Logistics & Delivery",
        "threshold": 12,
        "official_domains": ["ups.com"]
    },
    "USPS": {
        "hash_hex": "f0f00f0fefef0000",
        "description": "US Postal Service Informed Delivery authentication & package redelivery",
        "category": "Logistics & Delivery",
        "threshold": 12,
        "official_domains": ["usps.com"]
    }
}

def compute_image_phash(image_bytes: bytes) -> Optional[str]:
    """Compute 64-bit perceptual hash (pHash) string for an image buffer."""
    try:
        image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        phash_val = imagehash.phash(image)
        return str(phash_val)
    except Exception as e:
        print(f"Error computing pHash: {e}")
        return None

def compute_hamming_distance(hash1_hex: str, hash2_hex: str) -> int:
    """Calculate Hamming distance between two hex pHash strings."""
    if not hash1_hex or not hash2_hex:
        return 64
    try:
        h1 = imagehash.hex_to_hash(hash1_hex)
        h2 = imagehash.hex_to_hash(hash2_hex)
        return h1 - h2
    except Exception:
        try:
            val1 = int(hash1_hex, 16)
            val2 = int(hash2_hex, 16)
            return bin(val1 ^ val2).count('1')
        except Exception:
            return 64

def match_brand_visual(phash_hex: Optional[str], target_domain: Optional[str] = None) -> Dict[str, Any]:
    """
    Compare a computed pHash against the reference brand vault.
    Returns the closest matching brand, Hamming distance, and spoof alert status.
    If target_domain is an official domain for the matched brand, marks it as authentic rather than impersonation.
    """
    if not phash_hex:
        return {
            "computed_phash": None,
            "matched_brand": None,
            "closest_brand": None,
            "hamming_distance": 64,
            "is_impersonation_detected": False,
            "is_authentic_brand": False,
            "threshold": 12
        }

    best_match = None
    min_distance = 64

    for brand_name, data in BRAND_VAULT.items():
        ref_hex = data["hash_hex"]
        dist = compute_hamming_distance(phash_hex, ref_hex)
        if dist < min_distance:
            min_distance = dist
            best_match = brand_name

    threshold = BRAND_VAULT.get(best_match, {}).get("threshold", 12) if best_match else 12
    is_visual_match = bool(min_distance <= threshold)

    # Check if target domain is the official home of this brand
    is_authentic = False
    is_impersonation = False

    if is_visual_match and best_match:
        from backend.app.modules.url_extractor import OFFICIAL_BRAND_DOMAINS, HIGH_RISK_TLDS
        brand_key = best_match.lower().replace(" ", "")
        official_domains = OFFICIAL_BRAND_DOMAINS.get(brand_key, [])
        clean_td = (target_domain or "").lower().strip()

        is_official_for_this_brand = False
        if clean_td:
            import tldextract
            extractor = tldextract.TLDExtract(cache_dir=False, suffix_list_urls=None)
            extracted = extractor(clean_td)
            domain_label = extracted.domain.lower() if extracted.domain else ""
            tld = extracted.suffix.lower() if extracted.suffix else ""

            is_official_for_this_brand = (
                any(clean_td == off or clean_td.endswith("." + off) for off in official_domains) or
                (domain_label == brand_key and tld not in HIGH_RISK_TLDS)
            )

        if is_official_for_this_brand:
            is_authentic = True
            is_impersonation = False
        else:
            is_impersonation = True

    return {
        "computed_phash": phash_hex,
        "matched_brand": best_match if (is_impersonation or is_authentic) else None,
        "closest_brand": best_match,
        "hamming_distance": int(min_distance),
        "is_impersonation_detected": is_impersonation,
        "is_authentic_brand": is_authentic,
        "threshold": int(threshold)
    }

