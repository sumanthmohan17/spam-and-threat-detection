from typing import Dict, Any
import json
from groq import Groq
from backend.app.config import settings

def generate_threat_explanation(
    target_type: str,
    target_value: str,
    verdict: str,
    confidence: float,
    signals: Dict[str, Any],
    vt_status: Dict[str, Any],
    domain_age: Dict[str, Any] = None,
    ssl_cert: Dict[str, Any] = None,
    page_text_signals: Dict[str, Any] = None,
    phishtank: Dict[str, Any] = None,
    email_telemetry: Dict[str, Any] = None,
    email_ensemble_metrics: Dict[str, Any] = None,
    url_ensemble_results: list = None
) -> Dict[str, Any]:
    """
    Generate an elaborate plain-English threat intelligence report including:
    - Executive Summary
    - Detailed Technical Risk Analysis
    - Actionable Countermeasures & Remediation Blueprint
    - Recommended Action & Threat Severity Level
    Uses Groq LLM API if available, else deterministic rule synthesizer fallback.
    """
    domain_age = domain_age or {}
    ssl_cert = ssl_cert or {}
    page_text_signals = page_text_signals or {}
    phishtank = phishtank or {}
    email_telemetry = email_telemetry or {}

    phishtank_is_flagged = bool(phishtank.get("is_phishing"))
    phishtank_str = (
        f"CONFIRMED PHISHING (Phish ID: #{phishtank.get('phish_id', 'Active')}, Verified: {phishtank.get('verified_at', 'Confirmed')}, Source: {phishtank.get('source', 'PhishTank Database')})"
        if phishtank_is_flagged
        else f"Clean / Not Listed ({phishtank.get('source', 'PhishTank Database')})"
    )

    age_str = (
        f"{domain_age.get('age_in_days')} days old (Created: {domain_age.get('creation_date')}, Risk: {domain_age.get('risk_level')})"
        if domain_age.get('age_in_days') is not None
        else (domain_age.get('age_formatted') or "Unknown / Privacy-Shielded")
    )

    ssl_str = (
        f"{ssl_cert.get('cert_age_in_days')} days old (Issuer: {ssl_cert.get('issuer_organization', 'Unknown')}, Issued: {ssl_cert.get('not_before')}, Expires: {ssl_cert.get('not_after')}, Risk: {ssl_cert.get('risk_level')})"
        if ssl_cert.get('cert_age_in_days') is not None
        else (ssl_cert.get('summary') or "No valid SSL/TLS certificate detected")
    )

    text_score = page_text_signals.get("risk_score", 0)
    matched_kws = page_text_signals.get("matched_keywords", [])
    text_status = page_text_signals.get("status", "No text provided")
    text_signals_str = (
        f"Social Engineering Urgency Score: {text_score}% ({text_status}). Matched High-Urgency Trigger Words: {', '.join(matched_kws) if matched_kws else 'None'}"
        if text_score > 0 or matched_kws
        else "No high-urgency social engineering keywords detected."
    )

    eval_confidence = (1.0 - confidence) * 100 if verdict == "SAFE" else confidence * 100

    # Build 3-Pronged Email Telemetry Block if analyzing an email
    email_telemetry_prompt_block = ""
    if email_telemetry:
        t_analysis = email_telemetry.get("text_analysis", {})
        s_verify = email_telemetry.get("sender_verification", {})
        links_scanned = email_telemetry.get("embedded_links_scanned", [])

        link_logs = []
        for idx, l in enumerate(links_scanned, 1):
            l_url = l.get("url", "")
            l_verd = l.get("verdict", "UNKNOWN")
            l_conf = l.get("confidence_score", 0.0)
            l_pt = "CONFIRMED PHISHING" if l.get("phishtank", {}).get("is_phishing") else "Clean/Unlisted"
            l_vt = l.get("threat_intel", {}).get("message", "Clean VT")
            l_age = l.get("domain_age", {}).get("age_formatted", "Unknown Age")
            link_logs.append(f"  * Link #{idx}: {l_url} | Verdict: {l_verd} ({l_conf*100:.1f}%) | PhishTank: {l_pt} | VirusTotal: {l_vt} | Domain Age: {l_age}")
        links_formatted = "\n".join(link_logs) if link_logs else "  * No embedded hyperlinks discovered."

        mismatch_data = email_telemetry.get("link_mismatch_matrix", {})
        mismatch_has = mismatch_data.get("has_mismatch", False)
        deceptive_items = mismatch_data.get("deceptive_links", [])
        mismatch_lines = []
        if mismatch_has and deceptive_items:
            mismatch_lines.append(f"- CRITICAL DECEPTIVE ANCHORS DETECTED: {len(deceptive_items)}")
            for d in deceptive_items:
                mismatch_lines.append(f"  * Visible Text: '{d.get('visible_text')}' (Displays: {d.get('displayed_domain')}) --> Hidden Target: {d.get('href')} (Target Domain: {d.get('target_domain')}) | Anomaly: {d.get('reason')}")
        else:
            mismatch_lines.append(f"- Anchor Text Identity Consistency: Consistent / No Identity Mismatch ({mismatch_data.get('total_anchors_evaluated', 0)} links evaluated).")
        mismatch_formatted = "\n".join(mismatch_lines)

        email_telemetry_prompt_block = f"""
================================================================================
FOUR-PRONGED EMAIL SPAM & THREAT DETECTION TELEMETRY AUDIT:
================================================================================
[PRONG 1: TEXT HEURISTICS & CREDENTIAL HARVESTING SIGNALS]
- High-Urgency Social Engineering: {t_analysis.get('has_urgency_phrases', False)}
  * Matched Urgency Keywords: {t_analysis.get('matched_urgency_words', [])}
- Solicits Sensitive Identity / Password / Credentials: {t_analysis.get('solicits_credentials', False)}
  * Matched Credential Keywords: {t_analysis.get('matched_credential_words', [])}

[PRONG 2: SENDER IDENTITY & CSV ALLOWLIST VERIFICATION]
- Sender Email Address: {s_verify.get('sender_address', 'Unknown')}
- Sender Domain: {s_verify.get('domain', 'Unknown')}
- Officially Validated on Legitimate Domains CSV Allowlist: {s_verify.get('is_whitelisted', False)}
- HIGH-RISK BRAND SPOOFING ANOMALY: {s_verify.get('brand_spoofing_anomaly', False)}
  (Triggered when sender uses a domain containing a major corporate brand keyword like Microsoft/PayPal/Chase/Apple/Amazon/Google but is missing from legitimate_domains.csv)

[PRONG 3: EMBEDDED HYPERLINK VERIFICATION STATUS LOGS (VirusTotal, Domain Age, PhishTank)]
{links_formatted}

[PRONG 4: LINK-TO-TEXT MISMATCH MATRIX & DECEPTIVE ANCHOR AUDIT]
{mismatch_formatted}
================================================================================
"""

    # Build Synchronized ML Ensemble Metrics Block
    ensemble_matrix_block = ""
    if email_ensemble_metrics or url_ensemble_results:
        ens_lines = [
            "================================================================================",
            "SYNCHRONIZED MULTI-SIGNAL MACHINE LEARNING ENSEMBLE TELEMETRY MATRIX:",
            "================================================================================"
        ]
        if email_ensemble_metrics:
            nb_pred = email_ensemble_metrics.get("nb_predicted_category", "N/A")
            xgb_pred = email_ensemble_metrics.get("xgb_predicted_category", "N/A")
            ens_method = email_ensemble_metrics.get("ensemble_method", "Voting / Stacking Ensemble (Naive Bayes + XGBoost)")
            probs = email_ensemble_metrics.get("probabilities", {})
            nb_probs = email_ensemble_metrics.get("nb_probabilities", {})
            xgb_probs = email_ensemble_metrics.get("xgb_probabilities", {})

            ens_lines.append(f"1. EMAIL CLASSIFICATION ENSEMBLE:")
            ens_lines.append(f"   - Decision Fusion Engine: {ens_method}")
            ens_lines.append(f"   - Multinomial Naive Bayes (Semantic Processing on TF-IDF Vectors): Predicted [{nb_pred}] (Likelihoods: {nb_probs})")
            ens_lines.append(f"   - XGBoost Classifier (Non-Linear Tabular Interactions): Predicted [{xgb_pred}] (Likelihoods: {xgb_probs})")
            ens_lines.append(f"   - Fused Class Probability Distribution:")
            ens_lines.append(f"     * Legitimate: {probs.get('Legitimate', 0.0)*100:.2f}%")
            ens_lines.append(f"     * Spam:       {probs.get('Spam', 0.0)*100:.2f}%")
            ens_lines.append(f"     * Phishing:   {probs.get('Phishing', 0.0)*100:.2f}%")
            ens_lines.append(f"     * Malware:    {probs.get('Malware', 0.0)*100:.2f}%")

        if url_ensemble_results:
            ens_lines.append(f"\n2. MODULE 1 PHISHING ENSEMBLE URL ROUTING RESULTS ({len(url_ensemble_results)} links scanned):")
            for idx, u_res in enumerate(url_ensemble_results, 1):
                u_url = u_res.get("url", "")
                u_verd = u_res.get("verdict", "UNKNOWN")
                u_conf = u_res.get("confidence_score", 0.0)
                u_rf = u_res.get("rf_probability") or u_res.get("url_features", {}).get("rf_probability", "N/A")
                u_xgb = u_res.get("xgb_probability") or u_res.get("url_features", {}).get("xgb_probability", "N/A")
                pt_flag = "CONFIRMED PHISHING" if u_res.get("phishtank", {}).get("is_phishing") else "Clean/Unlisted"
                vt_msg = u_res.get("threat_intel", {}).get("message", "N/A")
                ens_lines.append(
                    f"   * Hyperlink #{idx}: {u_url}\n"
                    f"     - Verdict: {u_verd} (Confidence: {u_conf*100:.1f}%)\n"
                    f"     - Ensemble Models: Random Forest={u_rf} | XGBoost={u_xgb}\n"
                    f"     - Threat Intel: PhishTank={pt_flag} | VirusTotal={vt_msg}"
                )
        ens_lines.append("================================================================================")
        ensemble_matrix_block = "\n".join(ens_lines)

    groq_key = settings.GROQ_API_KEY
    if groq_key:
        try:
            client = Groq(api_key=groq_key, timeout=10.0)
            prompt = f"""You are a senior Chief Information Security Officer (CISO) and Explainable AI Threat Intelligence Analyst.
Conduct an in-depth security evaluation of the given target and output an impressive, comprehensive explainable threat report.

Target ({target_type}): {target_value}
Stacking Ensemble Verdict: {verdict}
Confidence Level: {eval_confidence:.1f}%
Detected Threat Signals: {signals}
Visible Page Text / Form Signals: {text_signals_str}
Domain Age & WHOIS Telemetry: {age_str} - {domain_age.get('summary', '')}
SSL/TLS Certificate Telemetry: {ssl_str} - {ssl_cert.get('summary', '')}
PhishTank Community Blocklist: {phishtank_str}
VirusTotal Intel Scan: {vt_status.get('message', 'N/A')}
{email_telemetry_prompt_block}
{ensemble_matrix_block}
CRITICAL EVALUATION & EXPLAINABLE AI TRANSLATION DIRECTIVES:
1. Explainable AI Translation Role: You MUST parse the mathematical ensemble metrics above (Naive Bayes semantic probabilities, XGBoost tabular interactions, URL phishing probability scores, PhishTank blocklist confirmation, and VirusTotal detections). Translate these mathematical and statistical values into a clear, plain-English, human-comprehensible output report explaining exactly which text indicators, sender anomalies, or link threats triggered the verdict.
2. TEXT-FIRST EXECUTION FOR EMAIL TARGETS:
   When evaluating an Email target, the primary gatekeeper is the message-body validation rather than infrastructure phishing checks. You MUST write the 'executive_summary' in this exact two-stage sequence:
   - STAGE 1 (Message Body Assessment): First tell the user whether the communication pattern itself is classified as [SPAM, PROMOTIONAL, or LEGITIMATE SAFE] based on its vocabulary, repetition density, and Text Urgency & Panic Metric.
   - STAGE 2 (Downstream Link Assessment): Second, provide a breakdown of whether any embedded hyperlinks contained within the email pose a hidden phishing infrastructure or credential harvesting risk (checking VirusTotal, PhishTank, and Domain Age). If malicious, append a clear warning that the email 'Contains Phishing Infrastructure' without overriding the primary classification of the email context itself.
3. Cross-reference the domain age against any impersonated brand identity: if the target attempts to represent an established brand from a Newly Registered Domain created only days or weeks ago, explicitly flag this severe brand-age mismatch as conclusive evidence of phishing.
4. Cross-reference the SSL/TLS certificate age against the target identity: flag domains with newly minted certificates (issued less than 14-30 days ago on unverified domains) as a strong indicator of ephemeral phishing infrastructure.
5. Weigh Social Engineering & Form Text Signals: if the text contains high-urgency triggers (such as 'suspended', 'verify identity', 'unauthorized access', 'action required', 'security alert', 'login within', 'prevent closure', 'update password'), explicitly factor these psychological coercion tactics into your risk analysis.
6. Community Blocklist Flag (PhishTank): If PhishTank reports confirmed phishing (is_phishing: True), explicitly identify the target as an active, globally confirmed threat actor listing verified by security researchers, escalate to CRITICAL THREAT, and issue an immediate BLOCK directive.
7. Official Domain & Legitimate Brand Protection: If the target domain is an official property of a recognized brand with long domain age and zero threat flags, confirm it as authentic and refute any false positive brand spoofing suspicion.
8. Email Synthesis: If analyzing an email, explicitly detail the text urgency/credential solicitation keywords, sender domain allowlist verification status, and embedded link inspection logs.
9. Link-to-Text Mismatch / Critical Deceptive Link Directive: If an anchor text mismatch is reported in Prong 4 (e.g. visible text displays 'paypal.com' or 'microsoft.com' but hidden href points to a different target domain), explicitly highlight this identity spoofing deception in the breakdown as conclusive evidence of a deceptive credential harvesting trap.
10. STRICT VERDICT CONSISTENCY: Your "threat_level", "recommended_action", and "executive_summary" MUST strictly agree with the final Stacking Ensemble Verdict ({verdict}). Never output "CLEAN / LEGITIMATE" or "SAFE TO PROCEED" when Verdict is PHISHING/MALWARE, and never output "BLOCK" or "CRITICAL THREAT" when Verdict is SAFE/Legitimate.

Respond ONLY in valid, parseable JSON format with this exact key structure:
{{
  "executive_summary": "1-2 sentences summarizing overall risk assessment, brand impersonation, domain age status, and threat decision.",
  "detailed_risk_analysis": "3-4 detailed sentences explaining technical risk mechanisms (domain age/NRD flags, brand spoofing, typosquatting, entropy, raw IP host, protocol security, text urgency, sender allowlist).",
  "countermeasures": [
    "Actionable step 1 to mitigate or isolate threat",
    "Actionable step 2 for firewall/DNS blocking or user credentials protection",
    "Actionable step 3 for security incident response and reporting"
  ],
  "threat_level": "CRITICAL THREAT | HIGH RISK | MODERATE DECEPTION | LOW RISK | CLEAN / LEGITIMATE",
  "recommended_action": "BLOCK | REVIEW | SAFE TO PROCEED"
}}
"""
            models_to_try = [settings.GROQ_MODEL, "openai/gpt-oss-120b", "openai/gpt-oss-20b"]
            unique_models = []
            for m in models_to_try:
                if m and m not in unique_models:
                    unique_models.append(m)

            completion = None
            used_model = settings.GROQ_MODEL
            last_err = None

            for m_name in unique_models:
                try:
                    completion = client.chat.completions.create(
                        model=m_name,
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.2,
                        max_tokens=600,
                        response_format={"type": "json_object"},
                        timeout=5.0
                    )
                    used_model = m_name
                    break
                except Exception as ex:
                    last_err = ex
                    continue

            if not completion and last_err:
                raise last_err

            res = json.loads(completion.choices[0].message.content)
            exec_summary = res.get("executive_summary", "")
            detailed_analysis = res.get("detailed_risk_analysis", "")
            countermeasures = res.get("countermeasures", [])
            recommended_act = res.get("recommended_action", "REVIEW")
            threat_lvl = res.get("threat_level", "HIGH RISK")

            # Enforce strict UI consistency between backend verdict and LLM action/threat badges
            verdict_upper = str(verdict or "").upper()
            if verdict_upper in ("PHISHING", "MALWARE"):
                if threat_lvl in ("CLEAN / LEGITIMATE", "LOW RISK"):
                    threat_lvl = "CRITICAL THREAT" if confidence >= 0.85 else "HIGH RISK"
                if recommended_act == "SAFE TO PROCEED":
                    recommended_act = "BLOCK" if confidence >= 0.70 else "REVIEW"
            elif verdict_upper in ("SAFE", "LEGITIMATE", "LEGITIMATE SAFE"):
                if threat_lvl in ("CRITICAL THREAT", "HIGH RISK", "MODERATE DECEPTION"):
                    threat_lvl = "CLEAN / LEGITIMATE"
                if recommended_act == "BLOCK":
                    recommended_act = "SAFE TO PROCEED"

            return {
                "engine": f"Groq LLM ({used_model})",
                "executive_summary": exec_summary,
                "detailed_risk_analysis": detailed_analysis,
                "countermeasures": countermeasures,
                "threat_level": threat_lvl,
                "recommended_action": recommended_act,
                "reasoning": f"{exec_summary} {detailed_analysis}"
            }
        except Exception as e:
            print(f"Groq API call error: {e}")

    # Deterministic Rule-Based Fallback Synthesizer
    verdict_upper = (verdict or "").upper()
    is_safe_verdict = (
        verdict_upper in ("SAFE", "LEGITIMATE", "LEGITIMATE SAFE")
        and not vt_status.get("is_flagged")
        and not phishtank_is_flagged
    )
    if is_safe_verdict:
        is_malicious = False
        action = "SAFE TO PROCEED"
        threat_level = "CLEAN / LEGITIMATE"
    else:
        is_malicious = verdict_upper in ["PHISHING", "MALWARE"] or confidence >= 0.80 or vt_status.get("is_flagged") or phishtank_is_flagged
        action = "BLOCK" if is_malicious else ("REVIEW" if (verdict_upper == "SPAM" or confidence >= 0.50) else "SAFE TO PROCEED")

        if (confidence >= 0.90 and is_malicious) or phishtank_is_flagged:
            threat_level = "CRITICAL THREAT"
        elif is_malicious:
            threat_level = "HIGH RISK"
        elif verdict_upper == "SPAM":
            threat_level = "MODERATE DECEPTION"
        else:
            threat_level = "CLEAN / LEGITIMATE"

    # Executive Summary Synthesis
    if target_type in ["Email", "Email Message"] or email_telemetry:
        # Strict Text-First Execution Hierarchy
        urgency_m = email_telemetry.get("urgency_and_panic_metric", {}) or {}
        p_verdict = urgency_m.get("primary_verdict") or verdict or "LEGITIMATE SAFE"
        panic_val = urgency_m.get("panic_score", 0)
        urgency_lbl = urgency_m.get("urgency_level", "NORMAL")
        flagged_links = [l for l in email_telemetry.get("embedded_links_scanned", []) if l.get("verdict") == "PHISHING" or l.get("phishtank", {}).get("is_phishing")]

        text_part = f"Primary Message Body Assessment: The email communication pattern is classified as [{p_verdict}] (Text Urgency & Panic Metric: {panic_val}%, {urgency_lbl})."
        if flagged_links:
            link_part = f" Downstream Link Layer: The message embeds {len(flagged_links)} malicious hyperlink(s) flagged as phishing infrastructure. Warning badge: 'Contains Phishing Infrastructure'."
        elif email_telemetry.get("embedded_links_scanned"):
            link_part = f" Downstream Link Layer: {len(email_telemetry.get('embedded_links_scanned'))} embedded hyperlink(s) were scanned and verified safe."
        else:
            link_part = " Downstream Link Layer: No embedded hyperlinks were discovered in the message body."

        exec_summary = f"{text_part} {link_part}"
    elif phishtank_is_flagged:
        exec_summary = f"CRITICAL THREAT CONFIRMED: {target_value} is an active, verified phishing listing in the PhishTank community blocklist database (Phish ID #{phishtank.get('phish_id', 'Active')}). An immediate BLOCK directive is enforced."
    elif is_malicious:
        target_b = signals.get("target_brand") or signals.get("matched_brand")
        brand_str = f" impersonating {target_b.capitalize()}" if target_b else ""
        exec_summary = f"High-confidence malicious threat detected for {target_value}{brand_str}. The stacking ensemble classifier assigned a {confidence*100:.1f}% risk score, recommending an immediate {action} directive."
    else:
        exec_summary = f"The {target_type} {target_value} exhibits clean security indicators with a low overall threat probability of {confidence*100:.1f}%, indicating it is safe to interact with under standard security protocols."

    # Detailed Technical Risk Analysis Synthesis
    reasons = []
    if phishtank_is_flagged:
        reasons.append(f"is explicitly cataloged as a verified phishing threat in the PhishTank global community database (ID #{phishtank.get('phish_id')}, verified {phishtank.get('verified_at')})")
    if domain_age.get("is_nrd") or (domain_age.get("age_in_days") is not None and domain_age.get("age_in_days") < 30):
        reasons.append(f"operates on a Newly Registered Domain (only {domain_age.get('age_in_days')} days old), a critical indicator of disposable phishing infrastructure")
    elif domain_age.get("age_in_days") is not None and domain_age.get("age_in_days") < 180:
        reasons.append(f"is hosted on a young domain registered only {domain_age.get('age_in_days')} days ago, presenting elevated security risk")

    if (signals.get("is_brand_spoofed") or signals.get("visual_impersonation") or signals.get("is_typosquatted")) and domain_age.get("age_in_days") is not None and domain_age.get("age_in_days") < 180:
        brand_name = (signals.get("target_brand") or signals.get("matched_brand") or "established brand").capitalize()
        reasons.append(f"exhibits a critical brand-age mismatch, impersonating {brand_name} from an infrastructure created just {domain_age.get('age_in_days')} days ago")

    if ssl_cert.get("is_newly_minted") or (ssl_cert.get("cert_age_in_days") is not None and ssl_cert.get("cert_age_in_days") < 14):
        issuer = ssl_cert.get("issuer_organization") or "Automated CA"
        reasons.append(f"deploys a newly minted SSL/TLS certificate (issued only {ssl_cert.get('cert_age_in_days')} days ago by {issuer}), characteristic of ephemeral phishing infrastructure")
    elif ssl_cert.get("is_self_signed"):
        reasons.append("employs an untrusted self-signed SSL/TLS certificate to deceptively mimic encrypted communications")
    elif ssl_cert.get("has_ssl") is False and target_type == "URL" and not signals.get("uses_ip"):
        reasons.append("fails to provide standard HTTPS encryption, exposing user requests to interception")

    if page_text_signals.get("risk_score", 0) >= 40 or page_text_signals.get("matched_keywords"):
        kws = page_text_signals.get("matched_keywords", [])
        kw_str = f" ('{', '.join(kws)}')" if kws else ""
        reasons.append(f"contains high-urgency social engineering triggers{kw_str} designed to induce panic and force rapid credential submission (urgency risk score: {page_text_signals.get('risk_score')}%)")

    if signals.get("uses_ip"):
        reasons.append("operates directly on an unindexed raw IPv4 host address bypassing domain name registration controls")
    if signals.get("is_brand_spoofed"):
        reasons.append(f"references a protected brand identity in the domain/path while hosted on an unverified infrastructure")
    if signals.get("is_typosquatted"):
        tb = signals.get("target_brand", "protected brand").capitalize()
        reasons.append(f"employs typosquatting lookalike domain techniques to deceive users into mistaking it for official {tb}")
    if signals.get("is_subdomain_nested"):
        reasons.append("nests corporate brand names inside deeply structured subdomains on third-party root domains")
    if signals.get("is_high_risk_tld"):
        reasons.append("utilizes a high-risk disposable Top-Level Domain (TLD) frequently associated with malicious campaigns")
    if signals.get("is_shortened"):
        reasons.append("conceals its ultimate destination IP using URL shortening services")
    if signals.get("has_suspicious_keywords"):
        reasons.append("contains credential-harvesting keywords embedded within the path parameters")
    if signals.get("visual_impersonation"):
        reasons.append(f"visually replicates the login layout of {signals.get('matched_brand', 'a protected brand')} based on 64-bit perceptual hashing")
    if signals.get("urgency_score", 0) > 0.3:
        reasons.append("leverages social engineering urgency triggers designed to force rapid user action")
    if signals.get("suspicious_sender_domain"):
        reasons.append("uses a free webmail sender domain while claiming corporate brand authority")
    if signals.get("has_suspicious_attachment"):
        reasons.append("contains suspicious payload file attachment indicators (.exe, .zip, .vbs)")
    if vt_status.get("is_flagged"):
        reasons.append(f"was independently flagged by {vt_status.get('malicious_count', 1)} VirusTotal security engines")

    # Three-pronged email evaluation telemetry checks
    if email_telemetry:
        t_info = email_telemetry.get("text_analysis", {})
        s_info = email_telemetry.get("sender_verification", {})
        l_info = email_telemetry.get("embedded_links_scanned", [])

        if s_info.get("brand_spoofing_anomaly"):
            reasons.append(f"originates from unauthorized lookalike sender domain '{s_info.get('domain')}' spoofing a protected brand identity while failing legitimate_domains.csv allowlist verification")
        elif not s_info.get("is_whitelisted") and s_info.get("domain"):
            reasons.append(f"sent from unverified domain '{s_info.get('domain')}' not recognized on our legitimate domains allowlist")
        elif s_info.get("is_whitelisted"):
            reasons.append(f"sender domain '{s_info.get('domain')}' verified authentic against legitimate CSV allowlist")

        if t_info.get("has_urgency_phrases"):
            reasons.append(f"employs high-urgency panic language triggers ({', '.join(t_info.get('matched_urgency_words', []))}) designed to force rushed user compliance")
        if t_info.get("solicits_credentials"):
            reasons.append(f"actively solicits sensitive credentials/passwords ({', '.join(t_info.get('matched_credential_words', []))})")

        flagged_links = [l for l in l_info if l.get("verdict") == "PHISHING" or l.get("phishtank", {}).get("is_phishing")]
        if flagged_links:
            reasons.append(f"contains {len(flagged_links)} embedded link(s) flagged by PhishTank, VirusTotal, or young domain age checks")

    if not reasons:
        if is_malicious:
            detailed_analysis = f"The {target_type} exhibits abnormal structural features and suspicious entropy patterns resulting in a {confidence*100:.1f}% phishing risk score."
        else:
            detailed_analysis = f"Lexical and structural evaluation confirms valid protocol usage, standard entropy levels, legitimate domain registration, and zero brand spoofing indicators."
    else:
        detailed_analysis = f"Technical inspection reveals that the {target_type} " + ", and ".join(reasons) + "."

    # Countermeasures Blueprint Synthesis
    if is_malicious:
        countermeasures = [
            f"Immediately add {target_value} to perimeter firewall and DNS sinkhole blocklists to prevent user reachability.",
            "If credentials or payment details were submitted, initiate immediate password resets and revoke active OAuth/session tokens.",
            "Report the abusive domain to the hosting provider and registrar abuse desk for swift domain takedown."
        ]
    elif verdict == "SPAM":
        countermeasures = [
            "Mark sender domain in email gateway spam filters and avoid interacting with promotional links.",
            "Ensure SPF, DKIM, and DMARC verification policies are strictly enforced for incoming mail streams.",
            "Never disclose personal identity or financial details in response to unsolicited offers."
        ]
    else:
        countermeasures = [
            "Maintain standard browser SSL/TLS certificate verification when navigating to the destination.",
            "Verify URL domain accuracy in the browser address bar before entering sensitive credentials.",
            "Ensure multi-factor authentication (MFA) remains enabled across all account portals."
        ]

    return {
        "engine": "Deterministic Synthesizer (Groq Fallback)",
        "executive_summary": exec_summary,
        "detailed_risk_analysis": detailed_analysis,
        "countermeasures": countermeasures,
        "threat_level": threat_level,
        "recommended_action": action,
        "reasoning": f"{exec_summary} {detailed_analysis}"
    }


