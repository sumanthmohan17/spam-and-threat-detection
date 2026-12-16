import React from 'react';

export function Navbar({ children, className = '', maxWidth = 'full', isBordered = true, ...props }) {
  return (
    <header
      className={`shrink-0 flex items-center justify-between px-6 z-40 transition-colors ${className}`}
      style={{
        height: '62px',
        background: 'var(--neo-surface)',
        borderBottom: isBordered ? '1px solid var(--border)' : 'none',
        boxShadow: 'var(--neo-shadow-d)',
      }}
      {...props}
    >
      <div className={`w-full flex items-center justify-between ${maxWidth === 'full' ? 'max-w-none' : 'max-w-7xl mx-auto'}`}>
        {children}
      </div>
    </header>
  );
}

export function NavbarBrand({ children, className = '', ...props }) {
  return (
    <div className={`flex items-center gap-3 shrink-0 select-none ${className}`} {...props}>
      {children}
    </div>
  );
}

export function NavbarContent({ children, justify = 'start', className = '', ...props }) {
  const justifyClass = {
    start: 'justify-start',
    center: 'justify-center',
    end: 'justify-end',
  }[justify] || 'justify-start';

  return (
    <div className={`flex items-center gap-3 ${justifyClass} ${className}`} {...props}>
      {children}
    </div>
  );
}

export function NavbarItem({ children, className = '', ...props }) {
  return (
    <div className={`flex items-center ${className}`} {...props}>
      {children}
    </div>
  );
}

export default Navbar;

