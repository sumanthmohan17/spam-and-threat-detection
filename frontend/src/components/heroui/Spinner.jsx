import React from 'react';

const SPINNER_SIZES = {
  sm: { size: 16, stroke: 2.5 },
  md: { size: 22, stroke: 3 },
  lg: { size: 30, stroke: 3.5 },
};

const SPINNER_COLORS = {
  current: 'currentColor',
  white: '#ffffff',
  primary: '#6366f1',
  secondary: '#7c3aed',
  success: '#059669',
  warning: '#d97706',
  danger: '#dc2626',
};

export function Spinner({
  size = 'md',
  color = 'current',
  label,
  className = '',
  ...props
}) {
  const dim = SPINNER_SIZES[size] || SPINNER_SIZES.md;
  const strokeColor = SPINNER_COLORS[color] || SPINNER_COLORS.current;

  return (
    <div className={`inline-flex items-center gap-2 select-none ${className}`} {...props}>
      <svg
        className="animate-spin shrink-0"
        width={dim.size}
        height={dim.size}
        viewBox="0 0 24 24"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
      >
        <circle
          cx="12"
          cy="12"
          r="9.5"
          stroke={strokeColor}
          strokeWidth={dim.stroke}
          strokeOpacity="0.25"
        />
        <path
          d="M12 2.5C17.2467 2.5 21.5 6.75329 21.5 12"
          stroke={strokeColor}
          strokeWidth={dim.stroke}
          strokeLinecap="round"
        />
      </svg>
      {label && (
        <span className="text-xs font-semibold" style={{ color: strokeColor }}>
          {label}
        </span>
      )}
    </div>
  );
}

export default Spinner;

