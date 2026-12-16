import React, { createContext, useContext, useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

const DropdownContext = createContext({
  isOpen: false,
  setIsOpen: () => {},
  close: () => {},
});

export function Dropdown({ children, placement = 'bottom-end', className = '' }) {
  const [isOpen, setIsOpen] = useState(false);
  const dropdownRef = useRef(null);

  const close = () => setIsOpen(false);

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setIsOpen(false);
      }
    };

    if (isOpen) {
      document.addEventListener('mousedown', handleClickOutside);
      document.addEventListener('touchstart', handleClickOutside);
    }
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
      document.removeEventListener('touchstart', handleClickOutside);
    };
  }, [isOpen]);

  return (
    <DropdownContext.Provider value={{ isOpen, setIsOpen, close }}>
      <div ref={dropdownRef} className={`relative inline-block text-left ${className}`}>
        {children}
      </div>
    </DropdownContext.Provider>
  );
}

export function DropdownTrigger({ children, className = '' }) {
  const { isOpen, setIsOpen } = useContext(DropdownContext);

  return (
    <div
      onClick={(e) => {
        e.stopPropagation();
        setIsOpen(!isOpen);
      }}
      className={`inline-flex items-center cursor-pointer transition-transform duration-200 active:scale-95 ${className}`}
      role="button"
      tabIndex={0}
      aria-haspopup="true"
      aria-expanded={isOpen}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          setIsOpen(!isOpen);
        }
      }}
    >
      {children}
    </div>
  );
}

export function DropdownMenu({
  children,
  ariaLabel = 'Actions',
  className = '',
  style = {},
  variant = 'flat',
}) {
  const { isOpen } = useContext(DropdownContext);

  return (
    <AnimatePresence>
      {isOpen && (
        <motion.div
          initial={{ opacity: 0, scale: 0.95, y: -6 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.95, y: -6 }}
          transition={{ duration: 0.2, ease: [0.16, 1, 0.3, 1] }}
          className={`absolute right-0 top-[calc(100%+8px)] z-50 min-w-[240px] p-1.5 flex flex-col gap-0.5 select-none ${className}`}
          style={{
            background: 'var(--neo-surface)',
            borderRadius: '18px',
            border: '1px solid var(--border)',
            boxShadow: 'var(--neo-shadow-d)',
            ...style,
          }}
          role="menu"
          aria-label={ariaLabel}
        >
          {children}
        </motion.div>
      )}
    </AnimatePresence>
  );
}

export function DropdownItem({
  children,
  key,
  description,
  startContent,
  endContent,
  showDivider = false,
  isReadOnly = false,
  color = 'default',
  variant = 'flat',
  onPress,
  onClick,
  className = '',
  style = {},
  ...props
}) {
  const { close } = useContext(DropdownContext);

  const handleClick = (e) => {
    if (isReadOnly) return;
    const handler = onPress || onClick;
    if (handler) handler(e);
    close();
  };

  const isDanger = color === 'danger';
  const isPrimary = color === 'primary';

  return (
    <React.Fragment>
      <div
        role="menuitem"
        tabIndex={isReadOnly ? -1 : 0}
        onClick={handleClick}
        onKeyDown={(e) => {
          if (!isReadOnly && (e.key === 'Enter' || e.key === ' ')) {
            e.preventDefault();
            handleClick(e);
          }
        }}
        className={`group flex items-center justify-between px-3 py-2 rounded-[12px] text-xs font-semibold transition-all duration-150 ${
          isReadOnly
            ? 'cursor-default pointer-events-none opacity-90'
            : isDanger
            ? 'cursor-pointer text-red-600 hover:bg-red-50 hover:border-red-200'
            : isPrimary
            ? 'cursor-pointer text-indigo-600 hover:bg-indigo-50'
            : 'cursor-pointer text-slate-700 hover:bg-[#F1F5F9]'
        } ${className}`}
        style={style}
        {...props}
      >
        <div className="flex items-center gap-2.5 min-w-0">
          {startContent && (
            <div
              className={`shrink-0 flex items-center justify-center ${
                isDanger
                  ? 'text-red-500'
                  : isPrimary
                  ? 'text-indigo-600'
                  : 'text-slate-400 group-hover:text-indigo-600'
              } transition-colors`}
            >
              {startContent}
            </div>
          )}

          <div className="flex flex-col min-w-0 w-full">
            {typeof children === 'string' ? (
              <span className="truncate">{children}</span>
            ) : (
              children
            )}
            {description && (
              <span className="text-[10px] text-slate-400 font-normal truncate mt-0.5">
                {description}
              </span>
            )}
          </div>
        </div>

        {endContent && (
          <div className="shrink-0 flex items-center justify-center ml-2 text-slate-400">
            {endContent}
          </div>
        )}
      </div>

      {showDivider && (
        <div className="my-1 border-t border-slate-200/60 w-full" role="separator" />
      )}
    </React.Fragment>
  );
}

export function DropdownSection({ children, title, showDivider = false, className = '' }) {
  return (
    <div className={`flex flex-col gap-0.5 ${className}`}>
      {title && (
        <span className="px-3 pt-1.5 pb-1 text-[9.5px] font-extrabold uppercase tracking-wider text-slate-400">
          {title}
        </span>
      )}
      {children}
      {showDivider && <div className="my-1 border-t border-slate-200/60 w-full" />}
    </div>
  );
}
