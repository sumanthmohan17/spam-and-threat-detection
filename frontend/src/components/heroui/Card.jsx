import React from 'react';

const CARD_VARIANTS = {
  flat: {
    bg: 'var(--neo-surface-card)',
    border: '1px solid var(--border)',
    shadow: 'none',
  },
  bordered: {
    bg: 'var(--neo-surface)',
    border: '1px solid var(--border)',
    shadow: '0 1px 3px var(--neo-shadow-d)',
  },
  shadow: {
    bg: 'var(--neo-surface)',
    border: '1px solid var(--border)',
    shadow: '0 4px 14px var(--neo-shadow-d)',
  },
};

const RADIUS_MAP = {
  none: '0px',
  sm: '8px',
  md: '12px',
  lg: '16px',
  full: '9999px',
};

export function Card({
  children,
  variant = 'flat',
  radius = 'lg',
  isPressable = false,
  isHoverable = true,
  isSelected = false,
  onPress,
  onClick,
  className = '',
  style = {},
  ...props
}) {
  const currentVariant = CARD_VARIANTS[variant] || CARD_VARIANTS.flat;
  const currentRadius = RADIUS_MAP[radius] || RADIUS_MAP.lg;
  const handleClick = onPress || onClick;

  return (
    <div
      role={isPressable ? 'button' : undefined}
      tabIndex={isPressable ? 0 : undefined}
      onClick={handleClick}
      onKeyDown={isPressable ? (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          if (handleClick) handleClick(e);
        }
      } : undefined}
      className={`relative overflow-hidden transition-all duration-200 select-none ${
        isPressable ? 'cursor-pointer active:scale-[0.98] outline-none' : ''
      } ${
        isHoverable && !isSelected ? 'hover:bg-slate-100 dark:hover:bg-slate-800/60 hover:border-slate-300 dark:hover:border-slate-700 hover:shadow-sm' : ''
      } ${className}`}
      style={{
        borderRadius: currentRadius,
        background: isSelected
          ? 'linear-gradient(135deg, rgba(99, 102, 241, 0.12) 0%, rgba(124, 58, 237, 0.12) 100%)'
          : currentVariant.bg,
        border: isSelected
          ? '1.5px solid #6366f1'
          : currentVariant.border,
        boxShadow: isSelected
          ? '0 2px 10px rgba(99, 102, 241, 0.22)'
          : currentVariant.shadow,
        ...style,
      }}
      {...props}
    >
      {children}
    </div>
  );
}

export function CardHeader({ children, className = '', style = {}, ...props }) {
  return (
    <div className={`flex items-center justify-between p-3 shrink-0 ${className}`} style={style} {...props}>
      {children}
    </div>
  );
}

export function CardBody({ children, className = '', style = {}, ...props }) {
  return (
    <div className={`p-3 flex-1 min-w-0 ${className}`} style={style} {...props}>
      {children}
    </div>
  );
}

export function CardFooter({ children, className = '', style = {}, ...props }) {
  return (
    <div className={`p-3 pt-0 shrink-0 ${className}`} style={style} {...props}>
      {children}
    </div>
  );
}

export default Card;

