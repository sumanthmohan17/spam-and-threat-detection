import React from 'react';

const PROGRESS_COLORS = {
  primary: 'linear-gradient(90deg, #6366f1 0%, #818cf8 100%)',
  secondary: 'linear-gradient(90deg, #7c3aed 0%, #a78bfa 100%)',
  success: 'linear-gradient(90deg, #10b981 0%, #34d399 100%)',
  warning: 'linear-gradient(90deg, #f59e0b 0%, #fbbf24 100%)',
  danger: 'linear-gradient(90deg, #ef4444 0%, #f87171 100%)',
};

const PROGRESS_SIZES = {
  sm: 'h-1',
  md: 'h-2',
  lg: 'h-3',
};

export function Progress({
  isIndeterminate = false,
  value = 0,
  color = 'primary',
  size = 'md',
  radius = 'full',
  label,
  className = '',
  style = {},
  ...props
}) {
  const barGradient = PROGRESS_COLORS[color] || PROGRESS_COLORS.primary;
  const heightClass = PROGRESS_SIZES[size] || PROGRESS_SIZES.md;
  const radiusStyle = radius === 'full' ? '9999px' : '6px';

  return (
    <div className={`w-full flex flex-col gap-1 ${className}`} style={style} {...props}>
      {label && (
        <span className="text-[11px] font-bold text-slate-600 flex justify-between">
          <span>{label}</span>
          {!isIndeterminate && <span>{Math.round(value)}%</span>}
        </span>
      )}
      <div
        className={`w-full overflow-hidden relative ${heightClass}`}
        style={{
          background: 'rgba(185, 170, 220, 0.25)',
          borderRadius: radiusStyle,
        }}
      >
        {isIndeterminate ? (
          <div
            className="h-full rounded-full animate-indeterminate"
            style={{
              background: barGradient,
              borderRadius: radiusStyle,
              width: '45%',
            }}
          />
        ) : (
          <div
            className="h-full transition-all duration-300"
            style={{
              width: `${Math.min(100, Math.max(0, value))}%`,
              background: barGradient,
              borderRadius: radiusStyle,
            }}
          />
        )}
      </div>
    </div>
  );
}

export default Progress;

