import React, { useState, useRef, useEffect } from 'react';
import { ChevronDown, Sparkles, Check } from 'lucide-react';

/**
 * Rich interactive preset dropdown replacing plain native <select> elements.
 * Supports keyboard Escape dismissal, click-outside closing, category pills, and target previews.
 */
export default function PresetDropdown({
  presets = [],
  selectedLabel = '',
  placeholder = 'Demo Scenarios...',
  accentColor = '#6366f1',
  onSelect,
}) {
  const [open, setOpen] = useState(false);
  const [hoveredLabel, setHoveredLabel] = useState(null);
  const containerRef = useRef(null);

  const selectedPreset = presets.find((p) => p.label === selectedLabel);

  useEffect(() => {
    if (!open) {
      setHoveredLabel(null);
      return;
    }
    const handlePointerDown = (e) => {
      if (containerRef.current && !containerRef.current.contains(e.target)) {
        setOpen(false);
      }
    };
    const handleKeyDown = (e) => {
      if (e.key === 'Escape') setOpen(false);
    };
    document.addEventListener('mousedown', handlePointerDown);
    document.addEventListener('keydown', handleKeyDown);
    return () => {
      document.removeEventListener('mousedown', handlePointerDown);
      document.removeEventListener('keydown', handleKeyDown);
    };
  }, [open]);

  return (
    <div ref={containerRef} className="relative">
      <button
        type="button"
        aria-haspopup="listbox"
        aria-expanded={open}
        onClick={() => setOpen((prev) => !prev)}
        className="neo-btn flex items-center gap-2 px-3.5 py-1.5 cursor-pointer transition-all"
        style={{
          fontSize: '12.5px',
          fontWeight: 700,
          color: 'var(--neo-text-body, #2e334a)',
          borderRadius: '11px',
          borderColor: open ? accentColor : undefined,
          boxShadow: open ? `0 0 0 2px ${accentColor}26` : undefined,
        }}
      >
        <Sparkles size={14} style={{ color: accentColor }} className="shrink-0" />
        <span className="truncate max-w-[170px]">
          {selectedPreset ? selectedPreset.label : placeholder}
        </span>
        {selectedPreset && (
          <span
            className="px-1.5 py-0.5 rounded-full text-[10px] font-extrabold uppercase tracking-wide shrink-0"
            style={{
              color: selectedPreset.tagColor || accentColor,
              background: `${selectedPreset.tagColor || accentColor}18`,
            }}
          >
            {selectedPreset.tag}
          </span>
        )}
        <ChevronDown
          size={14}
          className={`shrink-0 transition-transform duration-150 ${open ? 'rotate-180' : ''}`}
          style={{ color: 'var(--neo-text-muted, #626983)' }}
        />
      </button>

      {open && (
        <div
          role="listbox"
          className="absolute right-0 mt-2 w-[360px] max-w-[90vw] z-50 neo-card p-2 flex flex-col gap-1 thin-scrollbar overflow-y-auto"
          style={{
            borderRadius: '16px',
            maxHeight: '360px',
            background: 'var(--neo-surface, #f9f6fd)',
            border: '1px solid var(--border, rgba(185, 170, 220, 0.45))',
            boxShadow: '0 18px 40px rgba(15, 23, 42, 0.22)',
          }}
        >
          <div
            className="flex items-center justify-between px-2.5 py-1.5 mb-0.5"
            style={{ borderBottom: '1px solid var(--border, rgba(185, 170, 220, 0.35))' }}
          >
            <span
              style={{
                fontSize: '11px',
                fontWeight: 800,
                color: 'var(--neo-text-muted, #626983)',
                textTransform: 'uppercase',
                letterSpacing: '0.07em',
              }}
            >
              Quick Test Scenarios
            </span>
            <span
              className="px-2 py-0.5 rounded-full text-[10px] font-bold"
              style={{ background: `${accentColor}15`, color: accentColor }}
            >
              {presets.length} Presets
            </span>
          </div>

          {presets.map((preset) => {
            const isSelected = preset.label === selectedLabel;
            const isHovered = preset.label === hoveredLabel;
            const badgeColor = preset.tagColor || accentColor;
            return (
              <button
                key={preset.label}
                type="button"
                role="option"
                aria-selected={isSelected}
                onMouseEnter={() => setHoveredLabel(preset.label)}
                onMouseLeave={() => setHoveredLabel((prev) => (prev === preset.label ? null : prev))}
                onFocus={() => setHoveredLabel(preset.label)}
                onBlur={() => setHoveredLabel((prev) => (prev === preset.label ? null : prev))}
                onClick={() => {
                  onSelect?.(preset);
                  setOpen(false);
                }}
                className="w-full text-left px-3 py-2.5 rounded-xl flex items-start justify-between gap-2.5 transition-all duration-150 cursor-pointer"
                style={{
                  background: isHovered
                    ? `${accentColor}1c`
                    : isSelected
                    ? `${accentColor}12`
                    : 'transparent',
                  border: isHovered
                    ? `1px solid ${accentColor}40`
                    : isSelected
                    ? `1px solid ${accentColor}26`
                    : '1px solid transparent',
                  boxShadow: isHovered ? `0 2px 8px ${accentColor}18` : 'none',
                }}
              >
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <span
                      className="truncate transition-colors duration-150"
                      style={{
                        fontSize: '13px',
                        fontWeight: 700,
                        color: isHovered ? accentColor : 'var(--neo-text-main, #181c2e)',
                      }}
                    >
                      {preset.label}
                    </span>
                    <span
                      className="px-2 py-0.5 rounded-full text-[10px] font-extrabold uppercase shrink-0"
                      style={{
                        color: badgeColor,
                        background: `${badgeColor}18`,
                      }}
                    >
                      {preset.tag}
                    </span>
                  </div>
                  {preset.preview && (
                    <p
                      className="truncate mt-0.5"
                      style={{
                        fontSize: '11.5px',
                        fontFamily: "'JetBrains Mono', monospace",
                        color: 'var(--neo-text-muted, #626983)',
                      }}
                    >
                      {preset.preview}
                    </p>
                  )}
                </div>

                {isSelected && (
                  <Check size={15} style={{ color: accentColor }} className="shrink-0 mt-0.5" />
                )}
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
}
