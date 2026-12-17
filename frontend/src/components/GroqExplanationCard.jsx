import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Sparkles, ShieldAlert, ShieldCheck, AlertTriangle, Lock, Shield, ChevronDown, ChevronUp } from 'lucide-react';

export default function GroqExplanationCard({ explanation }) {
  const [showDetails, setShowDetails] = useState(false);
  if (!explanation) return null;

  const action = explanation.recommended_action || 'REVIEW';
  const threatLevel = explanation.threat_level ||
    (action === 'BLOCK' ? 'HIGH RISK' : action === 'SAFE TO PROCEED' ? 'CLEAN / LEGITIMATE' : 'MODERATE DECEPTION');

  const isHighThreat = action === 'BLOCK' || threatLevel.includes('CRITICAL') || threatLevel.includes('HIGH');
  const isModerate   = action === 'REVIEW' || threatLevel.includes('MODERATE');

  const actionStyle = {
    BLOCK: { color: '#dc2626', bg: 'rgba(220, 38, 38, 0.1)', border: 'rgba(220, 38, 38, 0.28)' },
    REVIEW: { color: '#d97706', bg: 'rgba(217, 119, 6, 0.1)', border: 'rgba(217, 119, 6, 0.28)' },
    'SAFE TO PROCEED': { color: '#059669', bg: 'rgba(5, 150, 105, 0.1)', border: 'rgba(5, 150, 105, 0.28)' },
  }[action] || { color: '#626983', bg: '#ece5f6', border: '#c4b5dc' };

  const threatColor = {
    'CRITICAL THREAT': '#dc2626',
    'HIGH RISK': '#dc2626',
    'MODERATE DECEPTION': '#d97706',
    'LOW RISK': '#6366f1',
    'CLEAN / LEGITIMATE': '#059669',
  }[threatLevel] || '#dc2626';

  const SummaryIcon = isHighThreat ? ShieldAlert : isModerate ? AlertTriangle : ShieldCheck;
  const summaryAccent = isHighThreat ? '#dc2626' : isModerate ? '#d97706' : '#059669';

  const executiveSummary = explanation.executive_summary || explanation.reasoning || 'Analysis complete.';
  const detailedAnalysis = explanation.detailed_risk_analysis ||
    (explanation.reasoning && explanation.reasoning !== executiveSummary ? explanation.reasoning : '');
  const countermeasures = explanation.countermeasures || [];

  return (
    <motion.div
      layout
      transition={{ type: 'spring', stiffness: 200, damping: 25 }}
      className="neo-card animate-fade-in shrink-0"
      style={{
        padding: '16px 18px',
        borderLeft: '5px solid #7c3aed',
        borderRadius: '20px',
        position: 'relative',
        overflow: 'visible',
      }}
    >
      {/* Subtle purple lavender glow */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          bottom: 0,
          width: 120,
          background: 'linear-gradient(to right, rgba(124, 58, 237, 0.08), transparent)',
          pointerEvents: 'none',
          borderRadius: 'inherit',
        }}
      />

      {/* ── Header Row ── */}
      <div
        className="flex items-center justify-between gap-3 relative pb-3 mb-3"
        style={{ borderBottom: '1px solid rgba(185, 170, 220, 0.35)' }}
      >
        <div className="flex items-center gap-2.5">
          <div
            className="neo-card-sm flex items-center justify-center shrink-0"
            style={{ width: 40, height: 40, color: '#7c3aed', borderRadius: '14px', background: 'rgba(124, 58, 237, 0.1)' }}
          >
            <Sparkles size={18} />
          </div>
          <div>
            <h4
              style={{
                fontFamily: "'Nunito', sans-serif",
                fontWeight: 800,
                fontSize: '16px',
                color: '#181c2e',
                lineHeight: 1.15,
              }}
            >
              Groq AI Threat Reasoning
            </h4>
            <p style={{ fontSize: '12px', color: '#626983', marginTop: 2, fontWeight: 500 }}>
              {explanation.engine || 'Llama-3.3-70b'} · Cybersecurity Synthesis
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <span
            className="neo-badge px-3 py-1"
            style={{
              fontSize: '11.5px',
              fontWeight: 800,
              color: threatColor,
              textTransform: 'uppercase',
              letterSpacing: '0.05em',
              borderRadius: '999px',
            }}
          >
            {threatLevel}
          </span>
          <span
            className="neo-badge px-3 py-1"
            style={{
              fontSize: '11.5px',
              fontWeight: 800,
              color: actionStyle.color,
              background: actionStyle.bg,
              borderColor: actionStyle.border,
              textTransform: 'uppercase',
              letterSpacing: '0.05em',
              borderRadius: '999px',
            }}
          >
            ACTION: {action}
          </span>
        </div>
      </div>

      {/* ── Executive Summary ── */}
      <div
        className="neo-inset p-4 mb-3 relative"
        style={{
          background: isHighThreat ? 'rgba(220, 38, 38, 0.04)' : isModerate ? 'rgba(217, 119, 6, 0.04)' : 'rgba(5, 150, 105, 0.04)',
          borderColor: isHighThreat ? 'rgba(220, 38, 38, 0.22)' : isModerate ? 'rgba(217, 119, 6, 0.22)' : 'rgba(5, 150, 105, 0.22)',
          borderRadius: '14px',
        }}
      >
        <div className="flex items-start gap-3">
          <SummaryIcon size={18} style={{ color: summaryAccent, flexShrink: 0, marginTop: 3 }} />
          <div>
            <span style={{ fontSize: '11px', fontWeight: 800, color: '#626983', textTransform: 'uppercase', letterSpacing: '0.07em', display: 'block', marginBottom: 4 }}>
              Executive Summary
            </span>
            <p style={{ fontSize: '14px', lineHeight: 1.65, color: '#181c2e', fontWeight: 600 }}>
              {executiveSummary}
            </p>
          </div>
        </div>
      </div>

      {/* ── Collapsible Technical Analysis & Countermeasures ── */}
      {(detailedAnalysis || countermeasures.length > 0) && (
        <div>
          <button
            type="button"
            onClick={() => setShowDetails(prev => !prev)}
            className="neo-btn flex items-center gap-1.5 px-3.5 py-2"
            style={{ fontSize: '12px', fontWeight: 700, color: '#475569', borderRadius: '10px' }}
          >
            {showDetails ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
            <span>{showDetails ? 'Hide Technical Details' : 'Technical Analysis & Countermeasures'}</span>
          </button>

          {showDetails && (
            <div className="mt-3 flex flex-col gap-3">
              {detailedAnalysis && (
                <div className="neo-inset p-3.5" style={{ borderRadius: '14px' }}>
                  <div className="flex items-center gap-1.5 mb-2">
                    <Shield size={15} style={{ color: '#7c3aed' }} />
                    <span style={{ fontSize: '11px', fontWeight: 800, color: '#626983', textTransform: 'uppercase', letterSpacing: '0.07em' }}>
                      Technical Risk Assessment
                    </span>
                  </div>
                  <p style={{ fontSize: '13.5px', lineHeight: 1.65, color: '#2e334a', fontWeight: 500 }}>
                    {detailedAnalysis}
                  </p>
                </div>
              )}

              {countermeasures.length > 0 && (
                <div>
                  <div className="flex items-center gap-1.5 mb-2">
                    <Lock size={14} style={{ color: '#6366f1' }} />
                    <span style={{ fontSize: '11px', fontWeight: 800, color: '#626983', textTransform: 'uppercase', letterSpacing: '0.07em' }}>
                      Recommended Countermeasures
                    </span>
                  </div>
                  <div className="flex flex-col gap-2">
                    {countermeasures.map((step, idx) => (
                      <div
                        key={`cm-${idx}-${step.slice(0, 15)}`}
                        className="neo-inset flex items-start gap-2.5 p-3"
                        style={{ background: '#f4eefa', borderRadius: '12px' }}
                      >
                        <span
                          className="flex items-center justify-center shrink-0 neo-badge"
                          style={{
                            width: 24,
                            height: 24,
                            fontSize: '12px',
                            fontWeight: 800,
                            color: '#6366f1',
                            fontFamily: "'JetBrains Mono', monospace",
                            borderRadius: '999px',
                          }}
                        >
                          {idx + 1}
                        </span>
                        <p style={{ fontSize: '13px', lineHeight: 1.6, color: '#2e334a', fontWeight: 600, margin: 0 }}>
                          {step}
                        </p>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </motion.div>
  );
}
