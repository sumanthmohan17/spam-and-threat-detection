import re
import numpy as np
from typing import Dict, Any, List
from sklearn.feature_extraction.text import TfidfVectorizer

# Core domain vocabulary for urgency and phishing indicators
URGENCY_CORPUS = [
    "suspended verify identity unauthorized access action required security alert",
    "login within prevent closure update password urgent notification account locked",
    "confirm identity billing issue payment failure credentials expire immediately",
    "security notice re-authenticate wire transfer tax refund unusual activity"
]

_TFIDF_ANALYZER = TfidfVectorizer(ngram_range=(1, 2), stop_words='english')
try:
    _TFIDF_ANALYZER.fit(URGENCY_CORPUS)
except Exception:
    pass

def analyze_page_text_signals(raw_text: str) -> Dict[str, Any]:
    """
    Scan visible page text, form signals, and urgency notices for high-urgency
    social engineering keywords and compute a TF-IDF matrix & weighted threat risk score (0-100%).
    """
    if not raw_text or len(raw_text.strip()) == 0:
        return {
            "risk_score": 0,
            "matched_keywords": [],
            "tfidf_score": 0.0,
            "top_tfidf_tokens": [],
            "status": "No text provided"
        }

    # Define common high-urgency social engineering triggers and their heuristic weights
    phishing_keywords = {
        "suspended": 25,
        "verify identity": 30,
        "unauthorized access": 20,
        "action required": 15,
        "security alert": 20,
        "login within": 25,
        "prevent closure": 30,
        "update password": 15,
        "urgent notification": 20
    }

    matched_keywords: List[str] = []
    total_risk_score = 0
    text_lower = raw_text.lower()

    # Scan the text for matches
    for keyword, weight in phishing_keywords.items():
        if keyword in text_lower:
            matched_keywords.append(keyword)
            total_risk_score += weight

    # Compute NLP TF-IDF text matrix alignment
    top_tfidf_tokens: List[str] = []
    tfidf_score = 0.0
    try:
        tfidf_vec = _TFIDF_ANALYZER.transform([text_lower]).toarray()[0]
        nonzero_indices = np.argsort(tfidf_vec)[::-1]
        feature_names = _TFIDF_ANALYZER.get_feature_names_out()
        for idx in nonzero_indices:
            if tfidf_vec[idx] > 0.0:
                top_tfidf_tokens.append(feature_names[idx])
                if len(top_tfidf_tokens) >= 5:
                    break
        tfidf_score = round(float(np.sum(tfidf_vec)), 4)
    except Exception:
        pass

    # Cap the risk score at 100%
    final_score = min(total_risk_score, 100)

    return {
        "risk_score": final_score,
        "matched_keywords": matched_keywords,
        "tfidf_score": tfidf_score,
        "top_tfidf_tokens": top_tfidf_tokens,
        "status": "High Risk Triggers Found" if final_score >= 40 else ("Moderate Urgency" if final_score > 0 else "Clean Text")
    }
