import React from 'react';
import Spinner from './Spinner';

const BUTTON_COLORS = {
  primary: {
    shadow: {
      bg: 'linear-gradient(135deg, #6366f1 0%, #4f46e5 100%)',
      text: '#ffffff',
      shadow: '0 8px 24px -4px rgba(99, 102, 241, 0.48), 0 4px 8px -2px rgba(99, 102, 241, 0.28)',
      border: 'none',
    },
    solid: {
      bg: '#6366f1',
      text: '#ffffff',
      shadow: '0 2px 8px rgba(99, 102, 241, 0.3)',
      border: 'none',
    },
    flat: {
      bg: 'rgba(99, 102, 241, 0.1)',
      text: '#4f46e5',
      shadow: 'none',
      border: 'none',
    },
    bordered: {
      bg: 'transparent',
      text: '#6366f1',
      shadow: 'none',
      border: '1.5px solid #6366f1',
    },
  },
  secondary: {
    shadow: {
      bg: 'linear-gradient(135deg, #7c3aed 0%, #6d28d9 100%)',
      text: '#ffffff',
      shadow: '0 8px 24px -4px rgba(124, 58, 237, 0.48), 0 4px 8px -2px rgba(124, 58, 237, 0.28)',
      border: 'none',
    },
    solid: {
      bg: '#7c3aed',
      text: '#ffffff',
      shadow: '0 2px 8px rgba(124, 58, 237, 0.3)',
      border: 'none',
    },
    flat: {
      bg: 'rgba(124, 58, 237, 0.1)',
      text: '#7c3aed',
      shadow: 'none',
      border: 'none',
    },
    bordered: {
      bg: 'transparent',
      text: '#7c3aed',
      shadow: 'none',
      border: '1.5px solid #7c3aed',
    },
  },
  success: {
    shadow: {
      bg: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
      text: '#ffffff',
      shadow: '0 8px 24px -4px rgba(5, 150, 105, 0.48)',
      border: 'none',
    },
    solid: {
      bg: '#059669',
      text: '#ffffff',
      shadow: '0 2px 8px rgba(5, 150, 105, 0.3)',
      border: 'none',
    },
    flat: {
      bg: 'rgba(5, 150, 105, 0.1)',
      text: '#059669',
      shadow: 'none',
      border: 'none',
    },
    bordered: {
      bg: 'transparent',
      text: '#059669',
      shadow: 'none',
      border: '1.5px solid #059669',
    },
  },
  danger: {
    shadow: {
      bg: 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)',
      text: '#ffffff',
      shadow: '0 8px 24px -4px rgba(220, 38, 38, 0.48)',
      border: 'none',
    },
    solid: {
      bg: '#dc2626',
      text: '#ffffff',
      shadow: '0 2px 8px rgba(220, 38, 38, 0.3)',
      border: 'none',
    },
    flat: {
      bg: 'rgba(220, 38, 38, 0.1)',
      text: '#dc2626',
      shadow: 'none',
      border: 'none',
    },
    bordered: {
      bg: 'transparent',
      text: '#dc2626',
      shadow: 'none',
      border: '1.5px solid #dc2626',
    },
  },
  default: {
    shadow: {
      bg: 'linear-gradient(135deg, #64748b 0%, #475569 100%)',
      text: '#ffffff',
      shadow: '0 8px 20px -4px rgba(71, 85, 105, 0.35)',
      border: 'none',
    },
    solid: {
      bg: '#e2d9f3',
      text: '#2e334a',
      shadow: '0 2px 6px rgba(155, 140, 190, 0.2)',
      border: 'none',
    },
    flat: {
      bg: 'rgba(142, 149, 172, 0.12)',
      text: '#2e334a',
      shadow: 'none',
      border: 'none',
    },
    bordered: {
      bg: 'transparent',
      text: '#4b5563',
      shadow: 'none',
      border: '1.5px solid rgba(185, 170, 220, 0.6)',
    },
  },
};

const BUTTON_SIZES = {
  sm: {
    height: '34px',
    padding: '0 14px',
    fontSize: '11px',
    borderRadius: '10px',
  },
  md: {
    height: '42px',
    padding: '0 18px',
    fontSize: '12.5px',
    borderRadius: '13px',
  },
  lg: {
    height: '46px',
    padding: '0 24px',
    fontSize: '13.5px',
    borderRadius: '16px',
  },
};

const RADIUS_MAP = {
  none: '0px',
  sm: '8px',
  md: '12px',
  lg: '16px',
  full: '9999px',
};

export function Button({
  children,
  variant = 'solid',
  color = 'primary',
  size = 'md',
  radius,
  isLoading = false,
  startContent,
  endContent,
  spinner,
  disabled = false,
  className = '',
  style = {},
  type = 'button',
  onClick,
  ...props
}) {
  const colorMap = BUTTON_COLORS[color] || BUTTON_COLORS.primary;
  const currentVariant = colorMap[variant] || colorMap.solid;
  const sizeMap = BUTTON_SIZES[size] || BUTTON_SIZES.md;
  const calculatedRadius = radius ? (RADIUS_MAP[radius] || RADIUS_MAP.lg) : sizeMap.borderRadius;

  return (
    <button
      type={type}
      disabled={disabled || isLoading}
      onClick={onClick}
      className={`inline-flex items-center justify-center font-bold select-none cursor-pointer transition-all duration-200 hover:-translate-y-0.5 active:translate-y-0 active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none ${className}`}
      style={{
        height: sizeMap.height,
        padding: sizeMap.padding,
        fontSize: sizeMap.fontSize,
        borderRadius: calculatedRadius,
        fontFamily: "'Nunito', sans-serif",
        fontWeight: 800,
        gap: '8px',
        background: currentVariant.bg,
        color: currentVariant.text,
        border: currentVariant.border,
        boxShadow: currentVariant.shadow,
        ...style,
      }}
      {...props}
    >
      {isLoading ? (
        spinner || <Spinner size={size === 'lg' ? 'md' : 'sm'} color="white" />
      ) : (
        startContent && <span className="inline-flex shrink-0">{startContent}</span>
      )}
      <span>{children}</span>
      {!isLoading && endContent && <span className="inline-flex shrink-0">{endContent}</span>}
    </button>
  );
}

export default Button;
