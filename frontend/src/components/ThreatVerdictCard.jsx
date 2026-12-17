import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { ShieldAlert, ShieldCheck, AlertTriangle, Zap, Server, Compass, Hash, Eye, Globe, Clock, Lock, AlertCircle, FileText, ChevronDown, ChevronUp } from 'lucide-react';
import { BorderBeam, NumberTicker } from './magicui';

export default function ThreatVerdictCard({ result }) {
  const [showAllSignals, setShowAllSignals] = useState(false);
  if (!result) return null;

  const isPhishing = result.verdict === 'PHISHING' || result.email_category === 'Phishing' || result.email_category === 'Malware';
  const isWarning   = result.email_category === 'Spam';
  const isSafe      = !isPhishing && !isWarning;
  const rawScore    = result.confidence_score ?? (isPhishing ? 0.95 : 0.05);
  const confidence  = isSafe
    ? parseFloat(((1.0 - Math.min(rawScore, 0.49)) * 100).toFixed(1))
    : parseFloat(((rawScore) * 100).toFixed(1));

  const rawBrand = result.visual_match?.matched_brand || result.url_features?.target_brand ||
                   result.explanation?.signals?.target_brand || result.explanation?.signals?.matched_brand ||
                   (result.url_features?.is_official_domain && result.url_features?.domain?.split('.')[0]);
  const brandName = rawBrand ? rawBrand.charAt(0).toUpperCase() + rawBrand.slice(1) : null;
  const isOfficialOrHighAuth = Boolean(result.url_features?.is_official_domain || result.url_features?.is_high_authority);
  const isAuthenticBrand = Boolean(
    result.visual_match?.is_authentic_brand ||
    (isOfficialOrHighAuth && !result.url_features?.uses_ip && !result.url_features?.is_typosquatted && !result.url_features?.is_subdomain_nested)
  );
  const isBrandSpoofed = Boolean(
    !isAuthenticBrand && (
      result.url_features?.is_brand_spoofed ||
      result.visual_match?.is_impersonation_detected ||
      result.url_features?.is_typosquatted
    )
  );
  const impersonationSource = result.visual_match?.impersonation_source ||
    (result.url_features?.is_typosquatted ? 'Typosquatting' : result.url_features?.is_subdomain_nested ? 'Subdomain Nesting' : 'Brand Spoofing');

  // ── PhishTank Community Blocklist Verification ──
  const phishtankData = result.phishtank;
  const phishtankFlags = phishtankData?.flags ?? phishtankData?.malicious_count ?? (phishtankData?.is_phishing ? 1 : 0);
  const isPhishtankPhishing = Boolean(
    phishtankData?.is_phishing ||
    phishtankFlags > 0 ||
    phishtankData?.in_database ||
    phishtankData?.valid
  );

  const accent = isPhishing ? '#dc2626' : isWarning ? '#d97706' : '#059669';
  const accentLight = isPhishing ? 'rgba(220, 38, 38, 0.08)' : isWarning ? 'rgba(217, 119, 6, 0.08)' : 'rgba(5, 150, 105, 0.08)';
  const verdictText = result.verdict || result.email_category || 'UNKNOWN';

  // ── Domain Age Parsing & Conditional Formatting ──
  const domainAgeData = result.domain_age || result.url_features?.domain_age;
  const ageDays = domainAgeData?.age_in_days ?? domainAgeData?.ageDays;
  const isIp = domainAgeData?.is_ip || result.url_features?.uses_ip;
  const isDomaineeSuspicious = domainAgeData?.domainee_verdict === 'suspicious';
  const isNrd = domainAgeData?.is_nrd || isDomaineeSuspicious || (ageDays !== null && ageDays !== undefined && ageDays < 30);

  let domainAgeValue = 'Unknown';
  let domainAgeStatus = 'muted'; // Gray / Neutral
  let domainAgeTitle = domainAgeData?.summary || 'Domain registration date unavailable';

  if (isIp) {
    domainAgeValue = 'Raw IP (NRD)';
    domainAgeStatus = 'danger'; // Red
    domainAgeTitle = 'Raw IP host: Bypasses DNS registration';
  } else if (ageDays !== null && ageDays !== undefined) {
    if (ageDays < 30) {
      domainAgeValue = `${ageDays}d (NRD)`;
      domainAgeStatus = 'danger'; // Red (<30 days)
      domainAgeTitle = `Newly Registered Domain (${ageDays} days old via ${domainAgeData?.source || 'Domainee API'}) - High risk`;
    } else if (ageDays < 180) {
      domainAgeValue = `${ageDays} Days`;
      domainAgeStatus = 'warning'; // Yellow (<180 days)
      domainAgeTitle = `Young Domain (${ageDays} days old via ${domainAgeData?.source || 'Domainee API'}) - Requires scrutiny`;
    } else if (ageDays >= 365) {
      const yrs = Math.floor(ageDays / 365);
      domainAgeValue = `${yrs}y (${ageDays}d)`;
      domainAgeStatus = 'safe'; // Green (>1 year)
      domainAgeTitle = `Established Domain (${yrs}+ years old, registered ${domainAgeData.creation_date || ''} via ${domainAgeData?.source || 'Domainee API'})`;
    } else {
      domainAgeValue = `${ageDays} Days`;
      domainAgeStatus = 'warning';
      domainAgeTitle = `Maturing Domain (${ageDays} days old via ${domainAgeData?.source || 'Domainee API'})`;
    }
  } else if (isDomaineeSuspicious) {
    domainAgeValue = '<30d (NRD)';
    domainAgeStatus = 'danger';
    domainAgeTitle = 'Domainee API Flag: Registered less than 30 days ago';
  } else if (domainAgeData?.age_formatted) {
    domainAgeValue = domainAgeData.age_formatted;
    domainAgeStatus = domainAgeData.risk_level?.toLowerCase() === 'critical' ? 'danger' : 'muted';
  }

  // ── SSL/TLS Certificate Tracker Parsing ──
  const sslCertData = result.ssl_cert;
  let sslCertValue = 'No SSL';
  let sslCertStatus = 'muted';
  let sslCertTitle = sslCertData?.summary || 'SSL certificate telemetry';

  if (sslCertData) {
    if (sslCertData.is_self_signed) {
      sslCertValue = 'Self-Signed';
      sslCertStatus = 'danger';
      sslCertTitle = 'Self-signed or untrusted SSL certificate';
    } else if (sslCertData.is_expired) {
      sslCertValue = 'Expired';
      sslCertStatus = 'danger';
      sslCertTitle = 'Expired SSL certificate';
    } else if (sslCertData.is_newly_minted || (sslCertData.cert_age_in_days !== null && sslCertData.cert_age_in_days < 14)) {
      sslCertValue = `${sslCertData.cert_age_in_days}d (New)`;
      sslCertStatus = 'warning';
      sslCertTitle = `Newly minted certificate (${sslCertData.cert_age_in_days} days old via ${sslCertData.issuer_organization || 'CA'})`;
    } else if (sslCertData.cert_age_in_days !== null && sslCertData.cert_age_in_days !== undefined) {
      sslCertValue = `${sslCertData.cert_age_in_days}d Valid`;
      sslCertStatus = 'safe';
      sslCertTitle = `Valid SSL Certificate (${sslCertData.cert_age_in_days} days old, issued by ${sslCertData.issuer_organization || 'CA'})`;
    } else if (sslCertData.has_ssl) {
      sslCertValue = 'Valid SSL';
      sslCertStatus = 'safe';
      sslCertTitle = sslCertData.summary || 'Valid SSL certificate';
    } else {
      sslCertValue = 'HTTP Only';
      sslCertStatus = 'danger';
      sslCertTitle = 'No SSL/TLS certificate detected';
    }
  }

  return (
    <motion.div
      layout
      transition={{ type: 'spring', stiffness: 200, damping: 25 }}
      className="neo-card animate-fade-in shrink-0"
      style={{
        padding: '16px 18px',
        borderLeft: `5px solid ${accent}`,
        borderRadius: '20px',
        position: 'relative',
        overflow: 'visible',
      }}
    >
      {/* Subtle lavender accent glow */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          bottom: 0,
          width: 140,
          background: `linear-gradient(to right, ${accentLight}, transparent)`,
          pointerEvents: 'none',
          borderRadius: 'inherit',
        }}
      />

      {/* Magic UI Dynamic Threat Border Beam */}
      <BorderBeam
        size={260}
        duration={12}
        borderWidth={1.5}
        colorFrom={isPhishing ? '#ef4444' : isWarning ? '#f59e0b' : '#10b981'}
        colorTo={isPhishing ? '#dc2626' : isWarning ? '#d97706' : '#06b6d4'}
      />

      {/* ── Top Verdict & Confidence Row ── */}
      <div className="flex items-center justify-between relative mb-3">
        <div className="flex items-center gap-3">
          <div
            className="neo-card-sm flex items-center justify-center shrink-0"
            style={{
              width: 48,
              height: 48,
              borderRadius: '16px',
              color: accent,
              background: accentLight,
            }}
          >
            {isPhishing ? (
              <ShieldAlert size={28} strokeWidth={2.2} />
            ) : isWarning ? (
              <AlertTriangle size={28} strokeWidth={2.2} />
            ) : (
              <ShieldCheck size={28} strokeWidth={2.2} />
            )}
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span style={{ fontSize: '10px', fontWeight: 800, color: '#626983', textTransform: 'uppercase', letterSpacing: '0.08em' }}>
                Detection Verdict
              </span>
              <span
                className="neo-badge px-2.5 py-0.5"
                style={{
                  fontSize: '9.5px',
                  fontWeight: 800,
                  color: accent,
                  background: accentLight,
                  borderRadius: '999px',
                }}
              >
                {isPhishing ? 'MALICIOUS' : isWarning ? 'SUSPICIOUS' : 'VERIFIED SAFE'}
              </span>
            </div>
            <h3
              style={{
                fontFamily: "'Nunito', sans-serif",
                fontWeight: 900,
                fontSize: '24px',
                color: accent,
                lineHeight: 1.1,
                marginTop: 2,
              }}
            >
              {verdictText}
            </h3>
          </div>
        </div>

        {/* Confidence Percentage & Visual Progress Bar */}
        <div style={{ textAlign: 'right' }} className="shrink-0">
          <span style={{ fontSize: '10px', fontWeight: 800, color: '#626983', textTransform: 'uppercase', letterSpacing: '0.08em' }}>
            Confidence
          </span>
          <p
            style={{
              fontFamily: "'JetBrains Mono', monospace",
              fontWeight: 800,
              fontSize: '26px',
              color: accent,
              lineHeight: 1,
              marginTop: 2,
            }}
          >
            <NumberTicker value={confidence} decimalPlaces={1} className="text-inherit" />%
          </p>
          <div className="neo-track mt-1.5" style={{ width: 130, height: 7, marginLeft: 'auto', borderRadius: '999px' }}>
            <div
              className="fill-bar"
              style={{
                height: '100%',
                width: `${confidence}%`,
                background: `linear-gradient(90deg, ${accent}99, ${accent})`,
                borderRadius: '999px',
                boxShadow: `0 0 10px ${accent}60`,
              }}
            />
          </div>
        </div>
      </div>

      {/* ── PhishTank Community Blocklist Confirmed Threat Banner ── */}
      {isPhishtankPhishing && (
        <div
          className="flex items-center justify-between p-2.5 mb-3 neo-inset animate-pulse"
          style={{
            background: 'rgba(220, 38, 38, 0.08)',
            borderColor: 'rgba(220, 38, 38, 0.45)',
            borderRadius: '14px',
          }}
        >
          <div className="flex items-center gap-2">
            <ShieldAlert size={18} style={{ color: '#dc2626', flexShrink: 0 }} />
            <div>
              <span style={{ fontSize: '9.5px', fontWeight: 800, color: '#dc2626', textTransform: 'uppercase', letterSpacing: '0.07em', display: 'block' }}>
                PhishTank Community Blocklist Confirmed Threat
              </span>
              <span style={{ fontSize: '12px', fontWeight: 700, color: '#181c2e' }}>
                Verified Phishing ID: <strong style={{ color: '#dc2626', fontFamily: "'JetBrains Mono', monospace" }}>#{phishtankData.phish_id || 'Active'}</strong>
                {phishtankData.verified_at && <span className="ml-2 text-xs font-semibold text-slate-500">Verified: {phishtankData.verified_at}</span>}
              </span>
            </div>
          </div>
          <span
            className="neo-badge px-2.5 py-1"
            style={{
              fontSize: '10px',
              color: '#ffffff',
              fontWeight: 800,
              background: '#dc2626',
              borderRadius: '999px',
            }}
          >
            ACTIVE BLOCKLIST
          </span>
        </div>
      )}

      {/* ── Brand Status Banner (Spoofed or Verified Official) ── */}
      {isBrandSpoofed && brandName && (
        <div
          className="flex items-center justify-between p-2.5 mb-3 neo-inset"
          style={{
            background: 'rgba(220, 38, 38, 0.06)',
            borderColor: 'rgba(220, 38, 38, 0.28)',
            borderRadius: '14px',
          }}
        >
          <div className="flex items-center gap-2">
            <Zap size={16} style={{ color: '#dc2626', flexShrink: 0 }} />
            <div>
              <span style={{ fontSize: '9.5px', fontWeight: 800, color: '#dc2626', textTransform: 'uppercase', letterSpacing: '0.07em', display: 'block' }}>
                Brand Impersonation Detected
              </span>
              <span style={{ fontSize: '12px', fontWeight: 700, color: '#181c2e' }}>
                Spoofed Brand: <strong style={{ color: '#dc2626', fontFamily: "'JetBrains Mono', monospace" }}>{brandName}</strong>
                {isNrd && <span className="ml-2 text-xs font-extrabold text-red-600 bg-red-100 px-2 py-0.5 rounded-full">Age Anomaly (&lt;30d)</span>}
              </span>
            </div>
          </div>
          <span
            className="neo-badge px-2.5 py-1"
            style={{
              fontSize: '10px',
              color: '#dc2626',
              fontWeight: 800,
              background: 'rgba(220, 38, 38, 0.12)',
              border: '1px solid rgba(220, 38, 38, 0.25)',
              borderRadius: '999px',
            }}
          >
            {impersonationSource}
          </span>
        </div>
      )}

      {isAuthenticBrand && brandName && (
        <div
          className="flex items-center justify-between p-2.5 mb-3 neo-inset"
          style={{
            background: 'rgba(5, 150, 105, 0.06)',
            borderColor: 'rgba(5, 150, 105, 0.28)',
            borderRadius: '14px',
          }}
        >
          <div className="flex items-center gap-2">
            <ShieldCheck size={16} style={{ color: '#059669', flexShrink: 0 }} />
            <div>
              <span style={{ fontSize: '9.5px', fontWeight: 800, color: '#059669', textTransform: 'uppercase', letterSpacing: '0.07em', display: 'block' }}>
                Authentic Brand Identity
              </span>
              <span style={{ fontSize: '12px', fontWeight: 700, color: '#181c2e' }}>
                Official Brand: <strong style={{ color: '#059669', fontFamily: "'JetBrains Mono', monospace" }}>{brandName}</strong>
              </span>
            </div>
          </div>
          <span
            className="neo-badge px-2.5 py-1"
            style={{
              fontSize: '10px',
              color: '#059669',
              fontWeight: 800,
              background: 'rgba(5, 150, 105, 0.12)',
              border: '1px solid rgba(5, 150, 105, 0.25)',
              borderRadius: '999px',
            }}
          >
            Verified Official Domain
          </span>
        </div>
      )}

      {/* ── High-Urgency Page Text / Social Engineering Alert Banner ── */}
      {result.page_text_signals?.risk_score >= 40 && (
        <div
          className="flex items-center justify-between p-2.5 mb-3 neo-inset"
          style={{
            background: 'rgba(220, 38, 38, 0.06)',
            borderColor: 'rgba(220, 38, 38, 0.28)',
            borderRadius: '14px',
          }}
        >
          <div className="flex items-center gap-2">
            <AlertCircle size={16} style={{ color: '#dc2626', flexShrink: 0 }} />
            <div>
              <span style={{ fontSize: '9.5px', fontWeight: 800, color: '#dc2626', textTransform: 'uppercase', letterSpacing: '0.07em', display: 'block' }}>
                High-Urgency Social Engineering Triggers ({result.page_text_signals.risk_score}% Threat)
              </span>
              <span style={{ fontSize: '11px', fontWeight: 700, color: '#181c2e' }}>
                Matched:{' '}
                {result.page_text_signals.matched_keywords?.map((kw, i) => (
                  <span key={i} className="inline-block mr-1 text-[10.5px] font-extrabold text-red-600 bg-red-100 px-1.5 py-0.5 rounded-md">
                    "{kw}"
                  </span>
                ))}
              </span>
            </div>
          </div>
          <span
            className="neo-badge px-2.5 py-1"
            style={{
              fontSize: '10px',
              color: '#dc2626',
              fontWeight: 800,
              background: 'rgba(220, 38, 38, 0.12)',
              border: '1px solid rgba(220, 38, 38, 0.25)',
              borderRadius: '999px',
            }}
          >
            Psychological Coercion
          </span>
        </div>
      )}

      {/* ── 5 Essential Signal Tiles (Extra Technical Signals Collapsible) ── */}
      {(result.url_features || result.visual_match || result.threat_intel || result.domain_age || result.ssl_cert || result.page_text_signals || result.phishtank) && (
        <div className="pt-3" style={{ borderTop: '1px solid rgba(185, 170, 220, 0.35)' }}>
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2.5">
            <SignalChip
              key="signal-domain-age"
              icon={Clock}
              label="Domain Age"
              value={domainAgeValue}
              status={domainAgeStatus}
              title={domainAgeTitle}
              mono
            />
            {result.ssl_cert && (
              <SignalChip
                key="signal-ssl-cert"
                icon={Lock}
                label="SSL/TLS Cert"
                value={sslCertValue}
                status={sslCertStatus}
                title={sslCertTitle}
                mono
              />
            )}
            {result.threat_intel && (
              <SignalChip
                key="signal-virustotal"
                icon={Globe}
                label="VirusTotal"
                value={
                  (result.threat_intel.total_flags !== undefined ? result.threat_intel.total_flags : result.threat_intel.malicious_count) > 0 || result.threat_intel.is_flagged
                    ? `${result.threat_intel.total_flags ?? result.threat_intel.malicious_count} Flags`
                    : '0 Flags'
                }
                status={(result.threat_intel.total_flags > 0 || result.threat_intel.malicious_count > 0 || result.threat_intel.is_flagged) ? 'danger' : 'safe'}
              />
            )}
            {result.phishtank && (
              <SignalChip
                key="signal-phishtank"
                icon={ShieldAlert}
                label="PhishTank"
                value={isPhishtankPhishing ? `${phishtankFlags || 1} Flags` : '0 Flags'}
                status={isPhishtankPhishing ? 'danger' : 'safe'}
                title={phishtankData.source || 'PhishTank Community Blocklist'}
              />
            )}
            {result.url_features && (
              <SignalChip
                key="signal-brand-spoof"
                icon={Compass}
                label="Brand Spoof"
                value={isBrandSpoofed ? (result.url_features.target_brand?.toUpperCase() || 'Detected') : 'Clean'}
                status={isBrandSpoofed ? 'danger' : 'safe'}
              />
            )}

            {showAllSignals && (
              <>
                {result.url_features && (
                  <>
                    <SignalChip
                      key="signal-ip-host"
                      icon={Server}
                      label="IP Host"
                      value={result.url_features.uses_ip ? 'Yes (Risky)' : 'Clean FQDN'}
                      status={result.url_features.uses_ip ? 'danger' : 'safe'}
                    />
                    <SignalChip
                      key="signal-entropy"
                      icon={Hash}
                      label="URL Entropy"
                      value={`${result.url_features.entropy} bits`}
                      status={result.url_features.entropy > 4.2 ? 'warning' : 'neutral'}
                      mono
                    />
                  </>
                )}
                {result.page_text_signals && result.page_text_signals.risk_score > 0 && (
                  <SignalChip
                    key="signal-page-urgency"
                    icon={FileText}
                    label="Page Urgency"
                    value={`${result.page_text_signals.risk_score}% Risk`}
                    status={result.page_text_signals.risk_score >= 40 ? 'danger' : 'warning'}
                    title={`Social Engineering Triggers (${result.page_text_signals.risk_score}%): ${result.page_text_signals.matched_keywords?.join(', ')}`}
                    mono
                  />
                )}
                {result.visual_match && (
                  <SignalChip
                    key="signal-visual-phash"
                    icon={Eye}
                    label="Visual pHash"
                    value={
                      isAuthenticBrand
                        ? `Official: ${brandName || 'Brand'}`
                        : result.visual_match.is_impersonation_detected
                        ? `Spoof: ${result.visual_match.matched_brand || 'Match'}`
                        : result.visual_match.is_authentic_brand
                        ? `Official: ${result.visual_match.matched_brand || 'Brand'}`
                        : 'No Match'
                    }
                    status={!isAuthenticBrand && result.visual_match.is_impersonation_detected ? 'danger' : 'safe'}
                  />
                )}
              </>
            )}
          </div>

          <div className="mt-2.5 flex justify-end">
            <button
              type="button"
              onClick={() => setShowAllSignals(prev => !prev)}
              className="flex items-center gap-1.5 text-[12px] font-bold text-slate-500 hover:text-indigo-600 transition-colors"
            >
              {showAllSignals ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
              <span>{showAllSignals ? 'Fewer Technical Signals' : 'More Technical Signals'}</span>
            </button>
          </div>
        </div>
      )}
    </motion.div>
  );
}

function SignalChip({ icon: Icon, label, value, status = 'neutral', mono = false, title = '' }) {
  const statusStyles = {
    danger: {
      color: '#dc2626',
      bg: 'rgba(220, 38, 38, 0.08)',
      border: 'rgba(220, 38, 38, 0.28)',
    },
    warning: {
      color: '#d97706',
      bg: 'rgba(217, 119, 6, 0.08)',
      border: 'rgba(217, 119, 6, 0.28)',
    },
    safe: {
      color: '#059669',
      bg: 'rgba(5, 150, 105, 0.08)',
      border: 'rgba(5, 150, 105, 0.28)',
    },
    neutral: {
      color: '#6366f1',
      bg: 'rgba(99, 102, 241, 0.08)',
      border: 'rgba(99, 102, 241, 0.28)',
    },
    muted: {
      color: '#626983',
      bg: 'rgba(98, 105, 131, 0.08)',
      border: 'rgba(98, 105, 131, 0.25)',
    },
  }[status] || {
    color: '#626983',
    bg: 'rgba(98, 105, 131, 0.08)',
    border: 'rgba(98, 105, 131, 0.25)',
  };

  return (
    <div
      className="neo-inset p-3 flex flex-col justify-between min-w-0"
      style={{
        background: statusStyles.bg,
        borderColor: statusStyles.border,
        borderRadius: '14px',
        minHeight: 70,
      }}
      title={title || value}
    >
      <div className="flex items-center gap-1.5 mb-1.5 min-w-0">
        <Icon size={14} style={{ color: statusStyles.color, flexShrink: 0 }} />
        <span
          style={{
            fontSize: '11px',
            fontWeight: 800,
            color: '#626983',
            textTransform: 'uppercase',
            letterSpacing: '0.05em',
            whiteSpace: 'nowrap',
            overflow: 'hidden',
            textOverflow: 'ellipsis',
          }}
        >
          {label}
        </span>
      </div>
      <p
        style={{
          fontSize: '13.5px',
          fontWeight: 800,
          color: statusStyles.color,
          fontFamily: mono ? "'JetBrains Mono', monospace" : "'Nunito', sans-serif",
          lineHeight: 1.25,
          whiteSpace: 'nowrap',
          overflow: 'hidden',
          textOverflow: 'ellipsis',
        }}
      >
        {value}
      </p>
    </div>
  );
}
