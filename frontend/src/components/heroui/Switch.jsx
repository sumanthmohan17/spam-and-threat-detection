import React, { useState } from 'react';
import { motion } from 'framer-motion';

const COLOR_TRACKS = {
  primary: {
    active: 'linear-gradient(135deg, #6366f1 0%, #4f46e5 100%)',
    inactive: '#e2d9f3',
    glow: 'rgba(99, 102, 241, 0.35)',
  },
  secondary: {
    active: 'linear-gradient(135deg, #7c3aed 0%, #6d28d9 100%)',
    inactive: '#e2d9f3',
    glow: 'rgba(124, 58, 237, 0.35)',
  },
  success: {
    active: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
    inactive: '#e2d9f3',
    glow: 'rgba(5, 150, 105, 0.35)',
  },
  default: {
    active: '#626983',
    inactive: '#e2d9f3',
    glow: 'rgba(98, 105, 131, 0.25)',
  },
};

const SWITCH_SIZES = {
  sm: { width: 38, height: 22, thumb: 18, travel: 16 },
  md: { width: 46, height: 26, thumb: 22, travel: 20 },
  lg: { width: 54, height: 30, thumb: 26, travel: 24 },
};

export function Switch({
  isSelected,
  defaultSelected = false,
  onValueChange,
  size = 'md',
  color = 'primary',
  startContent,
  endContent,
  thumbIcon,
  ariaLabel = 'Toggle Switch',
  className = '',
  disabled = false,
  ...props
}) {
  const [internalSelected, setInternalSelected] = useState(defaultSelected);
  const checked = isSelected !== undefined ? isSelected : internalSelected;

  const handleToggle = () => {
    if (disabled) return;
    const nextVal = !checked;
    if (isSelected === undefined) {
      setInternalSelected(nextVal);
    }
    if (onValueChange) {
      onValueChange(nextVal);
    }
  };

  const dim = SWITCH_SIZES[size] || SWITCH_SIZES.md;
  const colors = COLOR_TRACKS[color] || COLOR_TRACKS.primary;

  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      aria-label={ariaLabel}
      disabled={disabled}
      onClick={handleToggle}
      className={`relative inline-flex items-center shrink-0 cursor-pointer select-none rounded-full transition-colors focus:outline-none ${
        disabled ? 'opacity-50 cursor-not-allowed' : 'hover:opacity-95'
      } ${className}`}
      style={{
        width: dim.width,
        height: dim.height,
        background: checked ? colors.active : colors.inactive,
        boxShadow: checked
          ? `0 2px 10px ${colors.glow}, inset 0 1px 2px rgba(255, 255, 255, 0.4)`
          : 'inset 2px 2px 5px rgba(155, 140, 190, 0.3), inset -2px -2px 5px rgba(255, 255, 255, 0.9)',
        border: '1px solid rgba(255, 255, 255, 0.7)',
        padding: '2px',
      }}
      {...props}
    >
      {/* Background content indicators */}
      <span className="absolute inset-0 flex items-center justify-between px-1.5 pointer-events-none text-xs">
        <span className={`transition-opacity duration-200 ${checked ? 'opacity-100' : 'opacity-0'}`}>
          {startContent}
        </span>
        <span className={`transition-opacity duration-200 ${!checked ? 'opacity-100' : 'opacity-0'}`}>
          {endContent}
        </span>
      </span>

      {/* Sliding Thumb */}
      <motion.span
        className="flex items-center justify-center rounded-full bg-white shadow-md z-10"
        style={{
          width: dim.thumb,
          height: dim.thumb,
          boxShadow: '0 2px 6px rgba(46, 51, 74, 0.25), 0 1px 2px rgba(0, 0, 0, 0.1)',
        }}
        animate={{
          x: checked ? dim.travel : 0,
        }}
        transition={{
          type: 'spring',
          stiffness: 500,
          damping: 30,
        }}
      >
        {thumbIcon && typeof thumbIcon === 'function' ? thumbIcon({ isSelected: checked }) : null}
      </motion.span>
    </button>
  );
}

export default Switch;

