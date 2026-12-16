import asyncio
import os
import sys
import httpx
from groq import Groq
from dotenv import load_dotenv

from dotenv import dotenv_values

env_path = os.path.abspath(".env")
print(f"Reading configuration directly from: {env_path}")
env_config = dotenv_values(env_path)

GROQ_KEY = (env_config.get("GROQ_API_KEY") or "").strip()
VT_KEY = (env_config.get("VIRUSTOTAL_API_KEY") or "").strip()
GSB_KEY = (env_config.get("GOOGLE_SAFE_BROWSING_API_KEY") or "").strip()

def mask_key(k: str) -> str:
    if not k:
        return "<EMPTY>"
    if len(k) <= 8:
        return k[:2] + "..." + k[-2:]
    return k[:6] + "..." + k[-4:] + f" (len={len(k)})"

def test_groq():
    print("--- [1/3] Testing Groq LLM API ---")
    print(f"Loaded GROQ_API_KEY: {mask_key(GROQ_KEY)}")
    if not GROQ_KEY:
        print("[FAIL] GROQ_API_KEY is empty in .env!")
        return False
    try:
        client = Groq(api_key=GROQ_KEY)
        models_list = client.models.list()
        active_models = [m.id for m in models_list.data]
        print(f"Available Groq Models: {active_models}")

        # Pick text generation model
        text_models = [m for m in active_models if m not in ["whisper-large-v3-turbo", "whisper-large-v3", "meta-llama/llama-prompt-guard-2-22m", "meta-llama/llama-prompt-guard-2-86m"]]
        target_model = text_models[0] if text_models else active_models[0]

        res = client.chat.completions.create(
            model=target_model,
            messages=[{"role": "user", "content": "Analyze security threat for phishing URL http://192.168.1.1/login. Respond with short 1-sentence JSON: {\"reasoning\": \"Phishing URL uses IP host\", \"recommended_action\": \"BLOCK\"}"}],
            max_tokens=60
        )
        print(f"[OK] Groq API Text Generation Success using model '{target_model}':\n    Output: {res.choices[0].message.content.strip()}")
        return target_model
    except Exception as e:
        print(f"[FAIL] Groq API Error: {e}")
        return False

async def test_virustotal():
    print("\n--- [2/3] Testing VirusTotal v3 API ---")
    print(f"Loaded VIRUSTOTAL_API_KEY: {mask_key(VT_KEY)}")
    if not VT_KEY:
        print("[FAIL] VIRUSTOTAL_API_KEY is empty in .env!")
        return False
    
    import base64
    test_url = "https://www.google.com"
    url_id = base64.urlsafe_b64encode(test_url.encode()).decode().strip("=")
    headers = {"x-apikey": VT_KEY}

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(f"https://www.virustotal.com/api/v3/urls/{url_id}", headers=headers)
            print(f"VirusTotal Response HTTP Status: {resp.status_code}")
            if resp.status_code == 200:
                data = resp.json()
                stats = data.get("data", {}).get("attributes", {}).get("last_analysis_stats", {})
                print(f"[OK] VirusTotal API Success: {stats}")
                return True
            elif resp.status_code == 404:
                print(f"[OK] VirusTotal API Key Valid (URL returned 404 not yet scanned).")
                return True
            else:
                print(f"[FAIL] VirusTotal HTTP {resp.status_code}: {resp.text}")
                return False
    except Exception as e:
        print(f"[FAIL] VirusTotal API Request Error: {e}")
        return False

async def test_safe_browsing():
    print("\n--- [3/3] Testing Google Safe Browsing v4 API ---")
    print(f"Loaded GOOGLE_SAFE_BROWSING_API_KEY: {mask_key(GSB_KEY)}")
    if not GSB_KEY:
        print("[FAIL] GOOGLE_SAFE_BROWSING_API_KEY is empty in .env!")
        return False

    endpoint = f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={GSB_KEY}"
    payload = {
        "client": {"clientId": "threat-detector", "clientVersion": "1.0.0"},
        "threatInfo": {
            "threatTypes": ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE"],
            "platformTypes": ["ANY_PLATFORM"],
            "threatEntryTypes": ["URL"],
            "threatEntries": [{"url": "testsafebrowsing.appspot.com/s/phishing.html"}]
        }
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(endpoint, json=payload)
            print(f"Safe Browsing Response HTTP Status: {resp.status_code}")
            if resp.status_code == 200:
                data = resp.json()
                matches = data.get("matches", [])
                print(f"[OK] Google Safe Browsing API Success: Found {len(matches)} matches.")
                if matches:
                    print(f"    Threat Match Details: {matches[0]}")
                return True
            else:
                print(f"[FAIL] Safe Browsing HTTP {resp.status_code}: {resp.text}")
                return False
    except Exception as e:
        print(f"[FAIL] Safe Browsing Request Error: {e}")
        return False

async def main():
    print("================ API KEY VERIFICATION SUITE ================")
    groq_model = test_groq()
    vt_ok = await test_virustotal()
    gsb_ok = await test_safe_browsing()
    print("============================================================")
    print(f"Groq API Working: {groq_model if groq_model else 'FAILED (401)'}")
    print(f"VirusTotal API Working: {vt_ok}")
    print(f"Google Safe Browsing API Working: {gsb_ok}")

if __name__ == "__main__":
    asyncio.run(main())
