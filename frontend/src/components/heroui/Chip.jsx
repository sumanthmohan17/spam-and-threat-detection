import React from 'react';

const COLOR_VARIANTS = {
  primary: {
    flat: {
      bg: 'rgba(99, 102, 241, 0.1)',
      text: '#4f46e5',
      border: '1px solid rgba(99, 102, 241, 0.22)',
      dot: '#6366f1',
    },
    shadow: {
      bg: 'linear-gradient(135deg, #6366f1 0%, #4f46e5 100%)',
      text: '#ffffff',
      border: 'none',
      shadow: '0 4px 14px rgba(79, 70, 229, 0.35)',
      dot: '#ffffff',
    },
    dot: {
      bg: 'rgba(99, 102, 241, 0.08)',
      text: '#4f46e5',
      border: '1px solid rgba(99, 102, 241, 0.2)',
      dot: '#6366f1',
    },
    bordered: {
      bg: 'transparent',
      text: '#6366f1',
      border: '1.5px solid #6366f1',
      dot: '#6366f1',
    },
  },
  success: {
    flat: {
      bg: 'rgba(5, 150, 105, 0.09)',
      text: '#059669',
      border: '1px solid rgba(5, 150, 105, 0.22)',
      dot: '#059669',
    },
    shadow: {
      bg: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
      text: '#ffffff',
      border: 'none',
      shadow: '0 4px 14px rgba(5, 150, 105, 0.35)',
      dot: '#ffffff',
    },
    dot: {
      bg: 'rgba(5, 150, 105, 0.08)',
      text: '#059669',
      border: '1px solid rgba(5, 150, 105, 0.2)',
      dot: '#059669',
    },
    bordered: {
      bg: 'transparent',
      text: '#059669',
      border: '1.5px solid #059669',
      dot: '#059669',
    },
  },
  warning: {
    flat: {
      bg: 'rgba(217, 119, 6, 0.09)',
      text: '#d97706',
      border: '1px solid rgba(217, 119, 6, 0.24)',
      dot: '#d97706',
    },
    shadow: {
      bg: 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)',
      text: '#ffffff',
      border: 'none',
      shadow: '0 4px 14px rgba(217, 119, 6, 0.35)',
      dot: '#ffffff',
    },
    dot: {
      bg: 'rgba(217, 119, 6, 0.08)',
      text: '#d97706',
      border: '1px solid rgba(217, 119, 6, 0.2)',
      dot: '#d97706',
    },
    bordered: {
      bg: 'transparent',
      text: '#d97706',
      border: '1.5px solid #d97706',
      dot: '#d97706',
    },
  },
  danger: {
    flat: {
      bg: 'rgba(220, 38, 38, 0.09)',
      text: '#dc2626',
      border: '1px solid rgba(220, 38, 38, 0.24)',
      dot: '#dc2626',
    },
    shadow: {
      bg: 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)',
      text: '#ffffff',
      border: 'none',
      shadow: '0 4px 14px rgba(220, 38, 38, 0.35)',
      dot: '#ffffff',
    },
    dot: {
      bg: 'rgba(220, 38, 38, 0.08)',
      text: '#dc2626',
      border: '1px solid rgba(220, 38, 38, 0.2)',
      dot: '#dc2626',
    },
    bordered: {
      bg: 'transparent',
      text: '#dc2626',
      border: '1.5px solid #dc2626',
      dot: '#dc2626',
    },
  },
  default: {
    flat: {
      bg: 'rgba(142, 149, 172, 0.12)',
      text: '#2e334a',
      border: '1px solid rgba(185, 170, 220, 0.35)',
      dot: '#626983',
    },
    shadow: {
      bg: 'linear-gradient(135deg, #64748b 0%, #475569 100%)',
      text: '#ffffff',
      border: 'none',
      shadow: '0 4px 12px rgba(71, 85, 105, 0.3)',
      dot: '#ffffff',
    },
    dot: {
      bg: 'rgba(142, 149, 172, 0.1)',
      text: '#2e334a',
      border: '1px solid rgba(185, 170, 220, 0.3)',
      dot: '#626983',
    },
    bordered: {
      bg: 'transparent',
      text: '#626983',
      border: '1.5px solid rgba(185, 170, 220, 0.6)',
      dot: '#626983',
    },
  },
};

const SIZES = {
  sm: {
    padding: '3px 9px',
    fontSize: '10.5px',
    gap: '5px',
    dotSize: 6,
  },
  md: {
    padding: '5px 12px',
    fontSize: '11.5px',
    gap: '6px',
    dotSize: 7,
  },
  lg: {
    padding: '7px 16px',
    fontSize: '13px',
    gap: '8px',
    dotSize: 8,
  },
};

export function Chip({
  children,
  variant = 'flat',
  color = 'default',
  size = 'md',
  startContent,
  endContent,
  onClick,
  className = '',
  style = {},
  ...props
}) {
  const colorMap = COLOR_VARIANTS[color] || COLOR_VARIANTS.default;
  const currentVariant = colorMap[variant] || colorMap.flat;
  const sizeMap = SIZES[size] || SIZES.md;
  const isClickable = Boolean(onClick);

  return (
    <div
      role={isClickable ? 'button' : undefined}
      tabIndex={isClickable ? 0 : undefined}
      onClick={onClick}
      onKeyDown={isClickable ? (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); onClick(e); } } : undefined}
      className={`inline-flex items-center select-none font-semibold transition-all duration-150 ${
        isClickable ? 'cursor-pointer hover:opacity-90 active:scale-95' : ''
      } ${className}`}
      style={{
        borderRadius: '9999px',
        padding: sizeMap.padding,
        fontSize: sizeMap.fontSize,
        fontFamily: "'Nunito', sans-serif",
        fontWeight: 800,
        gap: sizeMap.gap,
        background: currentVariant.bg,
        color: currentVariant.text,
        border: currentVariant.border,
        boxShadow: currentVariant.shadow || 'none',
        ...style,
      }}
      {...props}
    >
      {variant === 'dot' && !startContent && (
        <span
          className="rounded-full shrink-0 animate-soft-pulse"
          style={{
            width: sizeMap.dotSize,
            height: sizeMap.dotSize,
            background: currentVariant.dot,
            boxShadow: `0 0 6px ${currentVariant.dot}`,
          }}
        />
      )}
      {startContent && <span className="inline-flex shrink-0">{startContent}</span>}
      <span>{children}</span>
      {endContent && <span className="inline-flex shrink-0">{endContent}</span>}
    </div>
  );
}

export default Chip;

