import React, { useState, useEffect } from 'react';
import { User, Mail, Calendar, Clock, CheckCircle2, ArrowLeft, LogOut, KeyRound, Hash } from 'lucide-react';
import { fetchCurrentUser } from '../services/api';

function computeDisplayName(emailStr) {
  if (!emailStr) return 'Active Operator';
  const namePart = emailStr.split('@')[0];
  if (!namePart) return 'Active Operator';
  const cleaned = namePart.replace(/[0-9]/g, ' ').replace(/[._-]+/g, ' ').trim();
  const parts = (cleaned || namePart).split(/\s+/).filter(Boolean);
  if (parts.length === 0) return 'Active Operator';
  return parts.map((w) => w.charAt(0).toUpperCase() + w.slice(1).toLowerCase()).join(' ');
}

function formatUnixTimestamp(ts) {
  if (!ts || typeof ts !== 'number') return 'Available on active session';
  try {
    return new Date(ts * 1000).toLocaleString(undefined, {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  } catch {
    return 'Unavailable';
  }
}

export default function AccountSettings({ userCredentials, onBack, onLogout }) {
  const [accountInfo, setAccountInfo] = useState(() => ({
    email: userCredentials?.email || '',
    user_id: userCredentials?.user_id ?? null,
    created_at: userCredentials?.created_at ?? null,
    session_expires_at: userCredentials?.session_expires_at ?? null,
  }));
  const [loading, setLoading] = useState(true);

  const isPersistent = (() => {
    try {
      return Boolean(localStorage.getItem('auth_token'));
    } catch {
      return false;
    }
  })();

  useEffect(() => {
    let cancelled = false;
    let token = null;
    try {
      token = localStorage.getItem('auth_token') || sessionStorage.getItem('auth_token');
    } catch {}

    if (!token) {
      setLoading(false);
      return;
    }

    const controller = new AbortController();
    fetchCurrentUser(token, controller.signal)
      .then((res) => {
        if (cancelled || !res?.authenticated) return;
        setAccountInfo({
          email: res.email || userCredentials?.email || '',
          user_id: res.user_id ?? null,
          created_at: res.created_at ?? null,
          session_expires_at: res.session_expires_at ?? null,
        });
      })
      .catch(() => {})
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
      controller.abort();
    };
  }, [userCredentials?.email]);

  const displayName = computeDisplayName(accountInfo.email);

  const details = [
    {
      label: 'Display Name',
      value: displayName,
      icon: User,
      accent: '#6366f1',
    },
    {
      label: 'Email Address',
      value: accountInfo.email || 'Not available',
      icon: Mail,
      accent: '#4f46e5',
      mono: true,
    },
    {
      label: 'Account ID',
      value: accountInfo.user_id !== null && accountInfo.user_id !== undefined ? `#${accountInfo.user_id}` : loading ? 'Loading...' : 'Active',
      icon: Hash,
      accent: '#7c3aed',
      mono: true,
    },
    {
      label: 'Account Status',
      value: 'Email Verified & Active',
      icon: CheckCircle2,
      accent: '#059669',
    },
    {
      label: 'Member Since',
      value: loading && !accountInfo.created_at ? 'Loading...' : formatUnixTimestamp(accountInfo.created_at),
      icon: Calendar,
      accent: '#0284c7',
    },
    {
      label: 'Session Expires',
      value: loading && !accountInfo.session_expires_at ? 'Loading...' : formatUnixTimestamp(accountInfo.session_expires_at),
      icon: Clock,
      accent: '#d97706',
    },
  ];

  return (
    <div className="w-full h-full overflow-y-auto thin-scrollbar flex flex-col gap-4 pr-1.5 pb-4">
      {/* Header */}
      <div className="flex items-center justify-between gap-4 shrink-0 px-0.5">
        <div className="flex items-center gap-3">
          <div
            className="neo-card-sm flex items-center justify-center shrink-0"
            style={{ width: 42, height: 42, borderRadius: '14px', color: '#6366f1', background: 'rgba(99, 102, 241, 0.1)' }}
          >
            <User size={20} strokeWidth={2.3} />
          </div>
          <div>
            <h2 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '18px', color: 'var(--neo-text-main, #181c2e)' }}>
              Account Settings
            </h2>
            <p style={{ fontSize: '13px', color: 'var(--neo-text-muted, #626983)' }}>
              Basic account details and current workstation session status.
            </p>
          </div>
        </div>

        {onBack && (
          <button
            type="button"
            onClick={onBack}
            className="neo-btn flex items-center gap-1.5 px-3.5 py-2 cursor-pointer"
            style={{ fontSize: '12.5px', fontWeight: 700, borderRadius: '12px' }}
          >
            <ArrowLeft size={14} />
            <span>Back to Console</span>
          </button>
        )}
      </div>

      {/* Main Profile Summary Card */}
      <div className="neo-card p-6 flex flex-col gap-5" style={{ borderRadius: '20px' }}>
        <div className="flex items-center justify-between gap-4 flex-wrap pb-4" style={{ borderBottom: '1px solid var(--border, rgba(185, 170, 220, 0.35))' }}>
          <div className="flex items-center gap-4 min-w-0">
            <div
              className="flex items-center justify-center shrink-0 font-extrabold text-white text-xl shadow-md"
              style={{
                width: 56,
                height: 56,
                borderRadius: '18px',
                background: 'linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%)',
              }}
            >
              {displayName.charAt(0).toUpperCase()}
            </div>
            <div className="min-w-0">
              <h3 className="truncate" style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 900, fontSize: '18px', color: 'var(--neo-text-main, #181c2e)' }}>
                {displayName}
              </h3>
              <p className="truncate" style={{ fontSize: '13px', fontFamily: "'JetBrains Mono', monospace", color: 'var(--neo-text-muted, #626983)' }}>
                {accountInfo.email}
              </p>
            </div>
          </div>

          <span
            className="px-3 py-1 rounded-full text-xs font-extrabold inline-flex items-center gap-1.5"
            style={{ color: '#059669', background: 'rgba(5, 150, 105, 0.12)' }}
          >
            <CheckCircle2 size={14} />
            Verified Account
          </span>
        </div>

        {/* Basic Account Information Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
          {details.map((item) => {
            const Icon = item.icon;
            return (
              <div
                key={item.label}
                className="neo-inset p-3.5 flex items-start gap-3"
                style={{ borderRadius: '14px' }}
              >
                <div
                  className="p-2 rounded-xl shrink-0"
                  style={{ background: `${item.accent}15`, color: item.accent }}
                >
                  <Icon size={16} />
                </div>
                <div className="min-w-0">
                  <p style={{ fontSize: '11px', fontWeight: 700, color: 'var(--neo-text-muted, #626983)', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                    {item.label}
                  </p>
                  <p
                    className="truncate mt-0.5"
                    style={{
                      fontSize: '13.5px',
                      fontWeight: 700,
                      color: 'var(--neo-text-main, #181c2e)',
                      fontFamily: item.mono ? "'JetBrains Mono', monospace" : "'Inter', sans-serif",
                    }}
                    title={String(item.value)}
                  >
                    {item.value}
                  </p>
                </div>
              </div>
            );
          })}
        </div>

        {/* Session Security & Sign Out Row */}
        <div
          className="neo-inset p-4 flex items-center justify-between gap-4 flex-wrap"
          style={{ borderRadius: '14px' }}
        >
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl shrink-0" style={{ background: 'rgba(99, 102, 241, 0.12)', color: '#6366f1' }}>
              <KeyRound size={16} />
            </div>
            <div>
              <p style={{ fontSize: '13px', fontWeight: 700, color: 'var(--neo-text-main, #181c2e)' }}>
                Session Storage: {isPersistent ? 'Persistent (Keep workstation session active)' : 'Temporary (Current browser session)'}
              </p>
              <p style={{ fontSize: '12px', color: 'var(--neo-text-muted, #626983)' }}>
                Credentials are protected with salted PBKDF2-HMAC-SHA256 hashing and server-verified session tokens.
              </p>
            </div>
          </div>

          {onLogout && (
            <button
              type="button"
              onClick={onLogout}
              className="flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-extrabold cursor-pointer transition-colors"
              style={{
                color: '#dc2626',
                background: 'rgba(220, 38, 38, 0.1)',
                border: '1px solid rgba(220, 38, 38, 0.25)',
              }}
            >
              <LogOut size={14} />
              <span>Log Out</span>
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
