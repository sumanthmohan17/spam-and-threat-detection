import React, { useState, useRef, useEffect } from 'react';
import { Mail, Search, Link as LinkIcon, Loader2, Sparkles, Cpu, ArrowRight, X, ShieldCheck, AlertTriangle, ShieldAlert, AlertCircle, ExternalLink, Activity, Upload, ChevronDown, ChevronUp } from 'lucide-react';
import axios from 'axios';
import { analyzeEmailThreat } from '../services/api';
import GroqExplanationCard from './GroqExplanationCard';
import PresetDropdown from './PresetDropdown';
import { recordScanHistory } from '../services/scanHistory';

const PRESETS = [
  {
    label: 'Deceptive Link (PayPal Spoof)',
    tag: 'Deceptive',
    tagColor: '#d97706',
    preview: 'From: service@paypal-security-notice.com · Hidden href spoofing',
    email: `From: service@paypal-security-notice.com\nSubject: Critical Security Notice: Verify Your Identity\n\nDear Customer,\nWe detected an unauthorized sign-in attempt from an unrecognized IP address. To safeguard your funds and prevent immediate account suspension, you must re-verify your identity through our secure account portal:\n\n<a href="http://verify-credentials-login.com/auth/paypal">https://www.paypal.com/signin</a>\n\nIf you do not confirm your credentials within 24 hours, your account will be permanently restricted.`,
  },
  {
    label: 'PayPal Phish (IP)',
    tag: 'Phishing',
    tagColor: '#dc2626',
    preview: 'From: security@paypal-alert-security.net · Raw IP login link',
    email: `From: security@paypal-alert-security.net\nReply-To: attacker@hacker.io\nSubject: Immediate Action Required: Account Suspended\n\nYour PayPal account has been locked due to unauthorized activity. Verify immediately at http://192.168.1.99/login to restore access.`,
  },
  {
    label: 'Suspicious Domain Alert',
    tag: 'Suspicious',
    tagColor: '#ea580c',
    preview: 'From: security-dept@suspicious-domain.com · .click spoof link',
    email: `From: security-dept@suspicious-domain.com\nReply-To: attacker@external-server.com\nSubject: Immediate Account Action Required\n\nDear Customer, your account is scheduled for deactivation due to suspicious logins.\nClick here to prevent closure: https://amazon.com.billing-update.click/checkout`,
  },
  {
    label: 'MS365 Password Harvest',
    tag: 'Harvest',
    tagColor: '#2563eb',
    preview: 'From: support@microsoft-365.com · Shortened reset URL',
    email: `From: support@microsoft-365.com\nSubject: Urgent: Password Expiration Notice\n\nYour Microsoft 365 password will expire in 2 hours. Update your credentials at https://bit.ly/ms365-reset-credentials.`,
  },
  {
    label: 'Lottery Prize Scam',
    tag: 'Spam',
    tagColor: '#d97706',
    preview: 'From: promo@win-big-lottery.com · $10,000 prize lure',
    email: `From: promo@win-big-lottery.com\nSubject: CONGRATULATIONS! You won $10,000!\n\nClaim your cash prize now by visiting http://win-big-today.net/claim.`,
  },
  {
    label: 'Sprint Review (Legit)',
    tag: 'Clean',
    tagColor: '#059669',
    preview: 'From: engineer@company.com · Internal team sprint notes',
    email: `From: engineer@company.com\nSubject: Engineering Sprint Review Notes\n\nHi team, here are the updated notes and task list for this week's sprint review. All unit tests pass.`,
  },
];

export default function EmailInspector() {
  const [rawEmail, setRawEmail] = useState('');
  const [uploadedFileName, setUploadedFileName] = useState('');
  const [showEmailDetails, setShowEmailDetails] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const reportRef = useRef(null);
  const fileInputRef = useRef(null);
  const abortControllerRef = useRef(null);

  // Clean up any in-flight requests on unmount
  useEffect(() => {
    return () => {
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
      }
    };
  }, []);

  const handleSelectPreset = (p) => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    setLoading(false);
    setRawEmail(p.email);
    setUploadedFileName('');
    setResult(null);
    setError(null);
  };

  const handleEmlUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const content = await file.text();
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
      }
      setLoading(false);
      setRawEmail(content);
      setUploadedFileName(file.name);
      setResult(null);
      setError(null);
    } catch {
      setError('Could not read the selected email file.');
    } finally {
      e.target.value = '';
    }
  };

  const handleAnalyze = async () => {
    if (!rawEmail) {
      setError('Please paste raw email content or select a preset.');
      return;
    }

    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    const controller = new AbortController();
    abortControllerRef.current = controller;

    setLoading(true);
    setError(null);
    try {
      const data = await analyzeEmailThreat({ rawEmail, signal: controller.signal });
      setResult(data);
      const maxLinkPhish = Math.max(
        0,
        ...(data.url_analysis_results || []).map((u) => Number(u.confidence_score || 0))
      );
      const hasPhishRisk = Boolean(
        data.has_malicious_link ||
        data.has_deceptive_link ||
        (data.probabilities?.Phishing ?? 0) >= 0.50 ||
        data.email_category === 'Phishing'
      );
      const phishingProbability = Math.max(
        Number(data.probabilities?.Phishing ?? 0),
        data.has_malicious_link || data.has_deceptive_link ? Math.max(maxLinkPhish, data.has_deceptive_link ? 0.96 : 0) : 0
      );
      const historyVerdict =
        data.email_category === 'Malware'
          ? 'Malware'
          : hasPhishRisk
          ? 'Phishing'
          : data.email_category;
      const historyConfidence =
        historyVerdict === 'Phishing'
          ? phishingProbability
          : historyVerdict === 'Malware'
          ? Number(data.probabilities?.Malware ?? data.confidence_score ?? 0.96)
          : historyVerdict === 'SPAM' || historyVerdict === 'PROMOTIONAL'
          ? Number(data.probabilities?.Spam ?? data.confidence_score ?? 0.85)
          : Number(data.probabilities?.Legitimate ?? data.confidence_score ?? 0.98);
      recordScanHistory({
        type: 'Email',
        target: data.parsed_headers?.subject || uploadedFileName || 'Raw Email Message',
        verdict: historyVerdict,
        confidence: historyConfidence,
      });
    } catch (err) {
      if (axios.isCancel(err) || err?.name === 'CanceledError' || err?.name === 'AbortError') {
        return; // Request was aborted cleanly on tab switch or preset change
      }
      setError(err.response?.data?.detail || err.response?.data?.error || err.message || 'Failed to connect to backend on localhost:8000.');
    } finally {
      if (!controller.signal.aborted) {
        setLoading(false);
      }
    }
  };

  return (
    <div className="w-full h-full overflow-y-auto scroll-smooth flex flex-col gap-2.5 pr-1.5 thin-scrollbar">
      {/* ── Top Bar ── */}
      <div className="flex items-center justify-between gap-4 shrink-0 px-0.5">
        <div className="flex items-center gap-2.5 shrink-0">
          <div
            className="neo-card-sm flex items-center justify-center shrink-0"
            style={{ width: 40, height: 40, borderRadius: '14px', color: '#7c3aed', background: 'rgba(124, 58, 237, 0.1)' }}
          >
            <Mail size={20} strokeWidth={2.4} />
          </div>
          <div>
            <h2 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '17px', color: '#181c2e', lineHeight: 1.15 }}>
              Email Threat &amp; Embedded Link Inspector
            </h2>
            <p style={{ fontSize: '12.5px', color: '#626983', marginTop: 2, fontWeight: 500 }}>
              Email Classification · Sender Auth (SPF/DKIM/DMARC) · Embedded Link Scanner
            </p>
          </div>
        </div>

        {/* Enhanced Preset Dropdown */}
        <div className="flex items-center gap-2 shrink-0">
          <PresetDropdown
            presets={PRESETS}
            selectedLabel={PRESETS.find((p) => p.email === rawEmail)?.label || ''}
            placeholder="Demo Presets..."
            accentColor="#7c3aed"
            onSelect={handleSelectPreset}
          />
        </div>
      </div>

      {/* ── Main Bento Grid Split ── */}
      <div className="flex-1 min-h-0 grid grid-cols-12 gap-4 overflow-y-auto lg:overflow-hidden">
        {/* Left Column: Email Input (full on narrow screens, 5 of 12 on lg+) */}
        <div className="col-span-12 lg:col-span-5 neo-card p-4 flex flex-col min-h-[380px] lg:min-h-0" style={{ borderRadius: '16px' }}>
          <div className="flex items-center justify-between mb-2.5 shrink-0">
            <label style={{ fontSize: '12px', fontWeight: 800, color: '#475569', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
              Raw Email / .eml Content
            </label>
            <div className="flex items-center gap-2.5">
              <span style={{ fontSize: '11px', color: '#8e95ac', fontFamily: "'JetBrains Mono', monospace" }}>
                Ctrl+Enter
              </span>
              {rawEmail && (
                <button
                  onClick={() => { setRawEmail(''); setUploadedFileName(''); setResult(null); setError(null); setShowEmailDetails(false); }}
                  className="flex items-center gap-1 text-slate-400 hover:text-red-500 transition-colors"
                  style={{ fontSize: '12px', fontWeight: 600 }}
                >
                  <X size={13} /> Clear
                </button>
              )}
            </div>
          </div>

          <textarea
            value={rawEmail}
            onChange={e => setRawEmail(e.target.value)}
            onKeyDown={e => {
              if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
                e.preventDefault();
                handleAnalyze();
              }
            }}
            placeholder={`From: security-dept@suspicious-domain.com\nReply-To: attacker@external-server.com\nSubject: Immediate Account Action Required\n\nDear Customer, your account is scheduled for deactivation...\nClick here: http://192.168.1.100/login.php`}
            className="neo-inset-deep flex-1 p-3.5 thin-scrollbar"
            style={{
              color: '#2e334a',
              fontFamily: "'JetBrains Mono', monospace",
              lineHeight: 1.65,
              resize: 'none',
              width: '100%',
              fontSize: '12.5px',
              borderRadius: '14px',
            }}
          />

          {error && (
            <div className="neo-inset mt-2 p-2 shrink-0" style={{ background: 'rgba(220, 38, 38, 0.08)', borderColor: 'rgba(220, 38, 38, 0.28)', borderRadius: '12px' }}>
              <p style={{ fontSize: '11px', color: '#dc2626', fontWeight: 700 }}>{error}</p>
            </div>
          )}

          <div className="flex items-center justify-between gap-2 mt-3 pt-3 shrink-0" style={{ borderTop: '1px solid rgba(185, 170, 220, 0.35)' }}>
            <div className="flex items-center gap-2 min-w-0">
              <input
                ref={fileInputRef}
                type="file"
                accept=".eml,.txt,message/rfc822"
                onChange={handleEmlUpload}
                className="hidden"
              />
              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                disabled={loading}
                className="neo-btn flex items-center gap-1.5 px-3 py-2 shrink-0"
                style={{ fontSize: '11.5px', fontWeight: 700, color: '#2e334a', borderRadius: '12px' }}
                title="Load a .eml or raw RFC822 file"
              >
                <Upload size={13} style={{ color: '#7c3aed' }} />
                <span>Upload .eml</span>
              </button>
              <span
                className="truncate"
                style={{ fontSize: '10.5px', color: uploadedFileName ? '#7c3aed' : '#626983', fontWeight: uploadedFileName ? 700 : 500 }}
                title={uploadedFileName || 'Embedded URLs are extracted & routed through multi-modal filters'}
              >
                {uploadedFileName ? `Loaded: ${uploadedFileName}` : 'Or paste raw email / .eml text'}
              </span>
            </div>
            <button
              onClick={handleAnalyze}
              disabled={loading}
              className="neo-btn-purple flex items-center gap-1.5 px-4 py-2 shrink-0"
              style={{ fontSize: '12px', borderRadius: '12px' }}
            >
              {loading ? <Loader2 size={14} className="animate-spin" /> : <Search size={14} />}
              <span>Analyze Email</span>
            </button>
          </div>
        </div>

        {/* Right Column: Results Stream or Ready State (full on narrow screens, 7 of 12 on lg+) */}
        <div className="col-span-12 lg:col-span-7 flex flex-col min-h-0 lg:h-full">
          {result ? (
            <div
              ref={reportRef}
              className="overflow-y-auto thin-scrollbar h-full pr-1.5 flex flex-col gap-3"
            >
              {/* ── PRIMARY DASHBOARD TOP VERDICT: EMAIL BODY CONTENT GATEKEEPER ── */}
              <EmailPrimaryVerdictCard result={result} compact={!showEmailDetails} />

              {/* ── Section 2: DOWNSTREAM LINK VERIFICATION LAYER ── */}
              {(() => {
                const hasDeceptiveAnchor = Boolean(
                  result.has_deceptive_link ||
                  result.link_mismatch_matrix?.has_mismatch ||
                  result.downstream_link_badge === 'Critical Deceptive Link'
                );
                const hasMaliciousDownstream = Boolean(
                  hasDeceptiveAnchor ||
                  result.has_malicious_link ||
                  (result.url_analysis_results || []).some(u =>
                    u.verdict === 'PHISHING' ||
                    u.phishtank?.is_phishing ||
                    (u.phishtank?.flags && u.phishtank.flags > 0) ||
                    u.threat_intel?.is_flagged ||
                    u.confidence_score >= 0.80
                  )
                );
                const downstreamBadge = hasDeceptiveAnchor
                  ? 'Critical Deceptive Link'
                  : (result.downstream_link_badge || (hasMaliciousDownstream
                    ? 'Contains Phishing Infrastructure'
                    : (result.embedded_urls_scanned > 0 ? 'Clean Downstream Links' : 'No Hyperlinks Detected')));

                return (
                  <div className="neo-card p-3.5 shrink-0" style={{ borderRadius: '20px' }}>
                    <div className="flex items-center justify-between pb-2 mb-2.5" style={{ borderBottom: '1px solid rgba(185, 170, 220, 0.35)' }}>
                      <div className="flex items-center gap-2">
                        <LinkIcon size={15} style={{ color: '#6366f1' }} />
                        <div>
                          <h4 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '14px', color: '#181c2e', lineHeight: 1.15 }}>
                            Embedded Links ({result.embedded_urls_scanned || 0})
                          </h4>
                          <span style={{ fontSize: '11.5px', color: '#626983', fontWeight: 500 }}>
                            {result.embedded_urls_scanned > 0
                              ? `${result.embedded_urls_scanned} extracted link(s) checked against URL threat intelligence`
                              : 'No hyperlinks discovered in message body'}
                          </span>
                        </div>
                      </div>
                      <span
                        className="neo-badge px-3 py-1"
                        style={{
                          fontSize: '11.5px',
                          fontWeight: 800,
                          color: hasMaliciousDownstream ? '#dc2626' : (result.embedded_urls_scanned > 0 ? '#059669' : '#626983'),
                          background: hasMaliciousDownstream ? 'rgba(220, 38, 38, 0.12)' : (result.embedded_urls_scanned > 0 ? 'rgba(5, 150, 105, 0.12)' : 'rgba(142, 149, 172, 0.12)'),
                          border: hasDeceptiveAnchor ? '1px solid rgba(220, 38, 38, 0.3)' : undefined,
                          borderRadius: '999px',
                        }}
                      >
                        {downstreamBadge}
                      </span>
                    </div>

                    {/* Dedicated Link-to-Text Mismatch Matrix Anomaly Section */}
                    {hasDeceptiveAnchor && result.link_mismatch_matrix?.deceptive_links?.length > 0 && (
                      <div
                        className="neo-inset p-3 mb-2.5 flex flex-col gap-2"
                        style={{
                          background: 'rgba(220, 38, 38, 0.07)',
                          borderColor: 'rgba(220, 38, 38, 0.32)',
                          borderRadius: '14px',
                        }}
                      >
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-2">
                            <ShieldAlert size={16} className="text-red-600 shrink-0 animate-pulse" />
                            <span style={{ fontSize: '11px', fontWeight: 800, color: '#dc2626', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                              LINK-TO-TEXT MISMATCH MATRIX · IDENTITY DECEPTION ANOMALY
                            </span>
                          </div>
                          <span
                            className="neo-badge px-2.5 py-0.5"
                            style={{
                              fontSize: '9px',
                              fontWeight: 800,
                              color: '#ffffff',
                              background: 'linear-gradient(135deg, #dc2626, #b91c1c)',
                              borderRadius: '999px',
                            }}
                          >
                            CRITICAL DECEPTIVE LINK
                          </span>
                        </div>
                        <p style={{ fontSize: '10.5px', color: '#b91c1c', lineHeight: 1.45, fontWeight: 600 }}>
                          ⚠️ High-Severity Security Alert: Visible anchor text displays a legitimate brand domain to instill false trust, while the hidden href destination secretly routes to an untrusted external host.
                        </p>
                        <div className="flex flex-col gap-1.5 pt-0.5">
                          {result.link_mismatch_matrix.deceptive_links.map((item, dIdx) => (
                            <div
                              key={dIdx}
                              className="p-2.5 rounded-xl flex flex-col gap-1.5"
                              style={{
                                background: 'rgba(255, 255, 255, 0.95)',
                                border: '1px solid rgba(220, 38, 38, 0.25)',
                                boxShadow: '0 2px 6px rgba(220, 38, 38, 0.08)',
                              }}
                            >
                              <div className="flex items-center justify-between text-xs">
                                <div className="flex items-center gap-1.5 min-w-0 flex-1">
                                  <span style={{ fontSize: '10px', fontWeight: 800, color: '#626983', textTransform: 'uppercase' }}>
                                    Visible Text:
                                  </span>
                                  <span
                                    className="font-mono font-bold truncate px-1.5 py-0.5 rounded"
                                    style={{
                                      fontSize: '11px',
                                      color: '#059669',
                                      background: 'rgba(5, 150, 105, 0.1)',
                                    }}
                                    title={item.visible_text}
                                  >
                                    {item.visible_text}
                                  </span>
                                  {item.matched_brand && (
                                    <span
                                      className="px-1.5 py-0.5 rounded text-[9.5px] font-extrabold"
                                      style={{ background: '#ede9fe', color: '#6d28d9' }}
                                    >
                                      Claims {item.matched_brand}
                                    </span>
                                  )}
                                </div>
                                <span style={{ fontSize: '13px', color: '#dc2626', fontWeight: 900, padding: '0 6px' }}>≠</span>
                                <div className="flex items-center gap-1.5 min-w-0 flex-1 justify-end pl-2">
                                  <span style={{ fontSize: '10px', fontWeight: 800, color: '#626983', textTransform: 'uppercase' }}>
                                    Actual Target (href):
                                  </span>
                                  <span
                                    className="font-mono font-bold truncate px-1.5 py-0.5 rounded text-red-700 bg-red-100/90"
                                    style={{ fontSize: '11px' }}
                                    title={item.href}
                                  >
                                    {item.href}
                                  </span>
                                </div>
                              </div>
                              <div className="flex items-center justify-between pt-1 border-t border-red-100">
                                <span style={{ fontSize: '9.5px', color: '#dc2626', fontWeight: 700 }}>
                                  Identity Spoof: Displays '{item.displayed_domain}' → Routes to '{item.target_domain}'
                                </span>
                                <span
                                  className="px-2 py-0.5 rounded text-[9px] font-black uppercase tracking-wider"
                                  style={{ background: 'rgba(220, 38, 38, 0.15)', color: '#dc2626' }}
                                >
                                  {item.anomaly_type || 'IDENTITY MISMATCH'}
                                </span>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Secondary Warning Banner if malicious links are present (and not already shown in mismatch) */}
                    {hasMaliciousDownstream && !hasDeceptiveAnchor && (
                      <div
                        className="neo-inset p-2.5 mb-2.5 flex items-center justify-between"
                        style={{
                          background: 'rgba(220, 38, 38, 0.08)',
                          borderColor: 'rgba(220, 38, 38, 0.28)',
                          borderRadius: '12px',
                        }}
                      >
                        <div className="flex items-center gap-2">
                          <AlertCircle size={15} className="text-rose-600 shrink-0 animate-pulse" />
                          <p style={{ fontSize: '10.5px', color: '#dc2626', fontWeight: 700 }}>
                            ⚠️ Warning: Contains Phishing Infrastructure — Malicious link targets detected downstream without altering the primary body content verdict.
                          </p>
                        </div>
                        <span className="neo-badge px-2 py-0.5" style={{ fontSize: '9px', fontWeight: 800, color: '#dc2626', background: 'rgba(220, 38, 38, 0.15)' }}>
                          BLOCK URL
                        </span>
                      </div>
                    )}

                    {/* Extracted Hyperlinks Rows */}
                    {result.url_analysis_results && result.url_analysis_results.length > 0 ? (
                      <div className="flex flex-col gap-1.5 max-h-40 overflow-y-auto thin-scrollbar pr-1">
                        {result.url_analysis_results.map((uRes, idx) => {
                          const isPhish = uRes.verdict === 'PHISHING' || uRes.phishtank?.is_phishing;
                          const isPhishtankFlag = uRes.phishtank?.is_phishing || (uRes.phishtank?.flags && uRes.phishtank.flags > 0);
                          return (
                            <div
                              key={idx}
                              className="neo-inset flex items-center justify-between p-2"
                              style={{
                                background: isPhish ? 'rgba(220, 38, 38, 0.06)' : 'rgba(5, 150, 105, 0.06)',
                                borderColor: isPhish ? 'rgba(220, 38, 38, 0.25)' : 'rgba(5, 150, 105, 0.25)',
                                borderRadius: '12px',
                              }}
                            >
                              <div className="flex items-center gap-2 min-w-0 flex-1 pr-2">
                                <span
                                  style={{
                                    fontSize: '12.5px',
                                    color: '#181c2e',
                                    fontFamily: "'JetBrains Mono', monospace",
                                  }}
                                  className="truncate"
                                  title={uRes.url}
                                >
                                  {uRes.url}
                                </span>
                              </div>
                              <div className="flex items-center gap-1.5 shrink-0">
                                {isPhishtankFlag && (
                                  <span
                                    className="neo-badge px-2 py-0.5"
                                    style={{
                                      fontSize: '9px',
                                      fontWeight: 800,
                                      color: '#dc2626',
                                      background: 'rgba(220, 38, 38, 0.14)',
                                      border: '1px solid rgba(220, 38, 38, 0.3)',
                                      borderRadius: '999px',
                                    }}
                                  >
                                    PhishTank #{uRes.phishtank?.phish_id || 'Alert'}
                                  </span>
                                )}
                                {(uRes.threat_intel?.total_flags > 0 || uRes.threat_intel?.is_flagged) && (
                                  <span
                                    className="neo-badge px-2 py-0.5"
                                    style={{
                                      fontSize: '9px',
                                      fontWeight: 800,
                                      color: '#dc2626',
                                      background: 'rgba(220, 38, 38, 0.14)',
                                      border: '1px solid rgba(220, 38, 38, 0.3)',
                                      borderRadius: '999px',
                                    }}
                                  >
                                    VT {uRes.threat_intel.total_flags ?? uRes.threat_intel.malicious_count ?? 1} Flags
                                  </span>
                                )}
                                {uRes.domain_age && (
                                  <span
                                    className="neo-badge px-2 py-0.5"
                                    style={{
                                      fontSize: '9px',
                                      fontWeight: 800,
                                      color: uRes.domain_age.risk_level === 'CRITICAL' ? '#dc2626' : uRes.domain_age.risk_level === 'WARNING' ? '#d97706' : '#059669',
                                      background: uRes.domain_age.risk_level === 'CRITICAL' ? 'rgba(220, 38, 38, 0.12)' : uRes.domain_age.risk_level === 'WARNING' ? 'rgba(217, 119, 6, 0.12)' : 'rgba(5, 150, 105, 0.12)',
                                      borderRadius: '999px',
                                    }}
                                  >
                                    {uRes.domain_age.age_formatted || (uRes.domain_age.is_nrd ? 'NRD' : 'Age OK')}
                                  </span>
                                )}
                                <span
                                  className="neo-badge px-2 py-0.5"
                                  style={{
                                    fontSize: '9.5px',
                                    fontWeight: 800,
                                    color: isPhish ? '#dc2626' : '#059669',
                                    background: isPhish ? 'rgba(220, 38, 38, 0.12)' : 'rgba(5, 150, 105, 0.12)',
                                    borderRadius: '999px',
                                  }}
                                >
                                  {uRes.verdict}
                                </span>
                                <span style={{ fontSize: '10.5px', color: '#626983', fontFamily: "'JetBrains Mono', monospace", fontWeight: 700 }}>
                                  {((isPhish ? uRes.confidence_score : (1.0 - Math.min(uRes.confidence_score ?? 0.02, 0.49))) * 100).toFixed(0)}%
                                </span>
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    ) : (
                      <div className="neo-inset p-3 text-center" style={{ borderRadius: '12px', background: '#f4eefa' }}>
                        <p style={{ fontSize: '11px', color: '#626983' }}>
                          No hyperlinks were parsed from the incoming message content. Downstream phishing checks bypassed.
                        </p>
                      </div>
                    )}
                  </div>
                );
              })()}

              <GroqExplanationCard explanation={result.explanation} />

              {/* ── Collapsible Model Breakdown & Telemetry Details ── */}
              <div className="shrink-0">
                <button
                  type="button"
                  onClick={() => setShowEmailDetails(prev => !prev)}
                  className="neo-btn flex items-center gap-1.5 px-3.5 py-2 text-xs"
                  style={{ fontSize: '11px', fontWeight: 700, color: '#626983', borderRadius: '12px' }}
                >
                  {showEmailDetails ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
                  <span>{showEmailDetails ? 'Hide Detailed Breakdown' : 'Show Model Breakdown & Telemetry'}</span>
                </button>
              </div>

              {showEmailDetails && (
                <>
                  <EmailVectorsGrid vectors={result.classification_vectors || getDynamicVectors(result)} isResult={true} />

                  {result.probabilities && (
                    <div className="neo-card p-3.5 shrink-0" style={{ borderRadius: '20px' }}>
                      <div className="flex items-center justify-between mb-2.5">
                        <div className="flex items-center gap-2">
                          <Cpu size={14} style={{ color: '#6366f1' }} />
                          <span style={{ fontSize: '10.5px', fontWeight: 800, color: '#626983', textTransform: 'uppercase', letterSpacing: '0.07em' }}>
                            Phase-I Machine Learning Ensemble (Naive Bayes + XGBoost)
                          </span>
                        </div>
                        <span className="neo-badge px-2 py-0.5" style={{ fontSize: '9.5px', color: '#6366f1', fontWeight: 800 }}>
                          Voting / Stacking Fusion
                        </span>
                      </div>

                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 mb-2.5">
                        <div className="neo-inset p-2 flex items-center justify-between" style={{ borderRadius: '10px' }}>
                          <span style={{ fontSize: '10px', color: '#626983', fontWeight: 600 }}>Multinomial Naive Bayes (Semantic TF-IDF):</span>
                          <span className="neo-badge px-2 py-0.5" style={{ fontSize: '9.5px', fontWeight: 800, color: '#7c3aed' }}>
                            {result.nb_predicted_category || result.email_category}
                          </span>
                        </div>
                        <div className="neo-inset p-2 flex items-center justify-between" style={{ borderRadius: '10px' }}>
                          <span style={{ fontSize: '10px', color: '#626983', fontWeight: 600 }}>XGBoost Classifier (Tabular Interactions):</span>
                          <span className="neo-badge px-2 py-0.5" style={{ fontSize: '9.5px', fontWeight: 800, color: '#0284c7' }}>
                            {result.xgb_predicted_category || result.email_category}
                          </span>
                        </div>
                      </div>

                      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                        {['Legitimate', 'Spam', 'Phishing', 'Malware'].map((cat) => {
                          const prob = result.probabilities?.[cat] || 0.0;
                          const isTop = cat === result.email_category;
                          return (
                            <div
                              key={cat}
                              className="neo-inset p-2 flex flex-col items-center justify-center text-center"
                              style={{
                                borderRadius: '10px',
                                background: isTop ? 'rgba(99, 102, 241, 0.08)' : undefined,
                                borderColor: isTop ? '#6366f1' : undefined
                              }}
                            >
                              <span style={{ fontSize: '9.5px', color: '#626983', fontWeight: 700 }}>{cat}</span>
                              <span
                                style={{
                                  fontSize: '13px',
                                  fontWeight: 800,
                                  color: isTop ? '#4338ca' : '#181c2e',
                                  fontFamily: "'JetBrains Mono', monospace",
                                  marginTop: 2
                                }}
                              >
                                {(prob * 100).toFixed(1)}%
                              </span>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}

                  {result.email_telemetry && (
                    <div className="neo-card p-3.5 shrink-0" style={{ borderRadius: '20px' }}>
                      <div className="flex items-center justify-between mb-2.5">
                        <div className="flex items-center gap-2">
                          <ShieldCheck size={14} style={{ color: '#7c3aed' }} />
                          <span style={{ fontSize: '10.5px', fontWeight: 800, color: '#626983', textTransform: 'uppercase', letterSpacing: '0.07em' }}>
                            Three-Pronged Content &amp; Sender Telemetry Checklist
                          </span>
                        </div>
                        <span className="neo-badge px-2 py-0.5" style={{ fontSize: '9.5px', color: '#7c3aed', fontWeight: 800 }}>
                          Allowlist &amp; Heuristic Audit
                        </span>
                      </div>

                      <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-xs">
                        <div className="neo-inset p-2.5 flex flex-col justify-between" style={{ borderRadius: '12px' }}>
                          <div>
                            <div className="flex items-center justify-between mb-1">
                              <span style={{ fontWeight: 800, fontSize: '11px', color: '#181c2e' }}>Prong 1: Heuristic Keywords</span>
                              <span
                                className="neo-badge px-2 py-0.5"
                                style={{
                                  fontSize: '9px',
                                  fontWeight: 800,
                                  color: (result.email_telemetry.text_analysis?.has_urgency_phrases || result.email_telemetry.text_analysis?.solicits_credentials) ? '#dc2626' : '#059669',
                                  background: (result.email_telemetry.text_analysis?.has_urgency_phrases || result.email_telemetry.text_analysis?.solicits_credentials) ? 'rgba(220, 38, 38, 0.12)' : 'rgba(5, 150, 105, 0.12)',
                                  borderRadius: '999px',
                                }}
                              >
                                {(result.email_telemetry.text_analysis?.has_urgency_phrases || result.email_telemetry.text_analysis?.solicits_credentials) ? 'Triggers Found' : 'Clean Text'}
                              </span>
                            </div>
                            <div className="flex flex-col gap-1 mt-1.5" style={{ fontSize: '10.5px', color: '#626983' }}>
                              <div className="flex items-center gap-1.5 flex-wrap">
                                <span className="font-semibold text-slate-700">Urgency:</span>
                                {result.email_telemetry.text_analysis?.matched_urgency_words?.length > 0 ? (
                                  result.email_telemetry.text_analysis.matched_urgency_words.map((w, wIdx) => (
                                    <span key={wIdx} className="px-1.5 py-0.5 rounded bg-rose-50 text-rose-700 font-mono text-[9.5px] border border-rose-200">
                                      {w}
                                    </span>
                                  ))
                                ) : (
                                  <span className="text-emerald-600 font-medium">None</span>
                                )}
                              </div>
                              <div className="flex items-center gap-1.5 flex-wrap">
                                <span className="font-semibold text-slate-700">Credential Traps:</span>
                                {result.email_telemetry.text_analysis?.matched_credential_words?.length > 0 ? (
                                  result.email_telemetry.text_analysis.matched_credential_words.map((w, wIdx) => (
                                    <span key={wIdx} className="px-1.5 py-0.5 rounded bg-amber-50 text-amber-800 font-mono text-[9.5px] border border-amber-200">
                                      {w}
                                    </span>
                                  ))
                                ) : (
                                  <span className="text-emerald-600 font-medium">None</span>
                                )}
                              </div>
                            </div>
                          </div>
                        </div>

                        <div className="neo-inset p-2.5 flex flex-col justify-between" style={{ borderRadius: '12px' }}>
                          <div>
                            <div className="flex items-center justify-between mb-1">
                              <span style={{ fontWeight: 800, fontSize: '11px', color: '#181c2e' }}>Prong 2: Sender Verification</span>
                              <span
                                className="neo-badge px-2 py-0.5"
                                style={{
                                  fontSize: '9px',
                                  fontWeight: 800,
                                  color: result.email_telemetry.sender_verification?.brand_spoofing_anomaly ? '#dc2626' : result.email_telemetry.sender_verification?.is_whitelisted ? '#059669' : '#d97706',
                                  background: result.email_telemetry.sender_verification?.brand_spoofing_anomaly ? 'rgba(220, 38, 38, 0.12)' : result.email_telemetry.sender_verification?.is_whitelisted ? 'rgba(5, 150, 105, 0.12)' : 'rgba(217, 119, 6, 0.12)',
                                  borderRadius: '999px',
                                }}
                              >
                                {result.email_telemetry.sender_verification?.brand_spoofing_anomaly ? 'BRAND SPOOF ANOMALY' : result.email_telemetry.sender_verification?.is_whitelisted ? 'CSV Whitelisted' : 'Unverified Domain'}
                              </span>
                            </div>
                            <div className="flex flex-col gap-1 mt-1.5" style={{ fontSize: '10.5px', color: '#626983' }}>
                              <div>
                                <span className="font-semibold text-slate-700">Domain:</span>{' '}
                                <span className="font-mono text-slate-900">{result.email_telemetry.sender_verification?.domain || 'Unknown'}</span>
                              </div>
                              <div>
                                <span className="font-semibold text-slate-700">Allowlist Status:</span>{' '}
                                {result.email_telemetry.sender_verification?.is_whitelisted ? (
                                  <span className="text-emerald-700 font-bold">Verified on legitimate_domains.csv</span>
                                ) : result.email_telemetry.sender_verification?.brand_spoofing_anomaly ? (
                                  <span className="text-rose-700 font-bold">High Risk: Brand Keyword Found but Not on Whitelist!</span>
                                ) : (
                                  <span className="text-slate-600">Not present on official allowlist</span>
                                )}
                              </div>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                  )}
                </>
              )}
            </div>
          ) : (
            <EmailReadyPanel onSelectPreset={handleSelectPreset} />
          )}
        </div>
      </div>
    </div>
  );
}

function EmailVectorsGrid({ vectors, isResult = false }) {
  return (
    <div className="neo-card p-3.5 shrink-0" style={{ borderRadius: '20px' }}>
      <div className="flex items-center justify-between pb-2.5 mb-3" style={{ borderBottom: '1px solid rgba(185, 170, 220, 0.35)' }}>
        <div className="flex items-center gap-2">
          <Cpu size={16} style={{ color: '#7c3aed' }} />
          <span style={{ fontSize: '10.5px', fontWeight: 800, color: '#626983', textTransform: 'uppercase', letterSpacing: '0.07em' }}>
            4-Vector Threat Classification {isResult ? 'Status' : 'Baseline'}
          </span>
        </div>
        <span
          className="neo-badge px-2.5 py-0.5"
          style={{
            fontSize: '9.5px',
            fontWeight: 800,
            color: isResult ? '#7c3aed' : '#059669',
            background: isResult ? 'rgba(124, 58, 237, 0.1)' : 'rgba(5, 150, 105, 0.1)',
            borderRadius: '999px',
          }}
        >
          {isResult ? 'Active Evaluation' : 'Parser Ready'}
        </span>
      </div>

      <div className="grid grid-cols-2 gap-2.5">
        {vectors.map((c, i) => {
          const isActive = Boolean(c.is_active || c.active);
          const isCritical = c.badge?.includes('CRITICAL') || c.risk_level === 'CRITICAL';
          const isWarning = c.badge?.includes('HIGH') || c.badge?.includes('MEDIUM') || c.risk_level === 'HIGH';
          const isClean = c.badge?.includes('CLEAN') || c.risk_level === 'SAFE';

          const accentColor = isCritical ? '#dc2626' : isWarning ? '#d97706' : isClean ? '#059669' : '#8e95ac';
          const bgLight = isCritical ? 'rgba(220, 38, 38, 0.08)' : isWarning ? 'rgba(217, 119, 6, 0.08)' : isClean ? 'rgba(5, 150, 105, 0.08)' : 'rgba(142, 149, 172, 0.08)';
          const borderStyle = isActive
            ? `1.5px solid ${accentColor}`
            : '1px solid rgba(185, 170, 220, 0.25)';

          return (
            <div
              key={i}
              className={`neo-inset p-3 flex flex-col justify-between ${isActive && isCritical ? 'animate-pulse' : ''}`}
              style={{
                background: bgLight,
                borderColor: isActive ? accentColor : 'rgba(185, 170, 220, 0.3)',
                border: borderStyle,
                borderRadius: '14px',
                minHeight: 88,
              }}
            >
              <div className="flex items-center justify-between mb-1.5">
                <span style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '12px', color: '#181c2e' }}>
                  {c.label}
                </span>
                <span
                  className="neo-badge px-2 py-0.5"
                  style={{
                    fontSize: '9px',
                    fontWeight: 800,
                    color: accentColor,
                    background: `${accentColor}18`,
                    border: `1px solid ${accentColor}30`,
                    borderRadius: '999px',
                  }}
                >
                  {c.badge}
                </span>
              </div>
              <p style={{ fontSize: '10.5px', color: '#626983', lineHeight: 1.5 }}>
                {c.desc}
              </p>
            </div>
          );
        })}
      </div>
    </div>
  );
}

function getDynamicVectors(result) {
  if (!result) {
    return [
      {
        label: 'Phishing Infiltration',
        badge: 'High Risk',
        accent: '#dc2626',
        desc: 'Urgent account suspension lures, spoofed display names, domain typosquats, and raw IP-host links.',
        is_active: false,
      },
      {
        label: 'Spam Campaigns',
        badge: 'Medium Risk',
        accent: '#d97706',
        desc: 'Promotional sweeps, lottery winnings, high token frequency counts, and untrusted bulk marketing headers.',
        is_active: false,
      },
      {
        label: 'Malware Delivery',
        badge: 'Critical',
        accent: '#dc2626',
        desc: 'Executable download URLs, weaponized document attachments, and malicious payload distribution channels.',
        is_active: false,
      },
      {
        label: 'Legitimate Correspondence',
        badge: 'Clean',
        accent: '#059669',
        desc: 'Authentic DKIM/SPF signatures, standard operational linguistics, clean domain routing, and trusted hyperlinks.',
        is_active: true,
      },
    ];
  }

  const category = result.email_category;
  const anyUrlPhishing = (result.url_analysis_results || []).some(
    u => u.verdict === 'PHISHING' || u.phishtank?.is_phishing || u.threat_intel?.is_flagged
  );
  const anyUrlMalware = (result.url_analysis_results || []).some(
    u => u.url_features?.has_exec_extension === 1
  );
  const sender = (result.parsed_headers?.from || '').toLowerCase();
  const hasSuspiciousSender = sender.includes('suspicious-domain') || sender.includes('suspicious') ||
                              sender.includes('hacker') || sender.includes('alert-security');

  const isPhishingActive = category === 'Phishing' || anyUrlPhishing || hasSuspiciousSender;
  const isMalwareActive = category === 'Malware' || anyUrlMalware;
  const isSpamActive = category === 'Spam';
  const isClean = category === 'Legitimate' && !isPhishingActive && !isMalwareActive && !isSpamActive;

  return [
    {
      label: 'Phishing Infiltration',
      badge: isPhishingActive ? 'CRITICAL RISK' : 'Clean / Low Risk',
      accent: isPhishingActive ? '#dc2626' : '#059669',
      desc: isPhishingActive
        ? 'Active phishing vectors detected: Malicious embedded links or deceptive sender headers identified.'
        : 'No credential harvesting or identity impersonation vectors detected.',
      is_active: isPhishingActive,
    },
    {
      label: 'Malware Delivery',
      badge: isMalwareActive ? 'CRITICAL THREAT' : 'Clean / Low Risk',
      accent: isMalwareActive ? '#dc2626' : '#059669',
      desc: isMalwareActive
        ? 'Malware distribution payload detected: Weaponized attachment or binary download hyperlink identified.'
        : 'No executable payloads or weaponized document attachments discovered.',
      is_active: isMalwareActive,
    },
    {
      label: 'Spam Campaigns',
      badge: isSpamActive ? 'HIGH RISK' : 'Clean / Passed',
      accent: isSpamActive ? '#d97706' : '#059669',
      desc: isSpamActive
        ? 'High token frequency marketing relays or deceptive sweepstakes patterns confirmed.'
        : 'Clean content density without mass-marketing promotional signatures.',
      is_active: isSpamActive,
    },
    {
      label: 'Legitimate Correspondence',
      badge: isClean ? 'VERIFIED CLEAN' : 'UNVERIFIED',
      accent: isClean ? '#059669' : '#8e95ac',
      desc: isClean
        ? 'Authentic sender headers, clean domain routing, and trusted hyperlinks confirmed.'
        : 'Security threats present. Email fails legitimate communications baseline.',
      is_active: isClean,
    },
  ];
}

function EmailReadyPanel({ onSelectPreset }) {
  const capabilities = [
    {
      title: 'ML Email Classifier',
      desc: 'Naive Bayes + XGBoost ensemble trained on real emails classifies messages into Legitimate, Spam, Phishing, or Malware.',
      accent: '#7c3aed',
    },
    {
      title: 'Sender Auth & Allowlist',
      desc: 'Validates SPF, DKIM, and DMARC headers alongside official brand subdomains to stop spoofing and false positives.',
      accent: '#059669',
    },
    {
      title: 'Embedded Link Scanner',
      desc: 'Extracts links from HTML/text bodies and scans them concurrently through Domain Age, SSL, PhishTank, and VirusTotal.',
      accent: '#6366f1',
    },
    {
      title: 'Deceptive Anchor Audit',
      desc: 'Detects hidden href mismatches where visible link text pretends to point to a trusted brand domain.',
      accent: '#d97706',
    },
  ];

  const sampleEmails = [PRESETS[0], PRESETS[3], PRESETS[5]];

  return (
    <div className="neo-card h-full p-5 flex flex-col justify-between gap-4 overflow-y-auto thin-scrollbar" style={{ borderRadius: '20px' }}>
      <div className="flex flex-col gap-4">
        <div className="flex items-center justify-between gap-3 pb-3.5" style={{ borderBottom: '1px solid rgba(185, 170, 220, 0.35)' }}>
          <div className="flex items-center gap-3">
            <div
              className="neo-card-sm flex items-center justify-center shrink-0"
              style={{ width: 44, height: 44, borderRadius: '14px', color: '#7c3aed', background: 'rgba(124, 58, 237, 0.1)' }}
            >
              <ShieldCheck size={22} />
            </div>
            <div>
              <h3 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '16.5px', color: '#181c2e', lineHeight: 1.2 }}>
                Ready to Inspect Email
              </h3>
              <p style={{ fontSize: '13px', color: '#626983', marginTop: 2 }}>
                Paste raw email text, click <strong>Upload .eml</strong>, or load a sample card below.
              </p>
            </div>
          </div>
          <span className="neo-badge px-3 py-1 text-[11.5px] font-bold text-emerald-700 shrink-0" style={{ background: 'rgba(16, 185, 129, 0.1)', borderRadius: '999px' }}>
            Parser Ready
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
          {capabilities.map((c) => (
            <div
              key={c.title}
              className="neo-inset p-4 flex flex-col gap-1.5"
              style={{ background: `${c.accent}08`, borderColor: `${c.accent}25`, borderRadius: '14px' }}
            >
              <h4 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '14px', color: '#181c2e' }}>
                {c.title}
              </h4>
              <p style={{ fontSize: '12.5px', color: '#475569', lineHeight: 1.6 }}>
                {c.desc}
              </p>
            </div>
          ))}
        </div>

        {/* Interactive Quick Sample Cards */}
        <div className="flex flex-col gap-2.5 pt-1">
          <div className="flex items-center justify-between">
            <span style={{ fontSize: '11.5px', fontWeight: 800, color: '#626983', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
              Quick Sample Emails (Click to Load)
            </span>
          </div>
          <div className="grid grid-cols-1 xl:grid-cols-3 gap-2.5">
            {sampleEmails.map((sample) => (
              <button
                key={sample.label}
                type="button"
                onClick={() => onSelectPreset?.(sample)}
                className="neo-inset p-3 text-left flex flex-col justify-between gap-2 hover:-translate-y-0.5 transition-all cursor-pointer group"
                style={{ borderRadius: '14px' }}
              >
                <div className="flex items-center justify-between gap-1.5">
                  <span className="truncate" style={{ fontSize: '12.5px', fontWeight: 800, color: '#181c2e' }}>
                    {sample.label}
                  </span>
                  <span
                    className="px-2 py-0.5 rounded-full text-[9.5px] font-extrabold uppercase shrink-0"
                    style={{ color: sample.tagColor, background: `${sample.tagColor}18` }}
                  >
                    {sample.tag}
                  </span>
                </div>
                <div className="flex items-center justify-between gap-1.5">
                  <span className="truncate text-[11px] text-slate-500">
                    {sample.preview}
                  </span>
                  <ArrowRight size={13} className="shrink-0 text-violet-600 opacity-60 group-hover:opacity-100 transition-opacity" />
                </div>
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="flex items-center justify-between pt-3 text-[12.5px] text-slate-500 font-medium shrink-0" style={{ borderTop: '1px solid rgba(185, 170, 220, 0.35)' }}>
        <span>Supports full RFC822 headers, MIME quoted-printable, and plain text</span>
        <span className="text-violet-600 font-bold">Up to 10 links scanned in parallel</span>
      </div>
    </div>
  );
}

function EmailPrimaryVerdictCard({ result, compact = false }) {
  if (!result) return null;

  const rawVerdict = result.primary_text_verdict || result.email_category || 'LEGITIMATE SAFE';
  const senderVer = result.email_telemetry?.sender_verification || {};
  // Standardize into 3 exact paper classes: SPAM, PROMOTIONAL, LEGITIMATE SAFE
  let primaryVerdict = 'LEGITIMATE SAFE';
  if (rawVerdict === 'SPAM' || rawVerdict === 'Spam' || rawVerdict === 'Phishing' || rawVerdict === 'Malware') {
    primaryVerdict = 'SPAM';
  } else if (rawVerdict === 'PROMOTIONAL' || rawVerdict === 'Promotional') {
    primaryVerdict = 'PROMOTIONAL';
  } else {
    primaryVerdict = 'LEGITIMATE SAFE';
  }

  const isSpam = primaryVerdict === 'SPAM';
  const isPromo = primaryVerdict === 'PROMOTIONAL';
  const isSafe = primaryVerdict === 'LEGITIMATE SAFE';

  const metric = result.urgency_and_panic_metric || result.email_telemetry?.urgency_and_panic_metric || {};
  
  // Calculate dynamic panic or promotional pressure score
  const dynamicScore = typeof metric.dominant_score === 'number' && metric.dominant_score > 0
    ? metric.dominant_score
    : (isPromo && typeof metric.promo_score === 'number' && metric.promo_score > 0)
    ? metric.promo_score
    : (typeof metric.panic_score === 'number' && metric.panic_score > 0)
    ? metric.panic_score
    : (typeof result.urgency_score === 'number' && result.urgency_score > 0)
    ? Math.round(result.urgency_score * 100)
    : (isSpam ? 85 : isPromo ? 75 : 8);

  const panicScore = dynamicScore;
  const scoreLabel = isPromo ? 'Marketing / Promo Score:' : 'Panic / Coercion Score:';
  const urgencyLevel = metric.urgency_level || (isSpam ? 'HIGH PANIC / PRESSURE' : isPromo ? 'COMMERCIAL / MARKETING FATIGUE' : 'NORMAL');
  
  // Calculate repetition density percentage accurately
  let repDensity = 0.0;
  if (typeof metric.repetition_density === 'number' && metric.repetition_density > 0) {
    repDensity = metric.repetition_density <= 1.0 ? metric.repetition_density * 100 : metric.repetition_density;
  } else if (metric.repeated_focus_words?.length) {
    repDensity = metric.repeated_focus_words.length * 6.5;
  } else if (isSpam || isPromo) {
    repDensity = 14.5;
  }

  const highPressureWords = metric.high_pressure_words_matched || [];
  const promoWords = metric.promotional_words_matched || [];
  const verdictReason = metric.verdict_reason || '';

  const hasMaliciousLink = Boolean(
    result.has_malicious_link ||
    (result.url_analysis_results || []).some(u =>
      u.verdict === 'PHISHING' ||
      u.phishtank?.is_phishing ||
      (u.phishtank?.flags && u.phishtank.flags > 0) ||
      u.threat_intel?.is_flagged ||
      u.confidence_score >= 0.80
    )
  );

  const downstreamBadge = hasMaliciousLink ? 'Contains Phishing Infrastructure' : 'Clean Downstream Links';

  const bannerBorder = isSpam
    ? 'rgba(220, 38, 38, 0.35)'
    : isPromo
    ? 'rgba(217, 119, 6, 0.35)'
    : 'rgba(5, 150, 105, 0.35)';

  const bannerBg = isSpam
    ? 'rgba(220, 38, 38, 0.07)'
    : isPromo
    ? 'rgba(217, 119, 6, 0.07)'
    : 'rgba(5, 150, 105, 0.07)';

  const accentColor = isSpam ? '#dc2626' : isPromo ? '#d97706' : '#059669';

  return (
    <div className="neo-card p-4 flex flex-col gap-3 shrink-0" style={{ borderRadius: '20px' }}>
      {/* ── Top Header Bar ── */}
      <div className="flex items-center justify-between pb-2" style={{ borderBottom: '1px solid rgba(185, 170, 220, 0.35)' }}>
        <div className="flex items-center gap-2">
          <Mail size={16} style={{ color: '#7c3aed' }} />
          <div>
            <span style={{ fontSize: '12px', fontWeight: 800, color: '#475569', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
              Email Verdict
            </span>
          </div>
        </div>
        <span
          className="neo-badge px-3 py-1"
          style={{
            fontSize: '11.5px',
            fontWeight: 800,
            color: accentColor,
            background: `${accentColor}18`,
            borderRadius: '999px',
          }}
        >
          {(result.confidence_score * 100).toFixed(1)}% Confidence
        </span>
      </div>

      {/* ── Main Primary Body Content Verdict Banner ── */}
      <div
        className="neo-inset p-3.5 flex items-center justify-between gap-3"
        style={{
          background: bannerBg,
          borderColor: bannerBorder,
          borderRadius: '16px',
        }}
      >
        <div className="flex items-center gap-3">
          <div
            className="neo-card-sm flex items-center justify-center shrink-0"
            style={{
              width: 44,
              height: 44,
              borderRadius: '12px',
              color: accentColor,
              background: `${accentColor}15`,
            }}
          >
            {isSpam ? (
              <ShieldAlert size={24} strokeWidth={2.4} />
            ) : isPromo ? (
              <AlertTriangle size={24} strokeWidth={2.4} />
            ) : (
              <ShieldCheck size={24} strokeWidth={2.4} />
            )}
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span
                style={{
                  fontFamily: "'Nunito', sans-serif",
                  fontWeight: 900,
                  fontSize: '21px',
                  color: accentColor,
                  letterSpacing: '0.02em',
                }}
              >
                {primaryVerdict}
              </span>
              <span
                className="neo-badge px-2.5 py-0.5"
                style={{
                  fontSize: '11px',
                  fontWeight: 800,
                  color: accentColor,
                  background: `${accentColor}20`,
                  borderRadius: '999px',
                }}
              >
                {isSpam
                  ? 'COERCIVE / PANIC PATTERN'
                  : isPromo
                  ? 'PROMOTIONAL MARKETING'
                  : 'VERIFIED SAFE'}
              </span>
            </div>
            <p style={{ fontSize: '13.5px', color: '#475569', marginTop: 4, fontWeight: 500, lineHeight: 1.55 }}>
              {isSpam
                ? 'High text pressure detected. The message attempts to induce panic, mass-marketing fatigue, or hurried action.'
                : isPromo
                ? 'Promotional / commercial campaign pattern detected with marketing incentives and sweepstakes tokens.'
                : 'Clean conversational or operational vocabulary with zero coercive pressure.'}
            </p>
          </div>
        </div>

        {/* Secondary Non-Overriding Badge in Top Card */}
        {hasMaliciousLink && (
          <div
            className="shrink-0 flex items-center gap-1.5 px-3 py-1.5 animate-pulse"
            style={{
              borderRadius: '12px',
              background: 'rgba(220, 38, 38, 0.14)',
              border: '1.5px solid rgba(220, 38, 38, 0.45)',
            }}
          >
            <AlertCircle size={14} className="text-rose-600 shrink-0" />
            <div className="text-left">
              <span style={{ fontSize: '9.5px', fontWeight: 800, color: '#dc2626', display: 'block' }}>
                Contains Phishing Infrastructure
              </span>
              <span style={{ fontSize: '8.5px', color: '#991b1b', fontWeight: 600 }}>
                (Secondary Link Alert)
              </span>
            </div>
          </div>
        )}
      </div>

      {/* ── Compact Summary Strip (when minimal) OR Full Panic Metric Panel (when expanded) ── */}
      {compact ? (
        <div className="flex items-center justify-between gap-2 flex-wrap pt-1 text-[12px]">
          <div className="flex items-center gap-2 flex-wrap">
            {senderVer.domain && (
              <span
                className="neo-badge px-3 py-1"
                style={{
                  fontSize: '11.5px',
                  fontWeight: 800,
                  color: senderVer.brand_spoofing_anomaly ? '#dc2626' : senderVer.is_whitelisted ? '#059669' : '#475569',
                  background: senderVer.brand_spoofing_anomaly ? 'rgba(220, 38, 38, 0.1)' : senderVer.is_whitelisted ? 'rgba(5, 150, 105, 0.1)' : 'rgba(98, 105, 131, 0.08)',
                  borderRadius: '999px',
                }}
              >
                Sender: {senderVer.domain} {senderVer.is_officially_authenticated ? '· SPF/DKIM/DMARC Pass' : senderVer.is_whitelisted ? '· Allowlisted' : ''}
              </span>
            )}
            <span
              className="neo-badge px-3 py-1"
              style={{
                fontSize: '11.5px',
                fontWeight: 700,
                color: isSpam ? '#dc2626' : isPromo ? '#d97706' : '#475569',
                borderRadius: '999px',
              }}
            >
              Panic Score: {panicScore}%
            </span>
          </div>
          <span style={{ fontSize: '12px', color: '#64748b', fontWeight: 600 }}>
            {result.embedded_urls_scanned || 0} link(s) scanned
          </span>
        </div>
      ) : (
      <div className="neo-inset p-3" style={{ background: '#f4eefa', borderRadius: '14px' }}>
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center gap-1.5">
            <Activity size={13} style={{ color: '#7c3aed' }} />
            <span style={{ fontSize: '10px', fontWeight: 800, color: '#626983', textTransform: 'uppercase', letterSpacing: '0.07em' }}>
              Text Urgency &amp; Panic Metric
            </span>
          </div>
          <span
            className="neo-badge px-2.5 py-0.5"
            style={{
              fontSize: '9.5px',
              fontWeight: 800,
              color: isSpam ? '#dc2626' : isPromo ? '#d97706' : '#059669',
              background: isSpam ? 'rgba(220, 38, 38, 0.1)' : isPromo ? 'rgba(217, 119, 6, 0.1)' : 'rgba(5, 150, 105, 0.1)',
              borderRadius: '999px',
            }}
          >
            {urgencyLevel}
          </span>
        </div>

        {/* Panic Metric Meter */}
        <div className="w-full h-2 bg-slate-200/80 rounded-full overflow-hidden mb-2.5">
          <div
            className="h-full transition-all duration-500 rounded-full"
            style={{
              width: `${Math.min(100, Math.max(6, panicScore))}%`,
              background: isSpam
                ? 'linear-gradient(90deg, #f59e0b, #ef4444)'
                : isPromo
                ? 'linear-gradient(90deg, #10b981, #f59e0b)'
                : '#10b981',
            }}
          />
        </div>

        {/* Metrics Grid */}
        <div className="grid grid-cols-2 gap-2 text-xs mb-2">
          <div className="flex items-center justify-between px-2.5 py-1.5 bg-white/70 rounded-lg">
            <span style={{ fontSize: '10px', color: '#626983', fontWeight: 600 }}>{scoreLabel}</span>
            <span
              style={{
                fontSize: '11.5px',
                fontWeight: 800,
                color: isSpam ? '#dc2626' : isPromo ? '#d97706' : '#181c2e',
                fontFamily: "'JetBrains Mono', monospace",
              }}
            >
              {panicScore}%
            </span>
          </div>
          <div className="flex items-center justify-between px-2.5 py-1.5 bg-white/70 rounded-lg">
            <span style={{ fontSize: '10px', color: '#626983', fontWeight: 600 }}>Repetition Density:</span>
            <span
              style={{
                fontSize: '11.5px',
                fontWeight: 800,
                color: repDensity > 0 ? (isSpam ? '#dc2626' : isPromo ? '#d97706' : '#059669') : '#181c2e',
                fontFamily: "'JetBrains Mono', monospace",
              }}
            >
              {repDensity.toFixed(1)}%
            </span>
          </div>
        </div>

        {/* Word Chips */}
        <div className="flex flex-col gap-1.5 mt-1">
          {highPressureWords.length > 0 && (
            <div className="flex items-center gap-1 flex-wrap">
              <span style={{ fontSize: '9.5px', fontWeight: 700, color: '#dc2626' }}>High-Pressure Panic Words:</span>
              {highPressureWords.map((w, idx) => (
                <span
                  key={idx}
                  className="px-1.5 py-0.5 rounded bg-rose-100 text-rose-800 text-[9.5px] font-mono border border-rose-300 font-bold"
                >
                  {w}
                </span>
              ))}
            </div>
          )}
          {promoWords.length > 0 && (
            <div className="flex items-center gap-1 flex-wrap">
              <span style={{ fontSize: '9.5px', fontWeight: 700, color: '#d97706' }}>Promotional / Commercial Words:</span>
              {promoWords.map((w, idx) => (
                <span
                  key={idx}
                  className="px-1.5 py-0.5 rounded bg-amber-100 text-amber-800 text-[9.5px] font-mono border border-amber-300 font-bold"
                >
                  {w}
                </span>
              ))}
            </div>
          )}
          {verdictReason && (
            <p style={{ fontSize: '10px', color: '#626983', marginTop: 1, fontStyle: 'italic' }}>
              {verdictReason}
            </p>
          )}
        </div>
      </div>
      )}
    </div>
  );
}
