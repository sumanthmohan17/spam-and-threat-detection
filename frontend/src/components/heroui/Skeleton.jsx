import React from 'react';

const RADIUS_MAP = {
  none: '0px',
  sm: '6px',
  md: '10px',
  lg: '16px',
  full: '9999px',
};

export function Skeleton({
  children,
  isLoaded = false,
  radius = 'lg',
  className = '',
  style = {},
  ...props
}) {
  if (isLoaded) {
    return <>{children}</>;
  }

  const borderRadius = RADIUS_MAP[radius] || RADIUS_MAP.lg;

  return (
    <div
      className={`relative overflow-hidden pointer-events-none select-none animate-pulse ${className}`}
      style={{
        borderRadius,
        background: '#e7e0f2',
        ...style,
      }}
      {...props}
    >
      {/* Shimmer sweep effect */}
      <div
        className="absolute inset-0 -translate-x-full animate-shimmer"
        style={{
          background: 'linear-gradient(90deg, transparent 0%, rgba(255, 255, 255, 0.75) 50%, transparent 100%)',
        }}
      />
      {/* Invisible children placeholder to preserve layout geometry if children provided */}
      {children && <div className="invisible">{children}</div>}
    </div>
  );
}

export default Skeleton;
