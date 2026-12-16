import React from 'react';

const BADGE_COLORS = {
  primary: {
    bg: '#6366f1',
    text: '#ffffff',
    glow: 'rgba(99, 102, 241, 0.4)',
  },
  success: {
    bg: '#059669',
    text: '#ffffff',
    glow: 'rgba(5, 150, 105, 0.4)',
  },
  warning: {
    bg: '#d97706',
    text: '#ffffff',
    glow: 'rgba(217, 119, 6, 0.4)',
  },
  danger: {
    bg: '#dc2626',
    text: '#ffffff',
    glow: 'rgba(220, 38, 38, 0.4)',
  },
  default: {
    bg: '#626983',
    text: '#ffffff',
    glow: 'rgba(98, 105, 131, 0.3)',
  },
};

const PLACEMENTS = {
  'top-right': 'top-0 right-0 -translate-y-1/2 translate-x-1/2',
  'top-left': 'top-0 left-0 -translate-y-1/2 -translate-x-1/2',
  'bottom-right': 'bottom-0 right-0 translate-y-1/2 translate-x-1/2',
  'bottom-left': 'bottom-0 left-0 translate-y-1/2 -translate-x-1/2',
};

export function Badge({
  children,
  content,
  color = 'primary',
  placement = 'top-right',
  shape = 'circle',
  isInvisible = false,
  className = '',
  ...props
}) {
  const colorMap = BADGE_COLORS[color] || BADGE_COLORS.primary;
  const placementClass = PLACEMENTS[placement] || PLACEMENTS['top-right'];

  if (!children) {
    if (isInvisible) return null;
    return (
      <span
        className={`inline-flex items-center justify-center font-bold select-none ${
          shape === 'circle' ? 'rounded-full' : 'rounded-md'
        } ${className}`}
        style={{
          background: colorMap.bg,
          color: colorMap.text,
          fontSize: '10px',
          padding: '2px 6px',
          boxShadow: `0 2px 6px ${colorMap.glow}`,
          fontFamily: "'Nunito', sans-serif",
        }}
        {...props}
      >
        {content}
      </span>
    );
  }

  return (
    <div className="relative inline-flex shrink-0">
      {children}
      {!isInvisible && (
        <span
          className={`absolute z-10 flex items-center justify-center font-extrabold select-none transition-all ${
            shape === 'circle' ? 'rounded-full' : 'rounded-md'
          } ${placementClass} ${className}`}
          style={{
            background: colorMap.bg,
            color: colorMap.text,
            fontSize: '9.5px',
            minWidth: content ? '18px' : '8px',
            height: content ? '18px' : '8px',
            padding: content ? '0 5px' : '0',
            border: '2px solid #ffffff',
            boxShadow: `0 2px 6px ${colorMap.glow}`,
            fontFamily: "'Nunito', sans-serif",
          }}
          {...props}
        >
          {content}
        </span>
      )}
    </div>
  );
}

export default Badge;

