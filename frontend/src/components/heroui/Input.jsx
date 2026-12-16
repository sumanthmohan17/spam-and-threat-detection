import React, { useState } from 'react';

const RADIUS_MAP = {
  none: '0px',
  sm: '8px',
  md: '12px',
  lg: '14px',
  full: '9999px',
};

const SIZE_MAP = {
  sm: {
    height: '38px',
    fontSize: '11.5px',
    padding: '0 12px',
  },
  md: {
    height: '44px',
    fontSize: '12.5px',
    padding: '0 14px',
  },
  lg: {
    height: '48px',
    fontSize: '13px',
    padding: '0 16px',
  },
};

export function Input({
  label,
  placeholder = '',
  type = 'text',
  value,
  defaultValue,
  onChange,
  startContent,
  endContent,
  description,
  errorMessage,
  isInvalid = false,
  isRequired = false,
  isDisabled = false,
  size = 'md',
  radius = 'lg',
  className = '',
  inputClassName = '',
  style = {},
  ...props
}) {
  const [isFocused, setIsFocused] = useState(false);

  const currentRadius = RADIUS_MAP[radius] || RADIUS_MAP.lg;
  const currentSize = SIZE_MAP[size] || SIZE_MAP.md;

  return (
    <div className={`flex flex-col gap-1.5 w-full ${className}`} style={style}>
      {label && (
        <label
          className="flex items-center gap-1 text-[11px] font-extrabold uppercase tracking-wider select-none"
          style={{
            color: isFocused ? '#6366f1' : '#626983',
            fontFamily: "'Nunito', sans-serif",
            letterSpacing: '0.07em',
            transition: 'color 0.2s ease',
          }}
        >
          <span>{label}</span>
          {isRequired && <span className="text-red-500 font-bold">*</span>}
        </label>
      )}

      <div
        className={`relative flex items-center w-full transition-all duration-200 cursor-text ${
          isDisabled ? 'opacity-60 cursor-not-allowed pointer-events-none' : ''
        }`}
        style={{
          height: currentSize.height,
          borderRadius: currentRadius,
          background: 'var(--neo-inset-bg)',
          border: isInvalid
            ? '1.5px solid #dc2626'
            : isFocused
            ? '1.5px solid #6366f1'
            : '1px solid var(--neo-inset-border)',
          boxShadow: isFocused
            ? '0 0 0 3px rgba(99, 102, 241, 0.25), inset 0 1px 2px rgba(0, 0, 0, 0.12)'
            : 'inset 0 1px 3px rgba(0, 0, 0, 0.1), 0 1px 2px rgba(0, 0, 0, 0.03)',
          padding: currentSize.padding,
        }}
      >
        {startContent && (
          <div className="shrink-0 flex items-center justify-center mr-2 text-slate-400 select-none pointer-events-none" style={{ color: isFocused ? '#6366f1' : undefined }}>
            {startContent}
          </div>
        )}

        <input
          type={type}
          value={value ?? ''}
          onChange={onChange}
          disabled={isDisabled}
          onFocus={() => setIsFocused(true)}
          onBlur={() => setIsFocused(false)}
          placeholder={placeholder}
          className={`flex-1 min-w-0 bg-transparent text-slate-800 dark:text-slate-100 placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none cursor-text select-text ${inputClassName}`}
          style={{
            fontSize: currentSize.fontSize,
            fontFamily: type === 'password' ? 'inherit' : "'Inter', sans-serif",
            fontWeight: 500,
          }}
          {...props}
        />

        {endContent && (
          <div className="shrink-0 flex items-center justify-center ml-2 text-slate-400">
            {endContent}
          </div>
        )}
      </div>

      {description && !isInvalid && (
        <span className="text-[10.5px] text-slate-400 pl-1 select-none">{description}</span>
      )}

      {isInvalid && errorMessage && (
        <span className="text-[10.5px] text-red-500 font-bold pl-1 select-none">{errorMessage}</span>
      )}
    </div>
  );
}

