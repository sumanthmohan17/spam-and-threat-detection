import React, { useState, useEffect, lazy, Suspense } from 'react';
import { Link, Mail, ShieldCheck, Activity, BookOpen, User } from 'lucide-react';
import Navbar from './components/Navbar';
import ErrorBoundary from './components/ErrorBoundary';
import { Dock, DockIcon } from './components/magicui';
import { fetchCurrentUser, logoutUser } from './services/api';

const LoginGateway = lazy(() => import('./components/LoginGateway'));
const UrlVisionInspector = lazy(() => import('./components/UrlVisionInspector'));
const EmailInspector = lazy(() => import('./components/EmailInspector'));
const BrandVault = lazy(() => import('./components/BrandVault'));
const TelemetryOverview = lazy(() => import('./components/TelemetryOverview'));
const DefenseGuide = lazy(() => import('./components/DefenseGuide'));
const AccountSettings = lazy(() => import('./components/AccountSettings'));

/**
 * Isolated Tab Architecture Registry
 * Lazy-loaded 5-View Command Center Architecture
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
  telemetry: {
    id: 'telemetry',
    label: 'Telemetry & Scan History',
    icon: Activity,
    component: TelemetryOverview,
  },
  guide: {
    id: 'guide',
    label: 'Threat Guide & Extension',
    icon: BookOpen,
    component: DefenseGuide,
  },
  account: {
    id: 'account',
    label: 'Account Settings',
    icon: User,
    component: AccountSettings,
  },
};

const SIDEBAR_ITEMS = [
  { id: 'url',       label: 'URL & Vision',        icon: Link },
  { id: 'email',     label: 'Email & Links',       icon: Mail },
  { id: 'brand',     label: 'Brand Vault',         icon: ShieldCheck },
  { id: 'telemetry', label: 'Telemetry & History', icon: Activity },
  { id: 'guide',     label: 'Guide & Extension',   icon: BookOpen },
];

function getStoredToken() {
  try {
    return localStorage.getItem('auth_token') || sessionStorage.getItem('auth_token') || null;
  } catch {
    return null;
  }
}

function clearStoredSession() {
  try {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('auth_user');
    sessionStorage.removeItem('auth_token');
    sessionStorage.removeItem('auth_user');
  } catch {}
}

export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isCheckingAuth, setIsCheckingAuth] = useState(() => Boolean(getStoredToken()));
  const [userCredentials, setUserCredentials] = useState(() => {
    try {
      const saved = localStorage.getItem('auth_user') || sessionStorage.getItem('auth_user');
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
    const token = getStoredToken();
    if (!token) {
      setIsCheckingAuth(false);
      return;
    }
    let cancelled = false;
    const controller = new AbortController();
    fetchCurrentUser(token, controller.signal)
      .then((res) => {
        if (cancelled) return;
        if (res && res.authenticated) {
          setUserCredentials({
            email: res.email,
            user_id: res.user_id ?? null,
            created_at: res.created_at ?? null,
            session_expires_at: res.session_expires_at ?? null,
          });
          setIsAuthenticated(true);
        } else {
          clearStoredSession();
          setIsAuthenticated(false);
        }
      })
      .catch((err) => {
        if (cancelled || err?.name === 'CanceledError' || err?.code === 'ERR_CANCELED') return;
        clearStoredSession();
        setIsAuthenticated(false);
      })
      .finally(() => {
        if (!cancelled) {
          setIsCheckingAuth(false);
        }
      });
    return () => {
      cancelled = true;
      controller.abort();
    };
  }, []);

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

  const handleToggleDark = (nextDark) => {
    setIsDark(Boolean(nextDark));
  };

  if (isCheckingAuth) {
    return (
      <div
        className="h-screen flex items-center justify-center text-sm font-semibold"
        style={{ background: 'var(--neo-bg)', color: 'var(--neo-text-muted)' }}
      >
        Verifying session...
      </div>
    );
  }

  // If not authenticated, display Login Gateway screen
  if (!isAuthenticated) {
    return (
      <Suspense fallback={<div className="h-screen flex items-center justify-center text-sm text-slate-500">Loading...</div>}>
        <LoginGateway
          onLogin={(creds) => {
            if (creds) {
              const userObj = { email: creds.email, role: creds.role || 'Security Analyst' };
              setUserCredentials(userObj);
              clearStoredSession();
              try {
                const storage = creds.rememberMe ? localStorage : sessionStorage;
                if (creds.token) {
                  storage.setItem('auth_token', creds.token);
                }
                storage.setItem('auth_user', JSON.stringify(userObj));
              } catch (e) {
                console.error('Session persist error:', e);
              }
            }
            setIsAuthenticated(true);
          }}
          isDark={isDark}
          onToggleDark={handleToggleDark}
        />
      </Suspense>
    );
  }

  const currentTab = TAB_REGISTRY[activeTab] || TAB_REGISTRY.url;
  const ActiveComponent = currentTab.component;

  const handleLogout = async () => {
    const token = getStoredToken();
    clearStoredSession();
    setIsAuthenticated(false);
    try {
      await logoutUser(token);
    } catch (e) {
      console.error('Logout error:', e);
    }
  };

  return (
    <div
      className="h-screen flex flex-col overflow-hidden transition-colors duration-200"
      style={{ background: 'var(--neo-bg)', color: 'var(--neo-text-main)', fontFamily: "'Inter', sans-serif" }}
    >
      {/* ── Enterprise Top Context Header ── */}
      <Navbar
        isDark={isDark}
        onToggleDark={handleToggleDark}
        onLogout={handleLogout}
        onOpenAccountSettings={() => setActiveTab('account')}
        userCredentials={userCredentials}
        activePageLabel={currentTab.label}
      />

      {/* ── Body Container: Magic UI Vertical Dock + Enterprise Workspace ── */}
      <div className="flex-1 flex w-full min-h-0 overflow-hidden relative">
        {/* Layout Bounding Anchor Column (Fixed 84px width prevents floating dock from overlapping cards) */}
        <div className="w-[84px] shrink-0 relative select-none" style={{ minWidth: 84 }}>
          {/* Magic UI Magnification Vertical Dock */}
          <aside
            className="fixed left-4 top-1/2 -translate-y-1/2 z-30 select-none py-3.5 px-2 flex flex-col items-center justify-center"
            style={{
              height: 'fit-content',
              background: 'var(--neo-surface)',
              borderRadius: '22px',
              border: '1px solid var(--border)',
              boxShadow: isDark
                ? '0 12px 32px rgba(0, 0, 0, 0.55)'
                : '0 8px 24px rgba(15, 23, 42, 0.08), 0 1px 3px rgba(15, 23, 42, 0.04)',
            }}
          >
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
                        type="button"
                        onClick={() => setActiveTab(item.id)}
                        aria-label={item.label}
                        className="w-full h-full relative flex items-center justify-center rounded-2xl transition-colors duration-150 cursor-pointer"
                        style={{
                          background: active
                            ? '#4f46e5'
                            : isDark
                            ? 'rgba(30, 41, 59, 0.55)'
                            : '#f1f5f9',
                          color: active ? '#ffffff' : 'var(--neo-text-muted)',
                          border: active
                            ? '1px solid #4338ca'
                            : '1px solid var(--border)',
                          boxShadow: active
                            ? '0 4px 12px rgba(79, 70, 229, 0.35)'
                            : 'none',
                        }}
                      >
                        <Icon size={20} strokeWidth={active ? 2.3 : 2} className="shrink-0" />
                        {active && (
                          <span
                            className="absolute -left-1.5 w-1 h-3 rounded-full"
                            style={{ background: '#4f46e5' }}
                          />
                        )}
                      </button>
                    </DockIcon>

                    {/* Floating Tooltip on Hover */}
                    <div
                      className="absolute left-16 px-3 py-1.5 rounded-lg opacity-0 pointer-events-none group-hover:opacity-100 group-hover:translate-x-1 transition-all duration-150 z-50 whitespace-nowrap border"
                      style={{
                        background: isDark ? '#0f172a' : '#0f172a',
                        borderColor: isDark ? 'rgba(255, 255, 255, 0.12)' : 'rgba(15, 23, 42, 0.2)',
                        color: '#ffffff',
                        fontSize: '12px',
                        fontWeight: 600,
                        boxShadow: '0 8px 20px rgba(15, 23, 42, 0.22)',
                      }}
                    >
                      {item.label}
                    </div>
                  </div>
                );
              })}
            </Dock>

            {/* Bottom Dock Status Dot: DEA Online */}
            <div className="mt-2.5 pt-2 border-t flex flex-col items-center gap-1 w-full" style={{ borderColor: 'var(--border)' }}>
              <span
                className="neo-dot shrink-0"
                style={{ background: '#059669', color: '#059669', width: 6, height: 6 }}
                title="Defense Engine Active"
              />
              <span
                style={{
                  fontSize: '8.5px',
                  fontWeight: 700,
                  color: 'var(--neo-text-faint)',
                  fontFamily: "'JetBrains Mono', monospace",
                  letterSpacing: '0.04em',
                }}
              >
                DEA
              </span>
            </div>
          </aside>
        </div>

        {/* Main View Area */}
        <main
          className="flex-1 min-w-0 h-full overflow-hidden relative"
          style={{ padding: '18px 24px 18px 10px' }}
        >
          <div className="w-full h-full">
            {/* Fault-isolated Error Boundary per view prevents global crashes */}
            <ErrorBoundary key={activeTab} viewName={currentTab.label}>
              <Suspense fallback={<div className="w-full h-full flex items-center justify-center text-xs text-slate-400">Loading module...</div>}>
                <ActiveComponent
                  onNavigate={setActiveTab}
                  userCredentials={userCredentials}
                  onBack={() => setActiveTab('url')}
                  onLogout={handleLogout}
                />
              </Suspense>
            </ErrorBoundary>
          </div>
        </main>
      </div>

      {/* ── Crisp Enterprise Status Footer ── */}
      <footer
        className="shrink-0 flex items-center justify-between px-6 border-t transition-colors duration-200"
        style={{
          height: '34px',
          background: 'var(--neo-surface)',
          borderColor: 'var(--border)',
        }}
      >
        <div className="flex items-center gap-2">
          <span
            className="neo-dot"
            style={{ background: '#059669', color: '#059669', width: 7, height: 7 }}
          />
          <span style={{ fontSize: '11.5px', fontWeight: 700, color: 'var(--neo-text-main)' }}>
            Unified Phishing &amp; Email Spam Threat Detection System
          </span>
          <span style={{ fontSize: '10px', color: 'var(--neo-text-faint)' }}>·</span>
          <span style={{ fontSize: '11px', color: 'var(--neo-text-muted)', fontWeight: 500 }}>Autonomous Defense Operational</span>
        </div>
      </footer>
    </div>
  );
}
