import React, { useEffect, useState, useMemo, useRef } from 'react';
import { Database, RefreshCw, Lock, ShieldCheck, Copy, Check, Search, Globe, Tag, AlertCircle, RotateCcw } from 'lucide-react';
import axios from 'axios';
import { fetchBrandVault } from '../services/api';
import fallbackCatalog from '../data/brandVaultCatalog.json';

const CATEGORIES = [
  'All',
  'Technology & Cloud',
  'Financial & Banking',
  'E-Commerce & Retail',
  'Logistics & Delivery',
  'Social Media & Gaming',
  'Streaming & Media',
];

const normalizeCategory = (cat) => {
  if (!cat) return '';
  return cat.toLowerCase().replace(/[^a-z0-9]/g, '');
};

export default function BrandVault() {
  const [brands, setBrands] = useState(fallbackCatalog || []);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [copiedIdx, setCopiedIdx] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('All');
  const abortControllerRef = useRef(null);

  const fetchBrands = async () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    const controller = new AbortController();
    abortControllerRef.current = controller;

    setLoading(true);
    setError(null);
    try {
      let data = null;
      try {
        data = await fetchBrandVault(controller.signal);
      } catch (innerErr) {
        if (axios.isCancel(innerErr) || innerErr?.name === 'CanceledError' || innerErr?.name === 'AbortError') {
          return;
        }
        const res = await axios.get('http://localhost:8000/api/brand-vault', { signal: controller.signal });
        data = res.data;
      }
      if (Array.isArray(data) && data.length > 0) {
        setBrands(data);
      } else if (fallbackCatalog && fallbackCatalog.length > 0) {
        setBrands(fallbackCatalog);
      } else {
        throw new Error('Received empty brand catalog.');
      }
    } catch (err) {
      if (axios.isCancel(err) || err?.name === 'CanceledError' || err?.name === 'AbortError') {
        return; // Aborted cleanly
      }
      console.error('Failed to fetch brand vault:', err);
      // Fall back seamlessly to local reference catalog if live API is temporarily unreachable
      if (fallbackCatalog && fallbackCatalog.length > 0) {
        setBrands(fallbackCatalog);
      } else {
        setError('Failed to connect to backend threat engine. Please check if the FastAPI server is running.');
      }
    } finally {
      if (!controller.signal.aborted) {
        setLoading(false);
      }
    }
  };

  useEffect(() => {
    fetchBrands();
    return () => {
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
      }
    };
  }, []);

  const handleCopyHash = (hash, idx) => {
    navigator.clipboard.writeText(hash);
    setCopiedIdx(idx);
    setTimeout(() => setCopiedIdx(null), 2000);
  };

  const categoryCounts = useMemo(() => {
    const counts = { All: brands.length };
    CATEGORIES.forEach(cat => {
      if (cat === 'All') return;
      const catNorm = normalizeCategory(cat);
      counts[cat] = brands.filter(b => normalizeCategory(b.category) === catNorm).length;
    });
    return counts;
  }, [brands]);

  const filteredBrands = useMemo(() => {
    const selCatNorm = normalizeCategory(selectedCategory);
    return brands.filter(brand => {
      const brandCatNorm = normalizeCategory(brand.category);
      const matchesCategory = selectedCategory === 'All' || brandCatNorm === selCatNorm;
      const q = searchQuery.toLowerCase().trim();
      if (!q) return matchesCategory;

      const matchesName = (brand.brand_name || '').toLowerCase().includes(q);
      const matchesDesc = (brand.description || '').toLowerCase().includes(q);
      const matchesHash = (brand.hash_hex || '').toLowerCase().includes(q);
      const matchesDomains = (brand.official_domains || []).some(d => d.toLowerCase().includes(q));

      return matchesCategory && (matchesName || matchesDesc || matchesHash || matchesDomains);
    });
  }, [brands, searchQuery, selectedCategory]);

  return (
    <div className="w-full h-full overflow-y-auto scroll-smooth flex flex-col gap-2.5 pr-1.5 thin-scrollbar">
      {/* ── Header Row ── */}
      <div className="flex items-center justify-between shrink-0 px-0.5">
        <div className="flex items-center gap-2.5 shrink-0">
          <div
            className="neo-card-sm flex items-center justify-center shrink-0"
            style={{ width: 40, height: 40, borderRadius: '14px', color: '#6366f1', background: 'rgba(99, 102, 241, 0.1)' }}
          >
            <Database size={20} strokeWidth={2.4} />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '15.5px', color: '#181c2e', lineHeight: 1.1 }}>
                Visual Brand Vault &amp; Perceptual Signatures
              </h2>
              <span className="neo-badge px-2.5 py-0.5" style={{ fontSize: '10px', color: '#6366f1', fontWeight: 800, borderRadius: '999px' }}>
                {brands.length} Protected Brands
              </span>
            </div>
            <p style={{ fontSize: '10.5px', color: '#626983', marginTop: 2, fontWeight: 500 }}>
              64-bit DCT perceptual hash reference catalog · Hamming distance ≤12 visual spoofing classification · Multi-ccTLD protection
            </p>
          </div>
        </div>

        <button
          onClick={fetchBrands}
          disabled={loading}
          className="neo-btn flex items-center gap-1.5 px-3.5 py-1.5"
          style={{ fontSize: '11.5px', color: '#6366f1', fontWeight: 800, borderRadius: '12px' }}
        >
          <RefreshCw size={12} className={loading ? 'animate-spin' : ''} />
          <span>Refresh Vault</span>
        </button>
      </div>

      {/* ── Filter & Search Toolbar ── */}
      <div className="flex items-center justify-between gap-3 shrink-0 flex-wrap">
        {/* Category Pills */}
        <div className="flex items-center gap-1.5 overflow-x-auto thin-scrollbar pb-0.5" style={{ maxWidth: '70%' }}>
          {CATEGORIES.map((cat, idx) => {
            const isSelected = selectedCategory === cat;
            const count = categoryCounts[cat] || 0;
            return (
              <button
                key={idx}
                onClick={() => setSelectedCategory(cat)}
                className={`px-3 py-1 text-xs shrink-0 transition-all flex items-center gap-1.5 ${isSelected ? 'neo-btn-primary' : 'neo-btn'}`}
                style={{
                  fontSize: '11px',
                  fontWeight: 700,
                  borderRadius: '12px',
                  color: isSelected ? '#ffffff' : '#2e334a',
                }}
              >
                <span>{cat}</span>
                <span
                  style={{
                    fontSize: '9.5px',
                    fontWeight: 800,
                    padding: '1px 5.5px',
                    borderRadius: '8px',
                    background: isSelected ? 'rgba(255, 255, 255, 0.25)' : 'rgba(99, 102, 241, 0.08)',
                    color: isSelected ? '#ffffff' : '#6366f1',
                  }}
                >
                  {count}
                </span>
              </button>
            );
          })}
        </div>

        {/* Search Input */}
        <div className="relative flex-1" style={{ minWidth: 200, maxWidth: 300 }}>
          <Search size={13} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            value={searchQuery}
            onChange={e => setSearchQuery(e.target.value)}
            placeholder="Search brands, domains, hashes…"
            className="neo-inset w-full pl-8 pr-3 py-1.5 text-xs"
            style={{
              fontSize: '11.5px',
              color: '#181c2e',
              borderRadius: '12px',
            }}
          />
        </div>
      </div>

      {/* ── Brand Grid View ── */}
      <div
        className="flex-1 min-h-0 overflow-y-auto thin-scrollbar pr-1.5"
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fill, minmax(310px, 1fr))',
          gap: '14px',
          alignContent: 'start',
        }}
      >
        {filteredBrands.map((brand, idx) => (
          <div
            key={brand.brand_name || brand.hash_hex || idx}
            className="neo-card p-4 flex flex-col justify-between gap-3"
            style={{ borderRadius: '20px' }}
          >
            {/* Card Top */}
            <div>
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2.5">
                  <div
                    className="neo-card-xs flex items-center justify-center shrink-0"
                    style={{ width: 34, height: 34, borderRadius: '10px', color: '#6366f1', background: 'rgba(99, 102, 241, 0.1)' }}
                  >
                    <Lock size={15} />
                  </div>
                  <div>
                    <h3 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '14.5px', color: '#181c2e' }}>
                      {brand.brand_name}
                    </h3>
                    <span style={{ fontSize: '9.5px', color: '#8e95ac', fontWeight: 600 }}>
                      {brand.category || 'Technology & Cloud'}
                    </span>
                  </div>
                </div>
                <span
                  className="neo-badge px-2.5 py-0.5"
                  style={{
                    fontSize: '9.5px',
                    color: '#059669',
                    fontWeight: 800,
                    background: 'rgba(5, 150, 105, 0.08)',
                    borderRadius: '999px',
                  }}
                >
                  Active Defense
                </span>
              </div>

              {/* Description */}
              <p style={{ fontSize: '11px', color: '#626983', lineHeight: 1.55 }}>
                {brand.description}
              </p>

              {/* Official Domains Tag List */}
              {brand.official_domains && brand.official_domains.length > 0 && (
                <div className="mt-2.5 flex items-center gap-1 flex-wrap">
                  <Globe size={11} className="text-indigo-500 mr-0.5 shrink-0" />
                  {brand.official_domains.slice(0, 3).map((dom, dIdx) => (
                    <span
                      key={dIdx}
                      className="px-2 py-0.5 text-xs font-mono font-medium rounded-md"
                      style={{
                        fontSize: '9.5px',
                        background: 'rgba(99, 102, 241, 0.08)',
                        color: '#4f46e5',
                      }}
                    >
                      {dom}
                    </span>
                  ))}
                  {brand.official_domains.length > 3 && (
                    <span style={{ fontSize: '9px', color: '#8e95ac', fontWeight: 700 }}>
                      +{brand.official_domains.length - 3} more
                    </span>
                  )}
                </div>
              )}
            </div>

            {/* 64-Bit pHash Box */}
            <div className="neo-inset p-2.5" style={{ background: '#f4eefa', borderRadius: '14px' }}>
              <div className="flex items-center justify-between mb-1.5">
                <span style={{ fontSize: '9px', fontWeight: 800, color: '#626983', textTransform: 'uppercase', letterSpacing: '0.07em' }}>
                  64-Bit DCT pHash Signature
                </span>
                <button
                  onClick={() => handleCopyHash(brand.hash_hex, idx)}
                  className="flex items-center gap-1 text-slate-400 hover:text-indigo-600 transition-colors"
                  style={{ fontSize: '9.5px' }}
                  title="Copy hash hex"
                >
                  {copiedIdx === idx ? (
                    <>
                      <Check size={11} className="text-emerald-500" />
                      <span className="text-emerald-600 font-bold">Copied</span>
                    </>
                  ) : (
                    <>
                      <Copy size={11} />
                      <span>Copy</span>
                    </>
                  )}
                </button>
              </div>
              <p
                style={{
                  fontFamily: "'JetBrains Mono', monospace",
                  fontSize: '11.5px',
                  color: '#6366f1',
                  fontWeight: 700,
                  wordBreak: 'break-all',
                  lineHeight: 1.4,
                }}
              >
                {brand.hash_hex}
              </p>
            </div>

            {/* Card Footer */}
            <div className="flex items-center justify-between pt-2" style={{ borderTop: '1px solid rgba(185, 170, 220, 0.35)' }}>
              <div className="flex items-center gap-1.5" style={{ fontSize: '10.5px', color: '#626983' }}>
                <ShieldCheck size={13} style={{ color: '#059669' }} />
                <span style={{ fontFamily: "'JetBrains Mono', monospace", color: '#4b5563', fontWeight: 600 }}>
                  {brand.brand_name.toLowerCase().replace(/\s+/g, '_')}_asset.png
                </span>
              </div>
              <span
                style={{
                  fontSize: '10px',
                  fontWeight: 800,
                  color: '#059669',
                  fontFamily: "'JetBrains Mono', monospace",
                  background: 'rgba(5, 150, 105, 0.08)',
                  padding: '2px 8px',
                  borderRadius: '8px',
                }}
              >
                Hamming ≤ {brand.threshold}
              </span>
            </div>
          </div>
        ))}

        {error && brands.length === 0 && !loading ? (
          <div className="col-span-full neo-inset p-12 text-center" style={{ background: 'rgba(220, 38, 38, 0.04)', borderColor: 'rgba(220, 38, 38, 0.25)', borderRadius: '20px' }}>
            <AlertCircle size={36} style={{ margin: '0 auto 12px', color: '#dc2626' }} />
            <p style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '15px', color: '#dc2626' }}>
              Connection Error
            </p>
            <p style={{ fontSize: '11.5px', color: '#626983', marginTop: 4 }}>
              {error}
            </p>
            <button
              onClick={fetchBrands}
              className="neo-btn mt-4 px-4 py-2 text-xs font-bold inline-flex items-center gap-1.5"
              style={{ color: '#4f46e5' }}
            >
              <RefreshCw size={13} />
              Retry Connection
            </button>
          </div>
        ) : filteredBrands.length === 0 && !loading && (
          <div className="col-span-full neo-inset p-12 text-center" style={{ background: '#f4eefa', borderRadius: '20px' }}>
            <Database size={36} style={{ margin: '0 auto 12px', color: '#8e95ac' }} />
            <p style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '15px', color: '#181c2e' }}>
              No matching brands found
            </p>
            <p style={{ fontSize: '11.5px', color: '#626983', marginTop: 4 }}>
              {searchQuery ? (
                <>No brand results matched &ldquo;<strong>{searchQuery}</strong>&rdquo; in <strong>{selectedCategory}</strong>.</>
              ) : (
                <>No brands are currently classified under <strong>{selectedCategory}</strong>.</>
              )}
            </p>
            <div className="mt-4 flex items-center justify-center gap-2">
              <button
                onClick={() => { setSelectedCategory('All'); setSearchQuery(''); }}
                className="neo-btn px-4 py-2 text-xs font-bold inline-flex items-center gap-1.5"
                style={{ color: '#4f46e5' }}
              >
                <RotateCcw size={13} />
                Show All 37 Brands
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
