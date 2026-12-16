import asyncio
import sys
from backend.app.modules.url_extractor import extract_url_features
from backend.app.modules.visual_hashing import match_brand_visual
from backend.app.modules.phishing_classifier import phishing_classifier
from backend.app.modules.threat_intel import check_virustotal_url, check_google_safe_browsing
from backend.app.modules.llm_explainability import generate_threat_explanation

sys.stdout.reconfigure(encoding='utf-8')

async def test_live_url_analysis(url: str, text: str, phash: str = None):
    print(f"\n================ LIVE ANALYSIS: {url} ================")
    # 1. Extractor
    url_feats = extract_url_features(url)
    print(f"1. Lexical Features: IP={url_feats['uses_ip']}, Entropy={url_feats['entropy']}, Shortened={url_feats['is_shortened']}")

    # 2. Visual Match
    vis_res = match_brand_visual(phash)
    print(f"2. Visual Match: Impersonation={vis_res['is_impersonation_detected']}, Spoofed={vis_res['matched_brand']}")

    # 3. ML Ensemble
    ml_res = phishing_classifier.predict(url_feats, vis_res, text)
    print(f"3. ML Ensemble Verdict: {ml_res['verdict']} ({ml_res['phishing_probability']*100:.1f}%)")

    # 4. VirusTotal
    vt_res = await check_virustotal_url(url)
    print(f"4. VirusTotal API: {vt_res['message']} (Flagged={vt_res.get('is_flagged')})")

    # 5. Safe Browsing
    gsb_res = await check_google_safe_browsing(url)
    print(f"5. Google Safe Browsing API: Malicious={gsb_res['is_malicious']}, Threat={gsb_res.get('threat_type')}")

    # Unified Verdict & Escalation
    verdict = ml_res["verdict"]
    conf = ml_res["phishing_probability"]
    if vt_res.get("is_flagged") or gsb_res.get("is_malicious"):
        verdict = "PHISHING"
        conf = max(conf, 0.98)

    # 6. Groq LLM Explanation
    explanation = generate_threat_explanation(
        target_type="URL",
        target_value=url,
        verdict=verdict,
        confidence=conf,
        signals=ml_res["risk_factors"],
        vt_status=vt_res
    )
    print(f"6. Groq LLM Reasoning Engine: {explanation['engine']}")
    print(f"   Reasoning: {explanation['reasoning']}")
    print(f"   Action:    [{explanation['recommended_action']}]")
    print("====================================================================")

async def main():
    # Test 1: Real Legitimate Site
    await test_live_url_analysis("https://www.wikipedia.org", "Wikipedia, the free encyclopedia.")

    # Test 2: Real Google Safe Browsing Test Phishing URL
    await test_live_url_analysis("http://testsafebrowsing.appspot.com/s/phishing.html", "Urgent: Account verification required.")

    # Test 3: PayPal Visual Spoofing + IP Host
    await test_live_url_analysis("http://192.168.1.100/paypal/login.php", "Verify your account password now.", "8f0f0f0f0f0f0f0f")

if __name__ == "__main__":
    asyncio.run(main())
