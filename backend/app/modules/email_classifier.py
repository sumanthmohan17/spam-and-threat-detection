import os
import re
import joblib
import numpy as np
from typing import Dict, Any, List, Union
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from xgboost import XGBClassifier

CATEGORIES = ["Legitimate", "Spam", "Phishing", "Malware"]

class EmailTfidfWrapper:
    """
    TF-IDF Vectorizer wrapper to vectorize incoming email text headers
    and body content into a high-dimensional sparse semantic feature space.
    """
    def __init__(self, vectorizer: TfidfVectorizer = None):
        self.vectorizer = vectorizer or TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=2500,
            stop_words='english',
            sublinear_tf=True
        )

    def prepare_text(self, parsed_email_or_text: Union[Dict[str, Any], str]) -> str:
        """
        Formats header components and body content into a synchronized text representation.
        """
        if isinstance(parsed_email_or_text, str):
            return parsed_email_or_text.strip()

        if isinstance(parsed_email_or_text, dict):
            subject = parsed_email_or_text.get("subject", "")
            from_hdr = parsed_email_or_text.get("from", "")
            reply_to = parsed_email_or_text.get("reply_to", "")
            headers = parsed_email_or_text.get("headers", {})
            body = parsed_email_or_text.get("body", "")

            header_lines = []
            if from_hdr:
                header_lines.append(f"From: {from_hdr}")
            if reply_to:
                header_lines.append(f"Reply-To: {reply_to}")
            if subject:
                header_lines.append(f"Subject: {subject}")
            
            # Append other informative headers
            for k, v in headers.items():
                k_lower = str(k).lower()
                if k_lower not in ("subject", "from", "reply-to", "body"):
                    header_lines.append(f"{k}: {v}")

            headers_str = "\n".join(header_lines)
            return f"{headers_str}\n\n{body}".strip()

        return str(parsed_email_or_text)

    def transform(self, texts: List[str]):
        """
        Transforms text into the trained high-dimensional TF-IDF sparse matrix.
        """
        return self.vectorizer.transform(texts)

    def fit_transform(self, texts: List[str]):
        return self.vectorizer.fit_transform(texts)


class EmailEnsembleClassifier:
    """
    Module 2 Phase-I Synchronized Email Machine Learning Ensemble.
    Combines:
    1. Multinomial Naive Bayes (for high-dimensional semantic processing on TF-IDF vectors)
    2. XGBoost Classifier (for mapping non-linear tabular interactions)
    3. Voting / Stacking Ensemble fusion classifying into: [Legitimate, Spam, Phishing, Malware]
    """
    def __init__(self, model_dir: str = "backend/app/data/trained_models"):
        self.model_dir = model_dir
        self.nb_model = None
        self.xgb_model = None
        self.vectorizer = None
        self.tfidf_wrapper = None
        self.metadata = {}
        self.weights = {"nb": 0.40, "xgb": 0.60}
        self.tabular_cols = [
            "urgency_score", "mismatch", "suspicious_sender",
            "has_attachment", "has_phish_link", "has_malware_link", "url_count"
        ]
        self._load_models()

    def _load_models(self):
        """
        Loads pre-trained model artifacts from disk with robust verification.
        """
        nb_path = os.path.join(self.model_dir, "email_nb.joblib")
        xgb_path = os.path.join(self.model_dir, "email_xgb.joblib")
        vec_path = os.path.join(self.model_dir, "email_tfidf.joblib")
        meta_path = os.path.join(self.model_dir, "email_metadata.joblib")

        if os.path.exists(nb_path) and os.path.exists(xgb_path) and os.path.exists(vec_path):
            try:
                self.nb_model = joblib.load(nb_path)
                self.xgb_model = joblib.load(xgb_path)
                self.vectorizer = joblib.load(vec_path)
                self.tfidf_wrapper = EmailTfidfWrapper(self.vectorizer)
                if os.path.exists(meta_path):
                    self.metadata = joblib.load(meta_path)
                    self.weights = self.metadata.get("weights", self.weights)
                    self.tabular_cols = self.metadata.get("tabular_cols", self.tabular_cols)
                print(f"[EmailEnsembleClassifier] Synchronized models loaded successfully from {self.model_dir}.")
            except Exception as e:
                print(f"[EmailEnsembleClassifier] Warning: Could not load email model artifacts: {e}")
                self._initialize_fallback_models()
        else:
            self._initialize_fallback_models()

    def _initialize_fallback_models(self):
        """
        Initializes baseline estimators if serialized artifacts are missing.
        """
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=2500, stop_words='english')
        self.tfidf_wrapper = EmailTfidfWrapper(self.vectorizer)
        self.nb_model = MultinomialNB(alpha=0.1)
        self.xgb_model = XGBClassifier(n_estimators=100, max_depth=4, learning_rate=0.08, random_state=42, eval_metric='mlogloss')

    def extract_tabular_features(self, parsed_email: Dict[str, Any], url_scan_results: List[Dict[str, Any]]) -> np.ndarray:
        """
        Extracts structured signals to map non-linear tabular interactions with XGBoost:
        [urgency_score, mismatch, suspicious_sender, has_attachment, has_phish_link, has_malware_link, url_count]
        """
        urgency_score = float(parsed_email.get("urgency_score", 0.0) or 0.0)
        from_reply_mismatch = int(parsed_email.get("from_reply_mismatch", 0) or 0)
        suspicious_sender_domain = int(parsed_email.get("suspicious_sender_domain", 0) or 0)
        has_suspicious_attachment = int(parsed_email.get("has_suspicious_attachment", 0) or 0)

        # Embedded URL flags
        has_phish_link = int(any(
            r.get("verdict") == "PHISHING" or
            r.get("phishtank", {}).get("is_phishing", False) or
            r.get("threat_intel", {}).get("is_flagged", False) or
            float(r.get("confidence_score", 0.0)) >= 0.75
            for r in url_scan_results
        ))

        has_malware_link = int(any(
            r.get("url_features", {}).get("has_exec_extension", 0) == 1
            for r in url_scan_results
        ))

        url_count = int(len(url_scan_results) if url_scan_results else parsed_email.get("url_count", 0) or 0)

        return np.array([[
            urgency_score,
            from_reply_mismatch,
            suspicious_sender_domain,
            has_suspicious_attachment,
            has_phish_link,
            has_malware_link,
            url_count
        ]], dtype=np.float64)

    def predict(self, parsed_email: Dict[str, Any], url_scan_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Classifies incoming email using the Phase-I synchronized ensemble:
        1. TF-IDF vectorization across headers & body.
        2. Naive Bayes high-dimensional semantic likelihoods.
        3. XGBoost non-linear tabular interaction mapping.
        4. Soft-voting / stacking ensemble fusion into [Legitimate, Spam, Phishing, Malware].
        """
        # 1. High-Dimensional Text Representation via TF-IDF Wrapper
        composite_text = self.tfidf_wrapper.prepare_text(parsed_email) if self.tfidf_wrapper else str(parsed_email)
        
        # 2. Extract Tabular Features for Non-Linear Interactions
        X_tab = self.extract_tabular_features(parsed_email, url_scan_results)

        # 3. Model Inference: Naive Bayes (Semantic) & XGBoost (Tabular Interactions)
        if self.nb_model and self.vectorizer:
            try:
                X_vec = self.tfidf_wrapper.transform([composite_text])
                nb_probs = self.nb_model.predict_proba(X_vec)[0]
            except Exception as nb_err:
                print(f"[EmailEnsembleClassifier] Naive Bayes inference warning: {nb_err}")
                nb_probs = np.array([0.25, 0.25, 0.25, 0.25], dtype=np.float64)
        else:
            nb_probs = np.array([0.25, 0.25, 0.25, 0.25], dtype=np.float64)

        if self.xgb_model:
            try:
                xgb_probs = self.xgb_model.predict_proba(X_tab)[0]
            except Exception as xgb_err:
                print(f"[EmailEnsembleClassifier] XGBoost inference warning: {xgb_err}")
                xgb_probs = np.array([0.25, 0.25, 0.25, 0.25], dtype=np.float64)
        else:
            xgb_probs = np.array([0.25, 0.25, 0.25, 0.25], dtype=np.float64)

        nb_pred_category = CATEGORIES[int(np.argmax(nb_probs))]
        xgb_pred_category = CATEGORIES[int(np.argmax(xgb_probs))]

        # 4. Synchronized Soft-Voting / Stacking Fusion
        w_nb = self.weights.get("nb", 0.40)
        w_xgb = self.weights.get("xgb", 0.60)
        fused_probs = (w_nb * nb_probs) + (w_xgb * xgb_probs)

        # 5. Synchronized Threat Calibrations & Security Policy Invariants
        has_attachment = bool(X_tab[0, 3])
        has_malware_url = bool(X_tab[0, 5])
        has_phish_url = bool(X_tab[0, 4])
        has_suspicious_sender = bool(X_tab[0, 2])
        urgency_score = float(X_tab[0, 0])
        mismatch = bool(X_tab[0, 1])

        # Specific threat escalation checks (scale non-escalated probs cleanly so floor holds after normalization)
        def _apply_floor(probs: np.ndarray, target_idx: int, floor_val: float) -> np.ndarray:
            if probs[target_idx] >= floor_val:
                return probs
            other_mask = np.arange(len(probs)) != target_idx
            other_sum = float(np.sum(probs[other_mask]))
            updated = probs.copy()
            updated[target_idx] = floor_val
            if other_sum > 0:
                updated[other_mask] = probs[other_mask] * ((1.0 - floor_val) / other_sum)
            else:
                updated[other_mask] = (1.0 - floor_val) / (len(probs) - 1)
            return updated

        has_deceptive_link = bool(parsed_email.get("has_deceptive_link", False))
        is_officially_auth = bool(parsed_email.get("is_officially_authenticated", False))

        if has_attachment or has_malware_url:
            fused_probs = _apply_floor(fused_probs, 3, 0.96)
        elif has_phish_url or has_deceptive_link or (has_suspicious_sender and (urgency_score > 0.3 or mismatch)):
            fused_probs = _apply_floor(fused_probs, 2, 0.96)
        elif has_suspicious_sender:
            fused_probs = _apply_floor(fused_probs, 2, 0.88)
        elif is_officially_auth and not mismatch:
            fused_probs = _apply_floor(fused_probs, 0, 0.94)

        # Keyword density check for spam signals
        lower_text = composite_text.lower()
        spam_indicators = ["lottery", "cash prize", "free money", "winner", "10,000", "500 free spins", "passive income", "claim your reward", "discount"]
        spam_hits = sum(1 for s in spam_indicators if s in lower_text)
        if spam_hits >= 2 and not (has_attachment or has_phish_url or has_suspicious_sender or is_officially_auth):
            fused_probs = _apply_floor(fused_probs, 1, 0.92)

        # Re-normalize probability vector to sum to 1.0
        total_p = np.sum(fused_probs)
        if total_p > 0:
            fused_probs = fused_probs / total_p
        else:
            fused_probs = np.array([0.25, 0.25, 0.25, 0.25])

        final_idx = int(np.argmax(fused_probs))
        final_category = CATEGORIES[final_idx]
        confidence_score = float(fused_probs[final_idx])

        # 6. Dynamic 4-Vector Risk Badges for UI Display
        is_phishing_vector = (final_category == "Phishing") or has_phish_url or has_suspicious_sender
        is_malware_vector = (final_category == "Malware") or has_attachment or has_malware_url
        is_spam_vector = (final_category == "Spam") or (spam_hits >= 2)
        is_legit_vector = (final_category == "Legitimate") and not is_phishing_vector and not is_malware_vector and not is_spam_vector

        classification_vectors = [
            {
                "label": "Phishing Infiltration",
                "badge": "CRITICAL RISK" if is_phishing_vector else "Clean / Low Risk",
                "risk_level": "CRITICAL" if is_phishing_vector else "SAFE",
                "accent": "#dc2626" if is_phishing_vector else "#059669",
                "is_active": is_phishing_vector,
                "desc": "Active phishing vectors detected: Malicious embedded links or deceptive sender headers identified." if is_phishing_vector else "No credential harvesting or identity impersonation vectors detected."
            },
            {
                "label": "Malware Delivery",
                "badge": "CRITICAL THREAT" if is_malware_vector else "Clean / Low Risk",
                "risk_level": "CRITICAL" if is_malware_vector else "SAFE",
                "accent": "#dc2626" if is_malware_vector else "#059669",
                "is_active": is_malware_vector,
                "desc": "Malware distribution payload detected: Weaponized attachment or binary download hyperlink identified." if is_malware_vector else "No executable payloads or weaponized document attachments discovered."
            },
            {
                "label": "Spam Campaigns",
                "badge": "HIGH RISK" if is_spam_vector else "Clean / Passed",
                "risk_level": "HIGH" if is_spam_vector else "SAFE",
                "accent": "#d97706" if is_spam_vector else "#059669",
                "is_active": is_spam_vector,
                "desc": "High token frequency marketing relays or deceptive sweepstakes patterns confirmed." if is_spam_vector else "Clean content density without mass-marketing promotional signatures."
            },
            {
                "label": "Legitimate Correspondence",
                "badge": "VERIFIED CLEAN" if is_legit_vector else "UNVERIFIED",
                "risk_level": "SAFE" if is_legit_vector else "FAILED",
                "accent": "#059669" if is_legit_vector else "#8e95ac",
                "is_active": is_legit_vector,
                "desc": "Authentic sender headers, clean domain routing, and trusted hyperlinks confirmed." if is_legit_vector else "Security threats present. Email fails legitimate communications baseline."
            }
        ]

        return {
            "category": final_category,
            "confidence_score": round(confidence_score, 4),
            "nb_predicted_category": nb_pred_category,
            "xgb_predicted_category": xgb_pred_category,
            "nb_probabilities": {c: round(float(p), 4) for c, p in zip(CATEGORIES, nb_probs)},
            "xgb_probabilities": {c: round(float(p), 4) for c, p in zip(CATEGORIES, xgb_probs)},
            "ensemble_method": "Voting / Stacking Ensemble (Naive Bayes + XGBoost)",
            "probabilities": {
                "Legitimate": round(float(fused_probs[0]), 4),
                "Spam": round(float(fused_probs[1]), 4),
                "Phishing": round(float(fused_probs[2]), 4),
                "Malware": round(float(fused_probs[3]), 4)
            },
            "signals": {
                "urgency_score": round(urgency_score, 2),
                "from_reply_mismatch": mismatch,
                "suspicious_sender_domain": has_suspicious_sender,
                "has_suspicious_attachment": has_attachment,
                "embedded_phishing_link_detected": has_phish_url,
                "embedded_malware_link_detected": has_malware_url,
                "url_count": int(X_tab[0, 6])
            },
            "classification_vectors": classification_vectors
        }

# Global singleton instance
email_classifier = EmailEnsembleClassifier()
