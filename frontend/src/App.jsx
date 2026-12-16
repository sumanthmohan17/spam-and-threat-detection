import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Link, Mail, ShieldCheck } from 'lucide-react';
import Navbar from './components/Navbar';
import ErrorBoundary from './components/ErrorBoundary';
import LoginGateway from './components/LoginGateway';
import UrlVisionInspector from './components/UrlVisionInspector';
import EmailInspector from './components/EmailInspector';
import BrandVault from './components/BrandVault';
import { Dock, DockIcon } from './components/magicui';

/**
 * Isolated Tab Architecture Registry
 * Contracted 3-View Architecture (Telemetry completely purged)
 */
const TAB_REGISTRY = {
  url: {
    id: 'url',
    label: 'URL & Vision Inspector',
    icon: Link,
    component: UrlVisionInspector,
  },
  email: {
    id: 'email',
    label: 'Email & Links Inspector',
    icon: Mail,
    component: EmailInspector,
  },
  brand: {
    id: 'brand',
    label: 'Brand Vault Catalog',
    icon: ShieldCheck,
    component: BrandVault,
  },
};

const SIDEBAR_ITEMS = [
  { id: 'url',   label: 'URL & Vision',  icon: Link },
  { id: 'email', label: 'Email & Links', icon: Mail },
  { id: 'brand', label: 'Brand Vault',   icon: ShieldCheck },
];

export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(() => {
    try {
      return Boolean(localStorage.getItem('auth_token'));
    } catch {
      return false;
    }
  });
  const [userCredentials, setUserCredentials] = useState(() => {
    try {
      const saved = localStorage.getItem('auth_user');
      return saved ? JSON.parse(saved) : { email: 'analyst@defense.ai', role: 'Security Analyst' };
    } catch {
      return { email: 'analyst@defense.ai', role: 'Security Analyst' };
    }
  });
  const [activeTab, setActiveTab] = useState('url');
  const [isDark, setIsDark] = useState(() => {
    try {
      const saved = localStorage.getItem('theme');
      if (saved) return saved === 'dark';
      return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
    } catch {
      return false;
    }
  });

  useEffect(() => {
    try {
      if (isDark) {
        document.documentElement.classList.add('dark');
        localStorage.setItem('theme', 'dark');
      } else {
        document.documentElement.classList.remove('dark');
        localStorage.setItem('theme', 'light');
      }
    } catch (e) {
      console.error('Failed to sync theme', e);
    }
  }, [isDark]);

  const [isSidebarExpanded, setIsSidebarExpanded] = useState(false);

  const handleToggleDark = (nextDark) => {
    setIsDark(Boolean(nextDark));
  };

  // If not authenticated, display strictly the mock Login Gateway screen
  if (!isAuthenticated) {
    return (
      <LoginGateway
        onLogin={(creds) => {
          if (creds) {
            setUserCredentials(creds);
            if (creds.rememberMe) {
              try {
                localStorage.setItem('auth_token', 'session_active');
                localStorage.setItem('auth_user', JSON.stringify({ email: creds.email, role: creds.role }));
              } catch (e) {
                console.error('Session persist error:', e);
              }
            }
          }
          setIsAuthenticated(true);
        }}
        isDark={isDark}
        onToggleDark={handleToggleDark}
      />
    );
  }

  const currentTab = TAB_REGISTRY[activeTab] || TAB_REGISTRY.url;
  const ActiveComponent = currentTab.component;

  const handleLogout = () => {
    try {
      localStorage.removeItem('auth_token');
      localStorage.removeItem('auth_user');
    } catch (e) {
      console.error('Logout error:', e);
    }
    setIsAuthenticated(false);
  };

  return (
    <div
      className="h-screen flex flex-col overflow-hidden transition-colors duration-200"
      style={{ background: 'var(--neo-bg)', color: 'var(--neo-text-main)', fontFamily: "'Inter', sans-serif" }}
    >
      {/* ── Upper Header (HeroUI Component Layout) ── */}
      <Navbar
        isDark={isDark}
        onToggleDark={handleToggleDark}
        onLogout={handleLogout}
        userCredentials={userCredentials}
      />

      {/* ── Body Container: Floating Vertical Dock Sidebar + Workspace ── */}
      <div className="flex-1 flex w-full min-h-0 overflow-hidden relative">
        {/* Layout Bounding Anchor Column (Fixed 76px width prevents neighboring workspace from shifting) */}
        <div className="w-[76px] shrink-0 relative select-none" style={{ minWidth: 76 }}>
          {/* Magic UI Magnification Vertical Dock */}
          <aside
            className="fixed left-4 top-1/2 -translate-y-1/2 z-30 select-none py-3.5 px-2 flex flex-col items-center justify-center"
            style={{
              height: 'fit-content',
              background: 'var(--neo-surface)',
              borderRadius: '26px',
              border: isDark ? '1px solid rgba(255, 255, 255, 0.08)' : '1px solid rgba(255, 255, 255, 0.98)',
              boxShadow: isDark
                ? '0 12px 36px rgba(0, 0, 0, 0.65), 0 0 1px rgba(255, 255, 255, 0.1)'
                : '0 12px 36px rgba(155, 140, 190, 0.28), 0 2px 8px rgba(255, 255, 255, 0.9)',
            }}
          >
            {/* Magic UI Dynamic Magnification Dock Container */}
            <Dock
              orientation="vertical"
              magnification={54}
              distance={120}
              className="gap-2.5 items-center w-full"
            >
              {SIDEBAR_ITEMS.map((item) => {
                const active = activeTab === item.id;
                const Icon = item.icon;
                return (
                  <div key={item.id} className="relative group flex items-center justify-center">
                    <DockIcon size={44} magnification={54}>
                      <button
                        onClick={() => setActiveTab(item.id)}
                        aria-label={item.label}
                        className="w-full h-full relative flex items-center justify-center rounded-2xl transition-colors duration-150 cursor-pointer"
                        style={{
                          background: active
                            ? 'linear-gradient(135deg, #6366f1 0%, #4f46e5 100%)'
                            : isDark
                            ? 'rgba(30, 41, 59, 0.4)'
                            : 'rgba(99, 102, 241, 0.05)',
                          color: active ? '#ffffff' : isDark ? '#94a3b8' : '#626983',
                          border: active
                            ? '1px solid rgba(255, 255, 255, 0.25)'
                            : isDark
                            ? '1px solid rgba(255, 255, 255, 0.05)'
                            : '1px solid rgba(99, 102, 241, 0.1)',
                          boxShadow: active
                            ? '0 6px 18px rgba(99, 102, 241, 0.45), inset 0 1px 1px rgba(255, 255, 255, 0.4)'
                            : 'none',
                        }}
                      >
                        <Icon size={20} strokeWidth={active ? 2.4 : 2} className="shrink-0" />

                        {/* Active Dot Pip */}
                        {active && (
                          <span
                            className="absolute -left-1.5 w-1 h-3 rounded-full"
                            style={{
                              background: '#818cf8',
                              boxShadow: '0 0 8px #6366f1',
                            }}
                          />
                        )}
                      </button>
                    </DockIcon>

                    {/* Glassmorphic Animated Tooltip on Hover */}
                    <div
                      className="absolute left-16 px-3 py-1.5 rounded-xl opacity-0 pointer-events-none group-hover:opacity-100 group-hover:translate-x-1 transition-all duration-200 z-50 whitespace-nowrap shadow-xl border backdrop-blur-md"
                      style={{
                        background: isDark ? 'rgba(15, 23, 42, 0.95)' : 'rgba(24, 28, 46, 0.92)',
                        borderColor: isDark ? 'rgba(255, 255, 255, 0.1)' : 'rgba(255, 255, 255, 0.15)',
                        color: '#ffffff',
                        fontSize: '11px',
                        fontFamily: "'Nunito', sans-serif",
                        fontWeight: 700,
                        boxShadow: '0 8px 20px rgba(0, 0, 0, 0.35)',
                      }}
                    >
                      {item.label}
                    </div>
                  </div>
                );
              })}
            </Dock>

            {/* Bottom Dock Status Dot: DEA Online */}
            <div className="mt-2.5 pt-2 border-t border-slate-200/50 dark:border-slate-800/80 flex flex-col items-center gap-1">
              <span
                className="neo-dot shrink-0"
                style={{ background: '#059669', color: '#059669', width: 6, height: 6 }}
                title="Defense Engine Active"
              />
              <span
                style={{
                  fontSize: '8px',
                  fontWeight: 800,
                  color: isDark ? '#64748b' : '#94a3b8',
                  fontFamily: "'JetBrains Mono', monospace",
                  letterSpacing: '0.04em',
                }}
              >
                DEA
              </span>
            </div>
          </aside>
        </div>

      {/* Main View Area: Fixed view container housing the active component's scroll canvas */}
      <main
        className="flex-1 min-w-0 h-full overflow-hidden relative"
        style={{ padding: '16px 24px 20px 8px' }}
      >
        <div className="w-full h-full">
          {/* Fault-isolated Error Boundary per view prevents global crashes */}
          <ErrorBoundary key={activeTab} viewName={currentTab.label}>
            <ActiveComponent />
          </ErrorBoundary>
        </div>
      </main>
    </div>

      {/* ── Tactile Status Footer ── */}
      <footer
        className="shrink-0 flex items-center justify-between px-6 transition-colors duration-200"
        style={{
          height: '36px',
          background: 'var(--neo-surface)',
          borderTop: isDark ? '1px solid rgba(255, 255, 255, 0.08)' : '1px solid rgba(255, 255, 255, 0.95)',
          boxShadow: isDark ? '0 -2px 10px rgba(0, 0, 0, 0.4)' : '0 -2px 8px rgba(155, 140, 190, 0.14)',
        }}
      >
        <div className="flex items-center gap-2">
          <span
            className="neo-dot"
            style={{ background: '#059669', color: '#059669', width: 7, height: 7 }}
          />
          <span style={{ fontSize: '11px', fontWeight: 800, color: 'var(--neo-text-main)', fontFamily: "'Nunito', sans-serif" }}>
            Unified Phishing &amp; Email Spam Threat Detection System
          </span>
          <span style={{ fontSize: '10px', color: 'var(--neo-text-faint)' }}>·</span>
          <span style={{ fontSize: '10.5px', color: 'var(--neo-text-muted)', fontWeight: 600 }}>Autonomous Defense Operational</span>
        </div>
        <span style={{ fontSize: '10.5px', color: 'var(--neo-text-muted)', fontFamily: "'JetBrains Mono', monospace", fontWeight: 700 }}>
          Malnad College of Engineering · CSE · 2025–2026
        </span>
      </footer>
    </div>
  );
}
