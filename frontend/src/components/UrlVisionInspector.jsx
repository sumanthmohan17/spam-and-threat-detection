import React, { useState, useRef, useEffect } from 'react';
import {
  Globe,
  Upload,
  Search,
  FileImage,
  ShieldAlert,
  ShieldCheck,
  Loader2,
  Trash2,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  ArrowRight,
  Lock,
  Clock,
} from 'lucide-react';
import axios from 'axios';
import ThreatVerdictCard from './ThreatVerdictCard';
import GroqExplanationCard from './GroqExplanationCard';
import PresetDropdown from './PresetDropdown';
import { Button, Skeleton, Spinner } from './heroui';
import { evaluateUrlThreat, computePhashFromFile } from '../services/api';
import { recordScanHistory } from '../services/scanHistory';

const PRESETS = [
  { label: 'PayPal (Raw IP)',     url: 'http://192.168.1.50/paypal-verify/login.php',       pageText: 'Urgent: Verify your PayPal account password immediately.',             phash: 'b865c79ecac39c41', tag: 'Phish',      tagColor: '#dc2626' },
  { label: 'Allegro (PhishTank)', url: 'https://allegro-platnosc.pl/login',                 pageText: 'Pilne: Zaloguj sie aby zrealizowac platnosc Allegro.',                 phash: '',                 tag: 'PhishTank',  tagColor: '#ea580c' },
  { label: 'Apple Typosquat',    url: 'http://app1e-id-verification-account.xyz/login',     pageText: 'Security Alert: Apple ID locked due to unauthorized login.',             phash: 'b4c6c3399e316996', tag: 'Typosquat',  tagColor: '#7c3aed' },
  { label: 'Amazon .click',      url: 'https://amazon.com.billing-update.click/checkout',   pageText: 'Urgent: Amazon Prime payment method update required.',                  phash: 'af207acaab342eca', tag: 'Deceptive',  tagColor: '#d97706' },
  { label: 'Microsoft Harvest',  url: 'https://login-microsoft365-verify.auth-update.com',  pageText: 'Action Required: Your Outlook mailbox is expiring.',                    phash: '994c19b3e64c19bb', tag: 'Harvest',    tagColor: '#2563eb' },
  { label: 'Chase Bank Spoof',   url: 'http://chase-bank-security-verify.top/signin',       pageText: 'Verify your Chase banking credentials to unlock card.',                  phash: 'fac5a1ca9e188e3c', tag: 'Bank Phish', tagColor: '#dc2626' },
  { label: 'GitHub (Clean)',     url: 'https://github.com/torvalds/linux',                  pageText: 'Linux kernel source tree repository.',                                  phash: '',                 tag: 'Legitimate', tagColor: '#059669' },
];

export default function UrlVisionInspector({ onNavigate }) {
  const [url, setUrl] = useState('');
  const [pageText, setPageText] = useState('');
  const [phashHex, setPhashHex] = useState('');
  const [showVisualTools, setShowVisualTools] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const reportRef = useRef(null);
  const outputSectionRef = useRef(null);
  const mainScrollCanvasRef = useRef(null);
  const abortControllerRef = useRef(null);
  const imageAbortRef = useRef(null);

  const fileInputRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const [uploadingImage, setUploadingImage] = useState(false);
  const [visualMatchInfo, setVisualMatchInfo] = useState(null);
  const [imageError, setImageError] = useState(null);

  // Direct Parent Container Auto-Scroll on Analysis Loading
  useEffect(() => {
    if (loading && outputSectionRef.current && mainScrollCanvasRef.current) {
      const timer = setTimeout(() => {
        // Calculate target coordinates relative to the active scrollable canvas wrapper
        const targetScrollY = outputSectionRef.current.offsetTop;

        mainScrollCanvasRef.current.scrollTo({
          top: targetScrollY,
          behavior: 'smooth',
        });
      }, 50);
      return () => clearTimeout(timer);
    }
  }, [loading]);

  // Fault-isolation lifecycle cleanup: abort pending network requests and release blob URLs on unmount
  useEffect(() => {
    return () => {
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
      }
      if (imageAbortRef.current) {
        imageAbortRef.current.abort();
      }
      if (imagePreview) {
        URL.revokeObjectURL(imagePreview);
      }
    };
  }, [imagePreview]);

  const handleSelectPreset = (p) => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    setUrl(p.url);
    setPageText(p.pageText || '');
    setPhashHex(p.phash || '');
    setSelectedFile(null);
    if (imagePreview) URL.revokeObjectURL(imagePreview);
    setImagePreview(null);
    setVisualMatchInfo(null);
    setImageError(null);
    setResult(null);
    setError(null);
  };

  const handleUrlChange = (newUrl) => {
    setUrl(newUrl);
    if (!selectedFile && phashHex && PRESETS.some(p => p.phash === phashHex)) {
      setPhashHex('');
      setVisualMatchInfo(null);
    }
    if (pageText && PRESETS.some(p => p.pageText === pageText)) {
      setPageText('');
    }
  };

  const handleResetAll = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    if (imageAbortRef.current) {
      imageAbortRef.current.abort();
    }
    setUrl('');
    setPageText('');
    setPhashHex('');
    handleClearImage();
    setResult(null);
    setError(null);
  };

  const processImageFile = async (file) => {
    if (!file) return;
    if (!file.type.startsWith('image/')) {
      setImageError('Please select a valid image file (PNG, JPG, WEBP, GIF).');
      return;
    }
    setImageError(null);
    setSelectedFile(file);
    if (imagePreview) URL.revokeObjectURL(imagePreview);
    setImagePreview(URL.createObjectURL(file));
    setUploadingImage(true);

    if (imageAbortRef.current) {
      imageAbortRef.current.abort();
    }
    const controller = new AbortController();
    imageAbortRef.current = controller;

    const formData = new FormData();
    formData.append('file', file);
    try {
      const resData = await computePhashFromFile(formData, controller.signal);
      if (resData?.phash_hex) {
        setPhashHex(resData.phash_hex);
        setVisualMatchInfo(resData.visual_match);
      }
    } catch (err) {
      if (axios.isCancel(err) || err?.name === 'CanceledError' || err?.name === 'AbortError') {
        return;
      }
      setImageError(err.response?.data?.detail || err.response?.data?.error || 'Failed to compute pHash.');
    } finally {
      setUploadingImage(false);
    }
  };

  const handleDragOver  = (e) => { e.preventDefault(); e.stopPropagation(); setIsDragging(true); };
  const handleDragLeave = (e) => { e.preventDefault(); e.stopPropagation(); setIsDragging(false); };
  const handleDrop      = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
    if (e.dataTransfer.files?.[0]) processImageFile(e.dataTransfer.files[0]);
  };
  const handleFileSelect = (e) => {
    if (e.target.files?.[0]) processImageFile(e.target.files[0]);
  };
  const handleClearImage = (e) => {
    if (e) e.stopPropagation();
    if (imageAbortRef.current) {
      imageAbortRef.current.abort();
    }
    setSelectedFile(null);
    if (imagePreview) URL.revokeObjectURL(imagePreview);
    setImagePreview(null);
    setVisualMatchInfo(null);
    setImageError(null);
    setPhashHex('');
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  const handleAnalyze = async () => {
    if (!url) {
      setError('Please enter a target URL or select a preset.');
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
      const data = await evaluateUrlThreat({
        url,
        pageText,
        phashHex: phashHex || null,
        signal: controller.signal,
      });
      setResult(data);
      const isSafeUrl = String(data.verdict || '').toUpperCase() === 'SAFE';
      const urlHistoryConfidence = isSafeUrl
        ? 1.0 - Math.min(Number(data.confidence_score ?? 0.02), 0.49)
        : Number(data.confidence_score ?? 0.95);
      recordScanHistory({
        type: 'URL',
        target: url,
        verdict: data.verdict,
        confidence: urlHistoryConfidence,
      });
    } catch (err) {
      if (axios.isCancel(err) || err?.name === 'CanceledError' || err?.name === 'AbortError') {
        return;
      }
      setError(err.message || 'Failed to connect to backend server on localhost:8000.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      ref={mainScrollCanvasRef}
      className="w-full h-full overflow-y-auto scroll-smooth flex flex-col gap-3.5 relative pr-1.5 thin-scrollbar"
    >
      {/* ── 1. CLEAN SINGLE-ROW URL INPUT BAR (Visual pHash Expandable) ── */}
      <section className="neo-card p-4 flex flex-col gap-3 shrink-0" style={{ borderRadius: '20px' }}>
        <div className="flex items-center justify-between gap-2 flex-wrap">
          <div className="flex items-center gap-2">
            <Globe size={18} className="text-indigo-600" />
            <label style={{ fontSize: '13px', fontWeight: 800, color: '#475569', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
              URL Threat Inspector
            </label>
          </div>

          <div className="flex items-center gap-2 flex-wrap">
            <PresetDropdown
              presets={PRESETS.map((p) => ({ ...p, preview: p.url }))}
              selectedLabel={PRESETS.find((p) => p.url === url)?.label || ''}
              placeholder="Demo Scenarios..."
              accentColor="#6366f1"
              onSelect={handleSelectPreset}
            />

            <button
              type="button"
              onClick={() => setShowVisualTools(prev => !prev)}
              className="neo-btn flex items-center gap-1.5 px-3 py-1.5"
              style={{
                fontSize: '12.5px',
                fontWeight: 700,
                color: (showVisualTools || phashHex || selectedFile) ? '#4f46e5' : '#475569',
                borderRadius: '10px',
              }}
            >
              <FileImage size={14} />
              <span>{(showVisualTools || phashHex || selectedFile) ? 'Hide Screenshot / pHash' : 'Screenshot / pHash'}</span>
              {showVisualTools ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
            </button>

            {(url || phashHex || selectedFile || result) && (
              <button
                onClick={handleResetAll}
                className="flex items-center gap-1 text-slate-500 hover:text-red-500 transition-colors px-2 py-1"
                style={{ fontSize: '12.5px', fontWeight: 600 }}
                title="Reset inputs and results"
              >
                <Trash2 size={13} /> Reset
              </button>
            )}
          </div>
        </div>

        {/* Main URL Input + Analyze Button */}
        <div className="flex items-center gap-3 w-full">
          <div className="flex-1 min-w-0">
            <input
              type="text"
              value={url}
              onChange={e => handleUrlChange(e.target.value)}
              onKeyDown={e => { if (e.key === 'Enter') { e.preventDefault(); handleAnalyze(); } }}
              placeholder="Paste any URL (e.g. https://example.com/login)"
              className="w-full h-12 px-4 focus:outline-none focus:border-indigo-400 focus:ring-2 focus:ring-indigo-500/20 transition-all placeholder:text-slate-400 dark:placeholder:text-slate-500"
              style={{
                background: 'var(--neo-inset-bg, #ffffff)',
                border: '1px solid var(--border, #E2E8F0)',
                boxShadow: 'inset 0 1px 3px rgba(0, 0, 0, 0.12)',
                color: 'var(--neo-text-main, #181c2e)',
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: '13.5px',
                borderRadius: '14px',
              }}
            />
          </div>
          <Button
            color="primary"
            variant="shadow"
            radius="lg"
            size="lg"
            onClick={handleAnalyze}
            isLoading={loading}
            spinner={<Spinner size="sm" color="white" />}
            startContent={!loading ? <Search size={16} /> : undefined}
            className="shrink-0"
          >
            {loading ? 'Analyzing...' : 'Analyze'}
          </Button>
        </div>

        {/* Optional Collapsible Screenshot & pHash Panel */}
        {(showVisualTools || phashHex || selectedFile) && (
          <div className="pt-2.5 grid grid-cols-1 md:grid-cols-2 gap-3" style={{ borderTop: '1px solid rgba(185, 170, 220, 0.3)' }}>
            <div>
              <input type="file" ref={fileInputRef} accept="image/*" onChange={handleFileSelect} className="hidden" />
              {!imagePreview && !uploadingImage && (
                <div
                  onClick={() => fileInputRef.current?.click()}
                  onDragOver={handleDragOver}
                  onDragLeave={handleDragLeave}
                  onDrop={handleDrop}
                  className="neo-inset flex items-center gap-2.5 cursor-pointer p-2"
                  style={{
                    borderRadius: '12px',
                    background: isDragging ? 'rgba(99, 102, 241, 0.08)' : undefined,
                    borderColor: isDragging ? '#6366f1' : undefined,
                  }}
                >
                  <Upload size={14} style={{ color: isDragging ? '#6366f1' : '#8e95ac' }} />
                  <span style={{ fontSize: '11px', fontWeight: 600, color: '#626983' }}>
                    {isDragging ? 'Drop image to compute pHash' : 'Optional: Upload screenshot for visual brand matching'}
                  </span>
                </div>
              )}

              {uploadingImage && (
                <div className="neo-inset flex items-center gap-2 p-2" style={{ borderRadius: '12px' }}>
                  <Loader2 size={14} className="animate-spin" style={{ color: '#6366f1' }} />
                  <span style={{ fontSize: '11px', color: '#626983' }}>Computing 64-bit pHash...</span>
                </div>
              )}

              {imagePreview && !uploadingImage && (
                <div className="neo-inset p-1.5 flex items-center gap-2" style={{ borderRadius: '12px' }}>
                  <img src={imagePreview} alt="Preview" style={{ width: 32, height: 26, objectFit: 'contain', borderRadius: 6 }} />
                  <div className="flex-1 min-w-0">
                    <span className="truncate block text-[10.5px] font-mono text-slate-700">{selectedFile?.name}</span>
                    {visualMatchInfo?.is_impersonation_detected ? (
                      <span className="text-[10px] font-bold text-red-600 flex items-center gap-1">
                        <ShieldAlert size={11} /> Impersonation: {visualMatchInfo.matched_brand}
                      </span>
                    ) : (
                      <span className="text-[10px] text-emerald-600 flex items-center gap-1">
                        <CheckCircle2 size={11} /> pHash extracted
                      </span>
                    )}
                  </div>
                  <button onClick={handleClearImage} className="text-slate-400 hover:text-red-500 p-1" title="Remove image">
                    <Trash2 size={12} />
                  </button>
                </div>
              )}
              {imageError && <p className="text-[10px] text-red-600 mt-1">{imageError}</p>}
            </div>

            <div className="flex items-center gap-2">
              <span style={{ fontSize: '10px', fontWeight: 800, color: '#626983', textTransform: 'uppercase', whiteSpace: 'nowrap' }}>
                pHash Hex:
              </span>
              <div className="flex-1">
                <input
                  type="text"
                  value={phashHex}
                  onChange={e => setPhashHex(e.target.value)}
                  placeholder="Optional 16-char pHash (e.g. 8f0f0f0f0f0f0f0f)"
                  className="w-full h-9 px-2.5 text-xs focus:outline-none focus:border-indigo-400"
                  style={{
                    background: 'var(--neo-inset-bg, #ffffff)',
                    border: '1px solid var(--border, #E2E8F0)',
                    fontSize: '11px',
                    color: '#6366f1',
                    fontFamily: "'JetBrains Mono', monospace",
                    borderRadius: '10px',
                  }}
                />
              </div>
            </div>
          </div>
        )}
      </section>

      {error && (
        <div className="neo-inset p-2.5 shrink-0" style={{ background: 'rgba(220, 38, 38, 0.08)', borderColor: 'rgba(220, 38, 38, 0.3)', borderRadius: '12px' }}>
          <p style={{ fontSize: '11px', color: '#dc2626', fontWeight: 700 }}>{error}</p>
        </div>
      )}

      {/* ── 2. OUTPUT SECTION ── */}
      <section ref={outputSectionRef} className="w-full scroll-mt-4">
        {loading ? (
          <div className="flex flex-col gap-3">
            <div className="neo-card p-5 flex flex-col gap-3" style={{ borderRadius: '20px' }}>
              <div className="flex items-center justify-between">
                <Skeleton className="w-40 h-9" radius="md" />
                <Skeleton className="w-24 h-9" radius="md" />
              </div>
              <Skeleton className="w-3/4 h-4" radius="sm" />
            </div>
            <div className="neo-card p-5 flex flex-col gap-2.5" style={{ borderRadius: '20px', borderLeft: '5px solid #7c3aed' }}>
              <Skeleton className="w-48 h-5" radius="sm" />
              <Skeleton className="w-full h-3.5" radius="sm" />
              <Skeleton className="w-5/6 h-3.5" radius="sm" />
            </div>
          </div>
        ) : result ? (
          <div ref={reportRef} className="flex flex-col gap-3.5">
            <ThreatVerdictCard result={result} />
            <GroqExplanationCard explanation={result.explanation} />
          </div>
        ) : (
          <ReadyPanel onNavigate={onNavigate} />
        )}
      </section>
    </div>
  );
}

function ReadyPanel({ onNavigate }) {
  const [probeHost, setProbeHost] = useState('');
  const [probeLoading, setProbeLoading] = useState(false);
  const [probeResult, setProbeResult] = useState(null);
  const [probeError, setProbeError] = useState(null);

  const handleQuickProbe = async (hostOverride) => {
    const raw = (typeof hostOverride === 'string' ? hostOverride : probeHost).trim();
    if (!raw) return;
    if (typeof hostOverride === 'string') setProbeHost(hostOverride);

    const cleanHost = raw.replace(/^https?:\/\//i, '').split('/')[0].split(':')[0].trim();
    if (!cleanHost) return;

    setProbeLoading(true);
    setProbeError(null);
    try {
      const [ageRes, sslRes] = await Promise.all([
        axios.get(`http://localhost:8000/api/check-domain-age`, { params: { domain: cleanHost } }),
        axios.get(`http://localhost:8000/api/check-ssl-cert`, { params: { url: `https://${cleanHost}` } }),
      ]);
      setProbeResult({
        domain: cleanHost,
        age: ageRes.data,
        ssl: sslRes.data,
      });
    } catch {
      setProbeError('Could not inspect domain right now. Verify backend is running.');
    } finally {
      setProbeLoading(false);
    }
  };

  const checks = [
    {
      title: 'ML Phishing Ensemble',
      desc: 'Random Forest + XGBoost trained on 12,000 real URLs evaluates lexical structure, entropy, and hosting signals.',
      accent: '#6366f1',
    },
    {
      title: 'Domain Age & SSL/TLS',
      desc: 'Verifies domain registration age (NRD detection) and live SSL certificate validity and issuer trust.',
      accent: '#059669',
    },
    {
      title: 'Global Threat Feeds',
      desc: 'Queries VirusTotal v3, Google Safe Browsing, and PhishTank concurrently for known malicious infrastructure.',
      accent: '#d97706',
    },
    {
      title: 'Visual Brand pHash',
      desc: 'Optional 64-bit perceptual hashing matches screenshots against 37 real brand logo signatures.',
      accent: '#7c3aed',
    },
  ];

  const stats = [
    { label: 'URL Model Accuracy', value: '98.25%', sub: '12,000 real URLs', color: '#6366f1' },
    { label: 'Email Model Accuracy', value: '94.38%', sub: '5,603 real emails', color: '#7c3aed' },
    { label: 'Live Telemetry & History', value: 'View Logs', sub: 'Benchmarks & scans', color: '#d97706', tab: 'telemetry' },
  ];

  return (
    <div className="flex flex-col gap-4 pb-2">
      {/* Core Engine Overview Card */}
      <div className="neo-card p-6 flex flex-col gap-5" style={{ borderRadius: '20px' }}>
        <div className="flex items-center justify-between gap-4 pb-3.5" style={{ borderBottom: '1px solid rgba(185, 170, 220, 0.35)' }}>
          <div className="flex items-center gap-3">
            <div
              className="neo-card-sm flex items-center justify-center shrink-0"
              style={{ width: 44, height: 44, borderRadius: '14px', color: '#6366f1', background: 'rgba(99, 102, 241, 0.1)' }}
            >
              <ShieldCheck size={22} />
            </div>
            <div>
              <h3 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '17px', color: 'var(--neo-text-main, #181c2e)', lineHeight: 1.2 }}>
                Ready to Inspect URL
              </h3>
              <p style={{ fontSize: '13.5px', color: 'var(--neo-text-muted, #626983)', marginTop: 3 }}>
                Paste any URL above or pick a scenario from <strong>Demo Scenarios</strong> to run multi-signal phishing detection.
              </p>
            </div>
          </div>
          <span className="neo-badge px-3.5 py-1.5 text-[12px] font-bold text-emerald-700 shrink-0" style={{ background: 'rgba(16, 185, 129, 0.1)', borderRadius: '999px' }}>
            Engines Active
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {checks.map((c) => (
            <div
              key={c.title}
              className="neo-inset p-4 flex flex-col gap-1.5"
              style={{ background: `${c.accent}08`, borderColor: `${c.accent}25`, borderRadius: '14px' }}
            >
              <h4 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '14.5px', color: 'var(--neo-text-main, #181c2e)' }}>
                {c.title}
              </h4>
              <p style={{ fontSize: '13px', color: 'var(--neo-text-muted, #475569)', lineHeight: 1.6 }}>
                {c.desc}
              </p>
            </div>
          ))}
        </div>
      </div>

      {/* Interactive Instant Domain Age & SSL/TLS Probe */}
      <div className="neo-card p-5 flex flex-col gap-3.5" style={{ borderRadius: '20px' }}>
        <div className="flex items-center justify-between gap-2 flex-wrap">
          <div className="flex items-center gap-2">
            <Lock size={16} style={{ color: '#059669' }} />
            <h4 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '15px', color: 'var(--neo-text-main, #181c2e)' }}>
              Quick Domain Age &amp; SSL Check
            </h4>
          </div>
          <span style={{ fontSize: '12px', color: 'var(--neo-text-muted, #626983)', fontWeight: 500 }}>
            Lightweight WHOIS age &amp; TLS certificate lookup
          </span>
        </div>

        <div className="flex items-center gap-2.5 flex-wrap sm:flex-nowrap">
          <input
            type="text"
            value={probeHost}
            onChange={(e) => setProbeHost(e.target.value)}
            onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); handleQuickProbe(); } }}
            placeholder="Enter a domain to verify (e.g. render.com or paypal.com)"
            className="flex-1 min-w-[200px] h-10 px-3.5 focus:outline-none focus:border-emerald-400 focus:ring-2 focus:ring-emerald-500/20 transition-all"
            style={{
              background: 'var(--neo-inset-bg, #ffffff)',
              border: '1px solid var(--border, #E2E8F0)',
              color: 'var(--neo-text-main, #181c2e)',
              fontFamily: "'JetBrains Mono', monospace",
              fontSize: '13px',
              borderRadius: '12px',
            }}
          />
          <button
            type="button"
            onClick={() => handleQuickProbe()}
            disabled={probeLoading || !probeHost.trim()}
            className="neo-btn flex items-center gap-1.5 px-4 h-10 shrink-0 cursor-pointer disabled:opacity-50"
            style={{ fontSize: '12.5px', fontWeight: 700, color: '#059669', borderRadius: '12px' }}
          >
            {probeLoading ? <Loader2 size={14} className="animate-spin" /> : <Search size={14} />}
            <span>{probeLoading ? 'Checking...' : 'Check Domain'}</span>
          </button>
        </div>

        {probeError && (
          <p style={{ fontSize: '12px', color: '#dc2626', fontWeight: 600 }}>{probeError}</p>
        )}

        {probeResult && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
            <div className="neo-inset p-3.5 flex items-start gap-2.5" style={{ borderRadius: '14px' }}>
              <Clock size={16} className="text-indigo-500 shrink-0 mt-0.5" />
              <div className="min-w-0 flex-1">
                <div className="flex items-center justify-between gap-2">
                  <span style={{ fontSize: '12.5px', fontWeight: 800, color: 'var(--neo-text-main, #181c2e)' }}>
                    Domain Age ({probeResult.domain})
                  </span>
                  <span
                    className="px-2 py-0.5 rounded-full text-[10px] font-extrabold uppercase"
                    style={{
                      color: probeResult.age?.risk_level === 'SAFE' ? '#059669' : '#d97706',
                      background: probeResult.age?.risk_level === 'SAFE' ? 'rgba(5, 150, 105, 0.14)' : 'rgba(217, 119, 6, 0.14)',
                    }}
                  >
                    {probeResult.age?.age_formatted || probeResult.age?.risk_level || 'Checked'}
                  </span>
                </div>
                <p style={{ fontSize: '12px', color: 'var(--neo-text-muted, #626983)', marginTop: 4, lineHeight: 1.5 }}>
                  {probeResult.age?.summary}
                </p>
              </div>
            </div>

            <div className="neo-inset p-3.5 flex items-start gap-2.5" style={{ borderRadius: '14px' }}>
              <Lock size={16} className="text-emerald-600 shrink-0 mt-0.5" />
              <div className="min-w-0 flex-1">
                <div className="flex items-center justify-between gap-2">
                  <span style={{ fontSize: '12.5px', fontWeight: 800, color: 'var(--neo-text-main, #181c2e)' }}>
                    SSL / TLS Certificate
                  </span>
                  <span
                    className="px-2 py-0.5 rounded-full text-[10px] font-extrabold uppercase"
                    style={{
                      color: probeResult.ssl?.has_ssl ? '#059669' : '#dc2626',
                      background: probeResult.ssl?.has_ssl ? 'rgba(5, 150, 105, 0.14)' : 'rgba(220, 38, 38, 0.14)',
                    }}
                  >
                    {probeResult.ssl?.has_ssl ? (probeResult.ssl?.cert_age_formatted || 'Valid SSL') : 'No SSL'}
                  </span>
                </div>
                <p style={{ fontSize: '12px', color: 'var(--neo-text-muted, #626983)', marginTop: 4, lineHeight: 1.5 }}>
                  {probeResult.ssl?.issuer_organization
                    ? `Issuer: ${probeResult.ssl.issuer_organization}${probeResult.ssl?.days_until_expiry != null ? ` · ${probeResult.ssl.days_until_expiry}d left` : ''}`
                    : probeResult.ssl?.summary}
                </p>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Bottom Coverage & Navigation Strip */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        {stats.map((s) => (
          <div
            key={s.label}
            onClick={s.tab && onNavigate ? () => onNavigate(s.tab) : undefined}
            className={`neo-card p-4 flex flex-col gap-1 ${s.tab ? 'cursor-pointer hover:-translate-y-0.5 transition-transform' : ''}`}
            style={{ borderRadius: '16px' }}
          >
            <span style={{ fontSize: '11.5px', fontWeight: 700, color: 'var(--neo-text-muted, #626983)', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
              {s.label}
            </span>
            <div className="flex items-center justify-between gap-2 mt-0.5">
              <span style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 900, fontSize: '18px', color: s.color }}>
                {s.value}
              </span>
              {s.tab && <ArrowRight size={15} style={{ color: s.color }} />}
            </div>
            <span style={{ fontSize: '12px', color: 'var(--neo-text-muted, #64748b)' }}>
              {s.sub}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
