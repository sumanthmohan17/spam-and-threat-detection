import React from 'react';
import { BookOpen, ShieldAlert, Bug, AlertTriangle, ShieldCheck, Chrome, ArrowRight } from 'lucide-react';

export default function DefenseGuide({ onNavigate }) {
  const verdictCards = [
    {
      title: 'PHISHING — Block Immediately',
      color: '#dc2626',
      icon: ShieldAlert,
      summary: 'Triggered when lexical URL structure, brand impersonation (pHash or domain spoofing), newly registered domain risk, deceptive email anchors, or VirusTotal/PhishTank flags indicate credential theft.',
      action: 'Do not enter credentials, block sender domain, and purge from inbox.',
    },
    {
      title: 'MALWARE — Quarantine Payload',
      color: '#b91c1c',
      icon: Bug,
      summary: 'Triggered when embedded links point to executable payloads or suspicious attachments and malicious host indicators are detected.',
      action: 'Quarantine message and avoid downloading or executing linked files.',
    },
    {
      title: 'SPAM / PROMOTIONAL — Review',
      color: '#d97706',
      icon: AlertTriangle,
      summary: 'Triggered by high-pressure promotional language, lottery/prize lures, or unsolicited bulk marketing signals without confirmed credential-harvesting infrastructure.',
      action: 'Verify sender legitimacy before engaging with links.',
    },
    {
      title: 'LEGITIMATE SAFE — Safe to Proceed',
      color: '#059669',
      icon: ShieldCheck,
      summary: 'Assigned when domain age, valid SSL/TLS, clean threat feeds, authenticated SPF/DKIM/DMARC headers, or allowlisted official brand domains confirm authenticity.',
      action: 'Normal workflow may proceed safely.',
    },
  ];

  const extensionSteps = [
    'Open Google Chrome and navigate to chrome://extensions',
    'Enable Developer mode using the toggle in the top-right corner',
    'Click Load unpacked and select the extension/ folder inside the project directory',
  ];

  return (
    <div className="w-full h-full overflow-y-auto thin-scrollbar flex flex-col gap-4 pr-1.5 pb-4">
      <div className="flex items-center justify-between gap-4 shrink-0 px-0.5">
        <div className="flex items-center gap-3">
          <div
            className="neo-card-sm flex items-center justify-center shrink-0"
            style={{ width: 42, height: 42, borderRadius: '14px', color: '#059669', background: 'rgba(16, 185, 129, 0.1)' }}
          >
            <BookOpen size={20} strokeWidth={2.3} />
          </div>
          <div>
            <h2 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '18px', color: 'var(--neo-text-main, #181c2e)' }}>
              Threat Guide &amp; Browser Extension
            </h2>
            <p style={{ fontSize: '13px', color: 'var(--neo-text-muted, #626983)' }}>
              How verdicts are classified and how to connect the Chrome Manifest V3 popup scanner.
            </p>
          </div>
        </div>
      </div>

      {/* Verdict Playbook Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
        {verdictCards.map((card) => {
          const Icon = card.icon;
          return (
            <div
              key={card.title}
              className="neo-card p-5 flex flex-col gap-2.5"
              style={{ borderRadius: '18px', borderLeft: `4px solid ${card.color}` }}
            >
              <div className="flex items-center gap-2.5">
                <div
                  className="p-2 rounded-xl shrink-0"
                  style={{ background: `${card.color}15`, color: card.color }}
                >
                  <Icon size={18} />
                </div>
                <h3 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '15px', color: 'var(--neo-text-main, #181c2e)' }}>
                  {card.title}
                </h3>
              </div>
              <p style={{ fontSize: '13px', color: 'var(--neo-text-body, #2e334a)', lineHeight: 1.6 }}>
                {card.summary}
              </p>
              <div className="neo-inset p-2.5 mt-auto" style={{ borderRadius: '10px' }}>
                <span style={{ fontSize: '12px', fontWeight: 700, color: card.color }}>
                  Recommended Action:{' '}
                </span>
                <span style={{ fontSize: '12.5px', color: 'var(--neo-text-muted, #626983)' }}>
                  {card.action}
                </span>
              </div>
            </div>
          );
        })}
      </div>

      {/* Chrome Extension Setup Card */}
      <div className="neo-card p-5 flex flex-col gap-4" style={{ borderRadius: '20px' }}>
        <div className="flex items-center justify-between gap-3 flex-wrap pb-3" style={{ borderBottom: '1px solid var(--border, rgba(185, 170, 220, 0.35))' }}>
          <div className="flex items-center gap-3">
            <div
              className="neo-card-sm flex items-center justify-center shrink-0"
              style={{ width: 42, height: 42, borderRadius: '14px', color: '#6366f1', background: 'rgba(99, 102, 241, 0.1)' }}
            >
              <Chrome size={20} />
            </div>
            <div>
              <h3 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '15.5px', color: 'var(--neo-text-main, #181c2e)' }}>
                Chrome Browser Extension (Manifest V3)
              </h3>
              <p style={{ fontSize: '13px', color: 'var(--neo-text-muted, #626983)' }}>
                Scan active browser tabs in real time directly from your Chrome toolbar.
              </p>
            </div>
          </div>

          {onNavigate && (
            <button
              type="button"
              onClick={() => onNavigate('url')}
              className="neo-btn flex items-center gap-1.5 px-3.5 py-2 cursor-pointer"
              style={{ fontSize: '12.5px', fontWeight: 700, color: '#4f46e5', borderRadius: '11px' }}
            >
              <span>Test URL in Console</span>
              <ArrowRight size={14} />
            </button>
          )}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          {extensionSteps.map((step, idx) => (
            <div key={idx} className="neo-inset p-3.5 flex items-start gap-2.5" style={{ borderRadius: '14px' }}>
              <span
                className="w-6 h-6 rounded-full flex items-center justify-center shrink-0 text-[12px] font-extrabold text-white"
                style={{ background: '#6366f1' }}
              >
                {idx + 1}
              </span>
              <p style={{ fontSize: '13px', color: 'var(--neo-text-body, #2e334a)', lineHeight: 1.5 }}>
                {step}
              </p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
