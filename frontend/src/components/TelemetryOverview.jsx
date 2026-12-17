import React, { useState, useEffect } from 'react';
import {
  Activity,
  Cpu,
  ShieldCheck,
  Database,
  RefreshCw,
  Clock,
  Trash2,
  Link,
  Mail,
  CheckCircle2,
  AlertTriangle,
} from 'lucide-react';
import { checkHealth } from '../services/api';
import { getScanHistory, clearScanHistory } from '../services/scanHistory';

export default function TelemetryOverview({ onNavigate }) {
  const [health, setHealth] = useState(null);
  const [loadingHealth, setLoadingHealth] = useState(false);
  const [history, setHistory] = useState(() => getScanHistory());

  const loadTelemetry = async () => {
    setLoadingHealth(true);
    try {
      const h = await checkHealth().catch(() => null);
      if (h) setHealth(h);
    } finally {
      setLoadingHealth(false);
    }
  };

  useEffect(() => {
    loadTelemetry();
    const syncHistory = () => setHistory(getScanHistory());
    window.addEventListener('scan-history-updated', syncHistory);
    return () => window.removeEventListener('scan-history-updated', syncHistory);
  }, []);

  const modelCards = [
    {
      title: 'URL Phishing Ensemble',
      metric: '98.25%',
      sub: 'Random Forest + XGBoost · 12,000 Real URLs',
      color: '#6366f1',
      actionLabel: 'Open URL Inspector',
      targetTab: 'url',
    },
    {
      title: 'Email Threat Ensemble',
      metric: '94.38%',
      sub: 'Naive Bayes + XGBoost · 5,603 Real Emails',
      color: '#7c3aed',
      actionLabel: 'Open Email Inspector',
      targetTab: 'email',
    },
    {
      title: 'Backend Pipeline Status',
      metric: health?.status === 'online' ? 'Online' : 'Standby',
      sub: health?.version ? `FastAPI v${health.version} · Port 8000` : 'FastAPI Multi-Modal Engine',
      color: health?.status === 'online' ? '#059669' : '#d97706',
    },
  ];

  const integrations = [
    { name: 'VirusTotal v3', role: 'Multi-engine URL reputation lookup' },
    { name: 'Google Safe Browsing', role: 'Live phishing & malware list check' },
    { name: 'PhishTank Feed', role: 'Community-verified phishing database' },
    { name: 'WHOIS / RDAP Domain Age', role: 'Newly Registered Domain (NRD) check' },
    { name: 'SSL / TLS Inspector', role: 'Live certificate issuer & expiry audit' },
    { name: 'Groq AI Synthesis', role: 'Plain-English security reasoning' },
  ];

  return (
    <div className="w-full h-full overflow-y-auto thin-scrollbar flex flex-col gap-4 pr-1.5 pb-4">
      {/* Header */}
      <div className="flex items-center justify-between gap-4 shrink-0 px-0.5">
        <div className="flex items-center gap-3">
          <div
            className="neo-card-sm flex items-center justify-center shrink-0"
            style={{ width: 42, height: 42, borderRadius: '14px', color: '#6366f1', background: 'rgba(99, 102, 241, 0.1)' }}
          >
            <Activity size={20} strokeWidth={2.3} />
          </div>
          <div>
            <h2 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '18px', color: 'var(--neo-text-main, #181c2e)' }}>
              System Telemetry &amp; Scan History
            </h2>
            <p style={{ fontSize: '13px', color: 'var(--neo-text-muted, #626983)' }}>
              Model accuracy benchmarks, live backend status, and recent session inspections.
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={loadTelemetry}
          className="neo-btn flex items-center gap-1.5 px-3.5 py-2 cursor-pointer"
          style={{ fontSize: '12.5px', fontWeight: 700, borderRadius: '12px' }}
        >
          <RefreshCw size={14} className={loadingHealth ? 'animate-spin' : ''} />
          <span>Refresh Status</span>
        </button>
      </div>

      {/* Top 3 Benchmark & Status Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3.5">
        {modelCards.map((card) => (
          <div
            key={card.title}
            onClick={card.targetTab && onNavigate ? () => onNavigate(card.targetTab) : undefined}
            className={`neo-card p-4.5 flex flex-col justify-between gap-2 ${card.targetTab ? 'cursor-pointer hover:-translate-y-0.5 transition-transform' : ''}`}
            style={{ borderRadius: '18px', padding: '18px' }}
          >
            <span style={{ fontSize: '11.5px', fontWeight: 800, color: 'var(--neo-text-muted, #626983)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
              {card.title}
            </span>
            <span style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 900, fontSize: '24px', color: card.color }}>
              {card.metric}
            </span>
            <span style={{ fontSize: '12.5px', color: 'var(--neo-text-muted, #626983)', lineHeight: 1.45 }}>
              {card.sub}
            </span>
          </div>
        ))}
      </div>

      {/* Bottom 2-Column Split: Session History + Active Intelligence Feeds */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* Session Scan History (7 cols) */}
        <div className="lg:col-span-7 neo-card p-5 flex flex-col gap-3.5" style={{ borderRadius: '20px' }}>
          <div className="flex items-center justify-between gap-2 pb-2.5" style={{ borderBottom: '1px solid var(--border, rgba(185, 170, 220, 0.35))' }}>
            <div className="flex items-center gap-2">
              <Clock size={16} style={{ color: '#6366f1' }} />
              <h3 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '15.5px', color: 'var(--neo-text-main, #181c2e)' }}>
                Recent Session Scans ({history.length})
              </h3>
            </div>
            {history.length > 0 && (
              <button
                type="button"
                onClick={() => { clearScanHistory(); setHistory([]); }}
                className="flex items-center gap-1 text-slate-500 hover:text-red-500 transition-colors text-[12px] font-semibold cursor-pointer"
              >
                <Trash2 size={13} /> Clear
              </button>
            )}
          </div>

          {history.length === 0 ? (
            <div className="neo-inset p-6 flex flex-col items-center justify-center text-center gap-2" style={{ borderRadius: '14px' }}>
              <Database size={22} className="text-indigo-500 opacity-75" />
              <p style={{ fontSize: '13.5px', fontWeight: 700, color: 'var(--neo-text-main, #181c2e)' }}>
                No scans recorded in this browser session yet
              </p>
              <p style={{ fontSize: '12.5px', color: 'var(--neo-text-muted, #626983)' }}>
                Run any URL or Email inspection to track verdicts and confidence scores here.
              </p>
            </div>
          ) : (
            <div className="flex flex-col gap-2 max-h-[340px] overflow-y-auto thin-scrollbar pr-1">
              {history.map((item) => {
                const vUpper = String(item.verdict || '').toUpperCase();
                const isDanger = vUpper.includes('PHISH') || vUpper.includes('MALWARE');
                const isWarn = vUpper === 'SPAM' || vUpper === 'PROMOTIONAL';
                const isSafe = vUpper.includes('SAFE') || vUpper.includes('LEGIT');
                const badgeColor = isDanger ? '#dc2626' : isWarn ? '#d97706' : isSafe ? '#059669' : '#d97706';
                const baseConf = typeof item.confidence === 'number' ? item.confidence : null;
                const displayScore =
                  baseConf === null
                    ? null
                    : isSafe && baseConf < 0.5
                    ? 1.0 - baseConf
                    : baseConf;
                const scoreLabel = isSafe
                  ? item.type === 'URL'
                    ? 'Safe'
                    : 'Legit'
                  : vUpper.includes('MALWARE')
                  ? 'Malware'
                  : isWarn
                  ? 'Spam'
                  : 'Phishing';
                return (
                  <div
                    key={item.id}
                    className="neo-inset p-3 flex items-center justify-between gap-3"
                    style={{ borderRadius: '12px' }}
                  >
                    <div className="flex items-center gap-2.5 min-w-0 flex-1">
                      <span
                        className="p-1.5 rounded-lg shrink-0"
                        style={{ background: item.type === 'URL' ? 'rgba(99, 102, 241, 0.12)' : 'rgba(124, 58, 237, 0.12)', color: item.type === 'URL' ? '#6366f1' : '#7c3aed' }}
                      >
                        {item.type === 'URL' ? <Link size={14} /> : <Mail size={14} />}
                      </span>
                      <div className="min-w-0">
                        <p className="truncate" style={{ fontSize: '12.5px', fontWeight: 700, fontFamily: "'JetBrains Mono', monospace", color: 'var(--neo-text-main, #181c2e)' }}>
                          {item.target}
                        </p>
                        <span style={{ fontSize: '11px', color: 'var(--neo-text-muted, #626983)' }}>
                          {new Date(item.timestamp).toLocaleTimeString()} · {item.type} Scan
                        </span>
                      </div>
                    </div>

                    <div className="flex items-center gap-2 shrink-0">
                      {displayScore !== null && (
                        <span
                          style={{
                            fontSize: '11.5px',
                            fontFamily: "'JetBrains Mono', monospace",
                            fontWeight: 700,
                            color: badgeColor,
                          }}
                        >
                          {(displayScore * 100).toFixed(0)}% {scoreLabel}
                        </span>
                      )}
                      <span
                        className="px-2.5 py-0.5 rounded-full text-[10.5px] font-extrabold uppercase"
                        style={{ color: badgeColor, background: `${badgeColor}18` }}
                      >
                        {item.verdict}
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {/* Active Security Modules (5 cols) */}
        <div className="lg:col-span-5 neo-card p-5 flex flex-col gap-3.5" style={{ borderRadius: '20px' }}>
          <div className="flex items-center gap-2 pb-2.5" style={{ borderBottom: '1px solid var(--border, rgba(185, 170, 220, 0.35))' }}>
            <Cpu size={16} style={{ color: '#7c3aed' }} />
            <h3 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '15.5px', color: 'var(--neo-text-main, #181c2e)' }}>
              Active Threat Intel Modules
            </h3>
          </div>

          <div className="flex flex-col gap-2.5">
            {integrations.map((mod) => (
              <div
                key={mod.name}
                className="neo-inset p-3 flex items-center justify-between gap-2"
                style={{ borderRadius: '12px' }}
              >
                <div className="min-w-0">
                  <p style={{ fontSize: '13px', fontWeight: 700, color: 'var(--neo-text-main, #181c2e)' }}>
                    {mod.name}
                  </p>
                  <p style={{ fontSize: '12px', color: 'var(--neo-text-muted, #626983)' }}>
                    {mod.role}
                  </p>
                </div>
                {health?.status === 'online' ? (
                  <CheckCircle2 size={16} className="text-emerald-600 shrink-0" />
                ) : (
                  <AlertTriangle size={16} className="text-amber-500 shrink-0" />
                )}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
