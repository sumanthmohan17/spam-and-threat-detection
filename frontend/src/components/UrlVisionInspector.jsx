import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Globe,
  Upload,
  Sparkles,
  Search,
  FileImage,
  ShieldAlert,
  ShieldCheck,
  Loader2,
  Trash2,
  Cpu,
  ArrowRight,
  CheckCircle2,
  X,
} from 'lucide-react';
import axios from 'axios';
import ThreatVerdictCard from './ThreatVerdictCard';
import GroqExplanationCard from './GroqExplanationCard';
import { Button, Card, CardBody, Skeleton, Spinner } from './heroui';
import { evaluateUrlThreat, computePhashFromFile } from '../services/api';

const PRESETS = [
  { label: 'PayPal (Raw IP)',     url: 'http://192.168.1.50/paypal-verify/login.php',       pageText: 'Urgent: Verify your PayPal account password immediately.',             phash: '8f0f0f0f0f0f0f0f', tag: 'Phish',      tagColor: '#dc2626' },
  { label: 'Allegro (PhishTank)', url: 'https://allegro-platnosc.pl/login',                 pageText: 'Pilne: Zaloguj sie aby zrealizowac platnosc Allegro.',                 phash: '',                 tag: 'PhishTank',  tagColor: '#ea580c' },
  { label: 'Apple Typosquat',    url: 'http://app1e-id-verification-account.xyz/login',     pageText: 'Security Alert: Apple ID locked due to unauthorized login.',             phash: 'aaaa5555aaaa5555', tag: 'Typosquat',  tagColor: '#7c3aed' },
  { label: 'Amazon .click',      url: 'https://amazon.com.billing-update.click/checkout',   pageText: 'Urgent: Amazon Prime payment method update required.',                  phash: '00ff00ff00ff00ff', tag: 'Deceptive',  tagColor: '#d97706' },
  { label: 'Microsoft Harvest',  url: 'https://login-microsoft365-verify.auth-update.com',  pageText: 'Action Required: Your Outlook mailbox is expiring.',                    phash: 'a5a5a5a55a5a5a5a', tag: 'Harvest',    tagColor: '#2563eb' },
  { label: 'Chase Bank Spoof',   url: 'http://chase-bank-security-verify.top/signin',       pageText: 'Verify your Chase banking credentials to unlock card.',                  phash: 'cc33cc33cc33cc33', tag: 'Bank Phish', tagColor: '#dc2626' },
  { label: 'GitHub (Clean)',     url: 'https://github.com/torvalds/linux',                  pageText: 'Linux kernel source tree repository.',                                  phash: '',                 tag: 'Legitimate', tagColor: '#059669' },
];

export default function UrlVisionInspector() {
  const [url, setUrl] = useState('');
  const [pageText, setPageText] = useState('');
  const [phashHex, setPhashHex] = useState('');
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
      className="w-full h-full overflow-y-auto scroll-smooth flex flex-col gap-4 relative pr-1.5 thin-scrollbar"
    >
      {/* ── 1. UPPER MAIN WORKSPACE: Parallel Side-by-Side Input Grid ── */}
      <motion.section
        layout
        transition={{ type: 'spring', stiffness: 200, damping: 25 }}
        className="shrink-0 grid grid-cols-1 lg:grid-cols-2 gap-4 items-stretch"
      >
        {/* Left Half: Target Website URL Input & HeroUI Button with Dynamic Loading State */}
        <motion.div
          layout
          transition={{ type: 'spring', stiffness: 200, damping: 25 }}
          className="neo-card p-4 flex flex-col justify-between h-full"
          style={{ borderRadius: '20px' }}
        >
          <div>
            <div className="flex items-center justify-between mb-2.5">
              <div className="flex items-center gap-2">
                <Globe size={16} className="text-indigo-600" />
                <label style={{ fontSize: '11px', fontWeight: 800, color: '#626983', textTransform: 'uppercase', letterSpacing: '0.07em' }}>
                  Target Website URL
                </label>
              </div>
              <div className="flex items-center gap-2">
                {url && (
                  <button
                    onClick={() => setUrl('')}
                    className="text-xs flex items-center gap-1 text-slate-400 hover:text-red-500 transition-colors"
                    style={{ fontSize: '10.5px', fontWeight: 600 }}
                    title="Clear URL input"
                  >
                    <X size={11} /> Clear
                  </button>
                )}
                {(url || phashHex || selectedFile || result) && (
                  <button
                    onClick={handleResetAll}
                    className="text-xs flex items-center gap-1 text-slate-400 hover:text-red-500 transition-colors"
                    style={{ fontSize: '10.5px', fontWeight: 600 }}
                    title="Reset all inputs, presets, and scans"
                  >
                    <Trash2 size={11} /> Reset All
                  </button>
                )}
              </div>
            </div>

            {/* URL Input Box & Dynamic HeroUI Analyze Button */}
            <div className="flex items-center gap-3 w-full mt-1">
              <input
                type="text"
                value={url}
                onChange={e => handleUrlChange(e.target.value)}
                onKeyDown={e => { if (e.key === 'Enter') { e.preventDefault(); handleAnalyze(); } }}
                placeholder="https://example.com/verify-account.php"
                className="flex-1 min-w-0 h-11 px-3.5 text-xs focus:outline-none focus:border-indigo-400 focus:ring-2 focus:ring-indigo-500/20 transition-all placeholder:text-slate-400 dark:placeholder:text-slate-500"
                style={{
                  background: 'var(--neo-inset-bg, #ffffff)',
                  border: '1px solid var(--border, #E2E8F0)',
                  boxShadow: 'inset 0 1px 3px rgba(0, 0, 0, 0.12)',
                  color: 'var(--neo-text-main, #181c2e)',
                  fontFamily: "'JetBrains Mono', monospace",
                  fontSize: '12px',
                  borderRadius: '14px',
                }}
              />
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
          </div>

          <div className="pt-2 text-[10.5px] text-slate-400 flex items-center justify-between">
            <span>Direct HTTP/HTTPS lexical &amp; entropy extraction</span>
            <span className="font-mono text-[9.5px] text-indigo-500">RFC 3986 Standard</span>
          </div>
        </motion.div>

        {/* Right Half: Visual Brand pHash Matcher */}
        <motion.div
          layout
          transition={{ type: 'spring', stiffness: 200, damping: 25 }}
          className="neo-card p-4 flex flex-col justify-between h-full gap-2.5"
          style={{ borderRadius: '20px' }}
        >
          <div>
            <div className="flex items-center justify-between pb-1">
              <div>
                <label style={{ fontSize: '11px', fontWeight: 800, color: '#626983', textTransform: 'uppercase', letterSpacing: '0.07em', display: 'block' }}>
                  Visual Brand pHash Matcher
                </label>
                <p style={{ fontSize: '10px', color: '#8e95ac', marginTop: 1 }}>Screenshot perceptual hash brand matcher</p>
              </div>
              <span className="neo-badge px-2.5 py-0.5" style={{ fontSize: '10px', color: '#6366f1', fontWeight: 800, borderRadius: '999px' }}>
                64-Bit Hamming
              </span>
            </div>

            <input type="file" ref={fileInputRef} accept="image/*" onChange={handleFileSelect} className="hidden" />

            {!imagePreview && !uploadingImage && (
              <div
                onClick={() => fileInputRef.current?.click()}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
                className="neo-inset flex items-center gap-3 cursor-pointer p-2.5"
                style={{
                  borderRadius: '13px',
                  transition: 'all 0.18s ease',
                  background: isDragging ? 'rgba(99, 102, 241, 0.08)' : undefined,
                  borderColor: isDragging ? '#6366f1' : undefined,
                }}
              >
                <div
                  className="flex items-center justify-center shrink-0 neo-card-xs"
                  style={{ width: 34, height: 34, borderRadius: '10px', color: isDragging ? '#6366f1' : '#8e95ac' }}
                >
                  <Upload size={16} />
                </div>
                <div>
                  <span style={{ fontSize: '11px', fontWeight: 700, color: isDragging ? '#6366f1' : '#2e334a', display: 'block' }}>
                    {isDragging ? 'Drop to compute pHash' : 'Drop screenshot or click to browse'}
                  </span>
                  <span style={{ fontSize: '9.5px', color: '#8e95ac', display: 'block' }}>
                    PNG · JPG · WEBP · Auto-matching against 5 Brand Signatures
                  </span>
                </div>
              </div>
            )}

            {uploadingImage && (
              <div className="neo-inset flex items-center justify-center gap-2 py-2.5" style={{ borderRadius: '13px' }}>
                <Loader2 size={15} className="animate-spin" style={{ color: '#6366f1' }} />
                <span style={{ fontSize: '11px', color: '#626983', fontFamily: "'JetBrains Mono', monospace" }}>
                  Computing 64-bit DCT pHash…
                </span>
              </div>
            )}

            {imagePreview && !uploadingImage && (
              <div className="neo-inset p-2 flex items-center gap-2.5" style={{ borderRadius: '13px' }}>
                <div style={{ width: 38, height: 30, borderRadius: '8px', overflow: 'hidden', flexShrink: 0, background: '#ede8f5' }}>
                  <img src={imagePreview} alt="Preview" style={{ width: '100%', height: '100%', objectFit: 'contain' }} />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-1.5 mb-0.5">
                    <FileImage size={11} style={{ color: '#6366f1' }} />
                    <span style={{ fontSize: '10.5px', color: '#181c2e', fontFamily: "'JetBrains Mono', monospace" }} className="truncate">
                      {selectedFile?.name}
                    </span>
                  </div>
                  {visualMatchInfo?.is_impersonation_detected ? (
                    <div className="flex items-center gap-1">
                      <ShieldAlert size={11} style={{ color: '#dc2626' }} />
                      <span style={{ fontSize: '10px', fontWeight: 800, color: '#dc2626' }}>
                        Impersonation: {visualMatchInfo.matched_brand}
                      </span>
                    </div>
                  ) : visualMatchInfo?.closest_brand ? (
                    <div className="flex items-center gap-1">
                      <ShieldCheck size={11} style={{ color: '#059669' }} />
                      <span style={{ fontSize: '10px', color: '#059669', fontWeight: 600 }}>
                        Closest: {visualMatchInfo.closest_brand} (Dist {visualMatchInfo.hamming_distance})
                      </span>
                    </div>
                  ) : (
                    <div className="flex items-center gap-1">
                      <CheckCircle2 size={11} style={{ color: '#059669' }} />
                      <span style={{ fontSize: '10px', color: '#059669' }}>pHash extracted successfully</span>
                    </div>
                  )}
                </div>
                <button
                  onClick={handleClearImage}
                  className="neo-btn flex items-center justify-center shrink-0"
                  style={{ width: 26, height: 26, borderRadius: '7px', color: '#dc2626' }}
                  title="Remove image"
                >
                  <Trash2 size={12} />
                </button>
              </div>
            )}

            {imageError && (
              <div className="neo-inset p-1.5 mt-1" style={{ background: 'rgba(220, 38, 38, 0.06)', borderRadius: '9px' }}>
                <p style={{ fontSize: '10px', color: '#dc2626' }}>{imageError}</p>
              </div>
            )}
          </div>

          {/* pHash Hex Input Row */}
          <div className="flex items-center gap-2 pt-0.5">
            <span style={{ fontSize: '9.5px', fontWeight: 800, color: '#626983', textTransform: 'uppercase', letterSpacing: '0.07em', whiteSpace: 'nowrap', flexShrink: 0 }}>
              pHash Hex:
            </span>
            <div className="flex-1 flex items-center relative">
              <input
                type="text"
                value={phashHex}
                onChange={e => setPhashHex(e.target.value)}
                placeholder="e.g. 8f0f0f0f0f0f0f0f"
                className="w-full h-8 px-2.5 text-xs focus:outline-none focus:border-indigo-400 focus:ring-1 focus:ring-indigo-500/20 transition-all placeholder:text-slate-400 dark:placeholder:text-slate-500"
                style={{
                  background: 'var(--neo-inset-bg, #ffffff)',
                  border: '1px solid var(--border, #E2E8F0)',
                  boxShadow: 'inset 0 1px 2px rgba(0, 0, 0, 0.12)',
                  fontSize: '11px',
                  color: '#818cf8',
                  fontFamily: "'JetBrains Mono', monospace",
                  fontWeight: 700,
                  borderRadius: '10px',
                  paddingRight: phashHex ? '26px' : undefined,
                }}
              />
              {phashHex && (
                <button
                  onClick={() => {
                    setPhashHex('');
                    setVisualMatchInfo(null);
                  }}
                  className="absolute right-2 text-slate-400 hover:text-red-500 transition-colors"
                  title="Clear pHash"
                >
                  <X size={12} />
                </button>
              )}
            </div>
          </div>
        </motion.div>
      </motion.section>

      {error && (
        <div className="neo-inset p-2.5 shrink-0" style={{ background: 'rgba(220, 38, 38, 0.08)', borderColor: 'rgba(220, 38, 38, 0.3)', borderRadius: '12px' }}>
          <p style={{ fontSize: '11px', color: '#dc2626', fontWeight: 700 }}>{error}</p>
        </div>
      )}

      {/* ── 2. HORIZONTAL PRESET GRID: HeroUI Card Layouts (3 Presets Per Row) ── */}
      <motion.section
        layout
        transition={{ type: 'spring', stiffness: 200, damping: 25 }}
        className="neo-card p-4 shrink-0 flex flex-col gap-3"
        style={{ borderRadius: '20px' }}
      >
        {/* Presets Header */}
        <div className="flex items-center justify-between pb-2 border-b border-slate-200/70 shrink-0">
          <div className="flex items-center gap-2">
            <Sparkles size={16} className="text-indigo-600" />
            <div>
              <h3 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '13.5px', color: '#181c2e', lineHeight: 1.1 }}>
                Test Scenarios &amp; Preset Signatures
              </h3>
              <p style={{ fontSize: '10px', color: '#8e95ac', marginTop: 1 }}>
                Select a scenario to populate target URL, visual pHash, and simulated form signals
              </p>
            </div>
          </div>
          <span className="neo-badge px-2.5 py-0.5 text-[10px] font-bold text-indigo-600">
            {PRESETS.length} Scenarios
          </span>
        </div>

        {/* HeroUI Card Grid: Exactly 3 Presets Per Row with Fluid Layout Projection */}
        <motion.div
          layout
          transition={{ type: 'spring', stiffness: 200, damping: 25 }}
          className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 pt-1"
        >
          {PRESETS.map((p) => {
            const isSelected = url === p.url;
            return (
              <motion.div
                key={p.url}
                layout
                transition={{ type: 'spring', stiffness: 200, damping: 25 }}
                className="h-full"
              >
                <Card
                  isPressable
                  isHoverable
                  variant="bordered"
                  radius="lg"
                  isSelected={isSelected}
                  onPress={() => handleSelectPreset(p)}
                  className="hover:-translate-y-1 transition-transform duration-200 h-full flex flex-col justify-between group"
                  style={{
                    minHeight: '74px',
                  }}
                >
                  <CardBody className="p-3 flex flex-col justify-between h-full gap-2">
                    <div className="flex items-center justify-between gap-1.5">
                      <span
                        style={{
                          fontFamily: "'Nunito', sans-serif",
                          fontWeight: 800,
                          fontSize: '12px',
                          color: isSelected ? '#4f46e5' : '#181c2e',
                        }}
                      >
                        {p.label}
                      </span>
                      <span
                        className="text-[9px] font-extrabold px-1.5 py-0.5 rounded-md uppercase tracking-wider shrink-0 transition-transform duration-200 group-hover:translate-x-0.5"
                        style={{
                          background: `${p.tagColor}15`,
                          color: p.tagColor,
                          border: `1px solid ${p.tagColor}30`,
                        }}
                      >
                        {p.tag}
                      </span>
                    </div>
                    <div className="font-mono text-[10.5px] text-slate-500 truncate w-full" title={p.url}>
                      {p.url}
                    </div>
                  </CardBody>
                </Card>
              </motion.div>
            );
          })}
        </motion.div>
      </motion.section>

      {/* ── 3. OUTPUT SECTION: Dynamic HeroUI Loading Overlays & Staggered Animations ── */}
      <motion.section
        ref={outputSectionRef}
        layout
        transition={{ type: 'spring', stiffness: 200, damping: 25 }}
        className="w-full scroll-mt-4"
        style={{ scrollMarginTop: '16px' }}
      >
        <AnimatePresence mode="wait">
          {loading ? (
            <motion.div
              key="loading-skeleton-overlay"
              layout
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ type: 'spring', stiffness: 200, damping: 25 }}
              className="flex flex-col gap-4"
            >
              {/* Simulated Threat Verdict Card Overlay */}
              <div className="neo-card p-5 flex flex-col gap-4" style={{ borderRadius: '20px' }}>
                {/* Header Row Simulation: Verdict, Confidence Score & Target Brand */}
                <div className="flex items-center justify-between pb-3.5 border-b border-slate-200/60">
                  <div className="flex items-center gap-3">
                    <Skeleton className="w-44 h-10" radius="md" />
                    <Skeleton className="w-24 h-10" radius="md" />
                    <Skeleton className="w-32 h-6" radius="full" />
                  </div>
                  <Skeleton className="w-28 h-8" radius="full" />
                </div>

                {/* Target URL Line Simulation */}
                <div className="flex items-center gap-2">
                  <Skeleton className="w-16 h-4" radius="sm" />
                  <Skeleton className="w-96 h-5" radius="sm" />
                </div>

                {/* 4-Column Telemetry Metrics Grid Simulation with Stable Keys */}
                <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                  {[
                    'Domain Age',
                    'SSL Certificate',
                    'PhishTank DB',
                    'Heuristic Urgency',
                  ].map((label) => (
                    <div
                      key={label}
                      className="neo-inset p-3 flex flex-col justify-between gap-2.5"
                      style={{ minHeight: 92, borderRadius: '13px' }}
                    >
                      <Skeleton className="w-20 h-3" radius="sm" />
                      <Skeleton className="w-28 h-6" radius="md" />
                      <Skeleton className="w-32 h-2.5" radius="sm" />
                    </div>
                  ))}
                </div>

                {/* Threat Intel Vendor Status Banner Simulation */}
                <div className="neo-inset p-3 flex items-center justify-between" style={{ borderRadius: '13px' }}>
                  <div className="flex items-center gap-2">
                    <Skeleton className="w-36 h-4" radius="sm" />
                    <Skeleton className="w-48 h-4" radius="sm" />
                  </div>
                  <Skeleton className="w-28 h-6" radius="full" />
                </div>
              </div>

              {/* Simulated Groq AI Explanation Card Overlay */}
              <div
                className="neo-card p-5 flex flex-col gap-3.5"
                style={{
                  borderRadius: '20px',
                  borderLeft: '5px solid #7c3aed',
                }}
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2.5">
                    <Skeleton className="w-8 h-8" radius="sm" />
                    <Skeleton className="w-52 h-5" radius="sm" />
                  </div>
                  <Skeleton className="w-28 h-7" radius="full" />
                </div>
                <div className="flex flex-col gap-2 pt-1">
                  <Skeleton className="w-full h-3.5" radius="sm" />
                  <Skeleton className="w-11/12 h-3.5" radius="sm" />
                  <Skeleton className="w-4/5 h-3.5" radius="sm" />
                </div>
                <div className="flex items-center gap-2 pt-1">
                  <Skeleton className="w-24 h-6" radius="md" />
                  <Skeleton className="w-24 h-6" radius="md" />
                  <Skeleton className="w-28 h-6" radius="md" />
                </div>
              </div>
            </motion.div>
          ) : result ? (
            <motion.div
              key={result.url || 'analysis-result'}
              layout
              ref={reportRef}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ type: 'spring', stiffness: 200, damping: 25 }}
              className="flex flex-col gap-4"
            >
              <ThreatVerdictCard result={result} />
              <GroqExplanationCard explanation={result.explanation} />
            </motion.div>
          ) : (
            <motion.div
              key="ready-state"
              layout
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ type: 'spring', stiffness: 200, damping: 25 }}
            >
              <ReadyPanel />
            </motion.div>
          )}
        </AnimatePresence>
      </motion.section>
    </div>
  );
}

function ReadyPanel() {
  const pillars = [
    {
      label: 'Signal 1 · Structural',
      title: 'Lexical & Entropy Analysis',
      desc: 'Calculates Shannon entropy, IP-host routing, subdomain depth nesting, URL length heuristics, and non-HTTPS protocol risks.',
      accent: '#6366f1',
    },
    {
      label: 'Signal 2 · Visual',
      title: 'Visual Brand pHash Vault',
      desc: '64-bit DCT perceptual hashing compares screenshot visuals against PayPal, Apple, Amazon, Microsoft, and Chase signatures.',
      accent: '#d97706',
    },
    {
      label: 'Signal 3 · AI Reasoning',
      title: 'Groq LLM Synthesis',
      desc: 'Llama-3.3-70b synthesizes multi-modal telemetry into an executive threat briefing and tactical defense blueprint.',
      accent: '#7c3aed',
    },
  ];

  return (
    <motion.div
      layout
      transition={{ type: 'spring', stiffness: 200, damping: 25 }}
      className="neo-card p-5 flex flex-col justify-between"
      style={{ borderRadius: '20px' }}
    >
      <div>
        {/* Status Header with Organic Multi-layered Hardware Pulse */}
        <div className="flex items-center justify-between pb-3.5 mb-4" style={{ borderBottom: '1px solid rgba(185, 170, 220, 0.35)' }}>
          <div className="flex items-center gap-3">
            <div
              className="neo-card-sm flex items-center justify-center shrink-0"
              style={{ width: 44, height: 44, borderRadius: '14px', color: '#6366f1', background: 'rgba(99, 102, 241, 0.1)' }}
            >
              <Cpu size={22} />
            </div>
            <div>
              <h3 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '15.5px', color: '#181c2e', lineHeight: 1.15 }}>
                Multi-Signal Threat Intelligence Engine
              </h3>
              <p style={{ fontSize: '11px', color: '#626983', marginTop: 3, fontWeight: 500 }}>
                Random Forest + XGBoost Ensemble · Visual pHash · VirusTotal v3 · Google Safe Browsing
              </p>
            </div>
          </div>

          {/* Modern Organic Hardware Pulse Badge */}
          <div
            className="flex items-center gap-2 px-3 py-1.5"
            style={{
              fontSize: '11px',
              color: '#065f46',
              fontWeight: 800,
              borderRadius: '9999px',
              background: 'rgba(16, 185, 129, 0.09)',
              border: '1px solid rgba(16, 185, 129, 0.28)',
              boxShadow: '0 2px 6px rgba(16, 185, 129, 0.08)',
            }}
          >
            <span className="relative flex h-2.5 w-2.5 items-center justify-center shrink-0">
              <span
                className="absolute inline-flex h-full w-full rounded-full animate-hardware-pulse"
                style={{ background: '#10B981' }}
              />
              <span
                className="relative inline-flex rounded-full h-2 w-2"
                style={{
                  background: '#10B981',
                  boxShadow: '0 0 6px #10B981',
                }}
              />
            </span>
            <span>Engines Active</span>
          </div>
        </div>

        {/* 3-Pillar Cards with Stable Keys and Fluid Layout Projection */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3.5 mb-4">
          {pillars.map((p) => (
            <motion.div
              key={p.title}
              layout
              transition={{ type: 'spring', stiffness: 200, damping: 25 }}
              className="neo-inset p-3.5 flex flex-col justify-between"
              style={{
                background: `${p.accent}0a`,
                borderColor: `${p.accent}25`,
                borderRadius: '14px',
                minHeight: 125,
              }}
            >
              <div>
                <span
                  style={{
                    fontSize: '9.5px',
                    fontWeight: 800,
                    color: p.accent,
                    textTransform: 'uppercase',
                    letterSpacing: '0.06em',
                    display: 'block',
                    marginBottom: 4,
                  }}
                >
                  {p.label}
                </span>
                <p style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '13px', color: '#181c2e', marginBottom: 5, lineHeight: 1.25 }}>
                  {p.title}
                </p>
              </div>
              <p style={{ fontSize: '11px', color: '#334155', fontWeight: 500, lineHeight: 1.55 }}>
                {p.desc}
              </p>
            </motion.div>
          ))}
        </div>

        {/* Threat Intel Integrations Banner */}
        <div className="neo-inset p-3.5" style={{ background: '#f4eefa', borderRadius: '14px' }}>
          <div className="flex items-center justify-between mb-2">
            <span style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '12.5px', color: '#181c2e' }}>
              VirusTotal v3 &amp; Google Safe Browsing Threat Feed Connectors
            </span>
            <span style={{ fontSize: '10.5px', fontFamily: "'JetBrains Mono', monospace", color: '#059669', fontWeight: 800 }}>
              70+ Security Vendors Connected
            </span>
          </div>
          <p style={{ fontSize: '11px', color: '#626983', lineHeight: 1.6 }}>
            Every target URL is checked against live threat telemetry, ASN reputation records, and domain blacklists concurrently with offline machine learning classifiers for maximum detection precision.
          </p>
        </div>
      </div>

      {/* Bottom Guidance Prompt */}
      <div className="flex items-center justify-between pt-3.5 mt-4" style={{ borderTop: '1px solid rgba(185, 170, 220, 0.35)' }}>
        <div className="flex items-center gap-2" style={{ fontSize: '11.5px', color: '#626983', fontWeight: 600 }}>
          <span className="relative flex h-2.5 w-2.5 items-center justify-center shrink-0">
            <span
              className="absolute inline-flex h-full w-full rounded-full animate-hardware-pulse"
              style={{ background: '#6366f1' }}
            />
            <span
              className="relative inline-flex rounded-full h-2 w-2"
              style={{ background: '#6366f1', boxShadow: '0 0 6px #6366f1' }}
            />
          </span>
          Enter a URL above or select a scenario preset to trigger multi-modal inspection
        </div>
        <div className="flex items-center gap-1.5" style={{ fontSize: '11.5px', color: '#6366f1', fontWeight: 800 }}>
          Select a test scenario above <ArrowRight size={13} />
        </div>
      </div>
    </motion.div>
  );
}
