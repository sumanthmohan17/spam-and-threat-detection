import React, { useState } from 'react';

const SIZE_MAP = {
  sm: { width: '32px', height: '32px', fontSize: '11px' },
  md: { width: '40px', height: '40px', fontSize: '13px' },
  lg: { width: '48px', height: '48px', fontSize: '15px' },
};

const COLOR_MAP = {
  default: {
    border: 'rgba(185, 170, 220, 0.45)',
    bg: '#ece5f6',
    text: '#626983',
    glow: 'rgba(185, 170, 220, 0.3)',
  },
  primary: {
    border: '#6366f1',
    bg: 'linear-gradient(135deg, #6366f1 0%, #4f46e5 100%)',
    text: '#ffffff',
    glow: 'rgba(99, 102, 241, 0.35)',
  },
  secondary: {
    border: '#7c3aed',
    bg: 'linear-gradient(135deg, #7c3aed 0%, #6d28d9 100%)',
    text: '#ffffff',
    glow: 'rgba(124, 58, 237, 0.35)',
  },
  success: {
    border: '#059669',
    bg: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
    text: '#ffffff',
    glow: 'rgba(16, 185, 129, 0.35)',
  },
  warning: {
    border: '#d97706',
    bg: 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)',
    text: '#ffffff',
    glow: 'rgba(245, 158, 11, 0.35)',
  },
  danger: {
    border: '#dc2626',
    bg: 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)',
    text: '#ffffff',
    glow: 'rgba(239, 68, 68, 0.35)',
  },
};

const RADIUS_MAP = {
  none: '0px',
  sm: '8px',
  md: '12px',
  lg: '16px',
  full: '9999px',
};

export function Avatar({
  src,
  name = 'TB',
  size = 'md',
  color = 'primary',
  radius = 'full',
  isBordered = true,
  isDisabled = false,
  className = '',
  style = {},
  showFallback = true,
  fallback,
  onClick,
  ...props
}) {
  const [imageError, setImageError] = useState(false);

  const currentSize = SIZE_MAP[size] || SIZE_MAP.md;
  const currentColor = COLOR_MAP[color] || COLOR_MAP.primary;
  const currentRadius = RADIUS_MAP[radius] || RADIUS_MAP.full;

  const initials = name
    ? name
        .split(' ')
        .map((part) => part[0])
        .join('')
        .slice(0, 2)
        .toUpperCase()
    : 'TB';

  const hasImage = src && !imageError;

  return (
    <div
      onClick={!isDisabled ? onClick : undefined}
      className={`relative inline-flex items-center justify-center shrink-0 select-none overflow-hidden transition-all duration-200 ${
        isBordered ? 'ring-2 ring-offset-2 ring-offset-[#f9f6fd]' : ''
      } ${isDisabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'} ${className}`}
      style={{
        width: currentSize.width,
        height: currentSize.height,
        borderRadius: currentRadius,
        boxShadow: isBordered ? `0 2px 10px ${currentColor.glow}` : undefined,
        borderColor: isBordered ? currentColor.border : undefined,
        borderWidth: isBordered ? '2px' : '0px',
        borderStyle: 'solid',
        background: currentColor.bg,
        color: currentColor.text,
        ...style,
      }}
      {...props}
    >
      {hasImage ? (
        <img
          src={src}
          alt={name}
          onError={() => setImageError(true)}
          className="w-full h-full object-cover"
        />
      ) : fallback ? (
        fallback
      ) : (
        <span
          className="font-extrabold tracking-tight"
          style={{
            fontSize: currentSize.fontSize,
            fontFamily: "'Nunito', sans-serif",
            letterSpacing: '0.02em',
          }}
        >
          {initials}
        </span>
      )}
    </div>
  );
}

