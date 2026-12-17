import React, { useState } from 'react';
import { Shield, Radio, X, Server, Sparkles, Globe, Database, Moon, Sun, LogOut, Settings, ChevronRight } from 'lucide-react';
import {
  Navbar as HeroNavbar,
  NavbarBrand,
  NavbarContent,
  NavbarItem,
  Chip,
  Switch,
  Dropdown,
  DropdownTrigger,
  DropdownMenu,
  DropdownItem,
  Avatar,
} from '@heroui/react';
import { AnimatedShinyText } from './magicui';

const APIS = [
  { name: 'FastAPI Core Server',     url: 'localhost:8000/api',         type: 'REST + ML Ensemble',       status: 'Online',  icon: Server,    accent: '#059669' },
  { name: 'Groq LLM Reasoning',      url: 'Llama-3.3-70b-versatile',    type: 'Autonomous AI Synthesis', status: 'Active',  icon: Sparkles,  accent: '#7c3aed' },
  { name: 'VirusTotal v3',           url: 'virustotal.com/api/v3',       type: '70+ Security Vendors',    status: 'Active',  icon: Shield,    accent: '#6366f1' },
  { name: 'Google Safe Browsing v4', url: 'safebrowsing.googleapis.com', type: 'Real-Time Malware Feeds', status: 'Active',  icon: Globe,     accent: '#0284c7' },
  { name: 'pHash Visual Engine',     url: '64-Bit Brand Vault',          type: 'Perceptual Hash Matcher', status: 'Online',  icon: Database,  accent: '#d97706' },
];

export default function Navbar({
  isDark = false,
  onToggleDark,
  onLogout,
  onOpenAccountSettings,
  userCredentials,
  activePageLabel = 'URL & Vision Inspector',
}) {
  const [showModal, setShowModal] = useState(false);

  const activeEmail = userCredentials?.email || 'analyst@defense.ai';

  // Generate a clean capitalized username variant from the input (or fallback to 'Active Analyst')
  const computeDisplayName = (emailStr) => {
    if (!emailStr) return 'Active Analyst';
    if (emailStr.toLowerCase() === 'tejaswibn.992005@gmail.com') {
      return 'Tejaswi B N';
    }
    const namePart = emailStr.split('@')[0];
    if (!namePart) return 'Active Analyst';
    const cleaned = namePart.replace(/[0-9]/g, ' ').replace(/[._-]+/g, ' ').trim();
    const parts = (cleaned || namePart).split(/\s+/).filter(Boolean);
    if (parts.length === 0) return 'Active Analyst';
    return parts.map((w) => w.charAt(0).toUpperCase() + w.slice(1).toLowerCase()).join(' ');
  };

  const displayName = computeDisplayName(activeEmail);

  return (
    <>
      <HeroNavbar
        isBordered
        className="!rounded-none border-b transition-colors duration-200"
        style={{
          background: 'var(--neo-surface)',
          borderColor: 'var(--border)',
        }}
      >
        {/* ── Top Left: Brand Logo & Active Page Breadcrumb ── */}
        <div className="flex items-center gap-3 min-w-0">
          <NavbarBrand
            onClick={() => window.location.reload()}
            className="cursor-pointer"
            title="Reload Dashboard"
          >
            <div
              className="flex items-center justify-center shrink-0"
              style={{
                width: 36,
                height: 36,
                color: '#4f46e5',
                borderRadius: '10px',
                border: '1px solid rgba(79, 70, 229, 0.2)',
                background: isDark ? 'rgba(79, 70, 229, 0.16)' : 'rgba(79, 70, 229, 0.08)',
              }}
            >
              <Shield size={19} strokeWidth={2.3} />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 style={{ fontFamily: "'Inter', sans-serif", fontWeight: 700, fontSize: '15px', color: 'var(--neo-text-main)', lineHeight: 1.15 }}>
                  Phishing &amp; Spam Defense
                </h1>
              </div>
              <div style={{ fontSize: '11px', lineHeight: 1.1, marginTop: 2, fontWeight: 500 }}>
                <AnimatedShinyText shimmerWidth={120} className="inline-block">
                  Multi-Modal Threat Engine · Groq AI · Threat Intel
                </AnimatedShinyText>
              </div>
            </div>
          </NavbarBrand>

          <div className="hidden lg:flex items-center gap-1.5 pl-3 ml-1 border-l" style={{ borderColor: 'var(--border)' }}>
            <span style={{ fontSize: '12px', color: 'var(--neo-text-muted)', fontWeight: 500 }}>Console</span>
            <ChevronRight size={13} style={{ color: 'var(--neo-text-faint)' }} />
            <span
              className="px-2.5 py-0.5 rounded-md text-[12px] font-semibold"
              style={{
                color: isDark ? '#a5b4fc' : '#4f46e5',
                background: isDark ? 'rgba(79, 70, 229, 0.16)' : 'rgba(79, 70, 229, 0.08)',
              }}
            >
              {activePageLabel}
            </span>
          </div>
        </div>

        {/* ── Top Right: HeroUI Semantic Chips & Functional Theme Toggle ── */}
        <NavbarContent justify="end">
          {/* HeroUI Semantic Chip: All Systems Online */}
          <NavbarItem>
            <Chip
              variant="flat"
              color="success"
              size="sm"
              startContent={
                <span
                  className="neo-dot"
                  style={{ background: '#059669', color: '#059669', width: 6, height: 6 }}
                />
              }
            >
              All Systems Online
            </Chip>
          </NavbarItem>

          {/* HeroUI Semantic Chip: API Status (Clickable trigger for threat feeds modal) */}
          <NavbarItem>
            <Chip
              variant="flat"
              color="primary"
              size="sm"
              onClick={() => setShowModal(true)}
              className="cursor-pointer hover:shadow-sm"
              startContent={<Radio size={12} className="animate-soft-pulse text-indigo-600" />}
            >
              API Status
            </Chip>
          </NavbarItem>

          {/* HeroUI Functional Dark/Light Mode Toggle Switch with Matching Soft Border Accent */}
          <NavbarItem>
            <div
              className="flex items-center gap-1.5 px-2.5 py-1 rounded-full transition-all"
              style={{
                background: 'rgba(99, 102, 241, 0.08)',
                border: '1px solid rgba(99, 102, 241, 0.22)',
                boxShadow: '0 1px 2px rgba(155, 140, 190, 0.08)',
              }}
            >
              <Switch
                isSelected={isDark}
                onValueChange={onToggleDark}
                size="sm"
                color="primary"
                ariaLabel="Toggle Dark/Light Mode"
                startContent={<Moon size={10} className="text-slate-500" />}
                endContent={<Sun size={10} className="text-amber-500" />}
                thumbIcon={({ isSelected }) =>
                  isSelected ? (
                    <Moon size={11} className="text-indigo-600" />
                  ) : (
                    <Sun size={11} className="text-amber-500" />
                  )
                }
              />
            </div>
          </NavbarItem>

          {/* HeroUI Dropdown User Profile Avatar */}
          <NavbarItem>
            <Dropdown placement="bottom-end">
              <DropdownTrigger>
                <Avatar
                  isBordered
                  color="primary"
                  size="md"
                  name={displayName}
                  className="transition-transform duration-200 hover:scale-105 active:scale-95 shadow-sm"
                />
              </DropdownTrigger>
              <DropdownMenu ariaLabel="User Actions" variant="flat" className="w-64">
                {/* Item 1: Header/Static User Profile Info */}
                <DropdownItem
                  key="profile"
                  isReadOnly
                  showDivider
                  className="h-auto py-2.5 opacity-100 cursor-default"
                >
                  <p className="text-[10px] font-extrabold uppercase tracking-wider text-slate-400">Signed in as</p>
                  <p className="font-extrabold text-[13.5px] text-slate-800 leading-tight mt-0.5">{displayName}</p>
                  <p className="font-mono text-[11px] text-slate-500 truncate mt-0.5">{userCredentials?.email || activeEmail}</p>
                </DropdownItem>

                {/* Item 2: Account Settings */}
                <DropdownItem
                  key="settings"
                  startContent={<Settings size={16} className="text-slate-500" />}
                  onPress={onOpenAccountSettings}
                  onClick={onOpenAccountSettings}
                  showDivider
                >
                  Account Settings
                </DropdownItem>

                {/* Item 3: Dedicated Log Out Action Block */}
                <DropdownItem
                  key="logout"
                  color="danger"
                  startContent={<LogOut size={16} className="text-red-500" />}
                  onPress={onLogout}
                  onClick={onLogout}
                  className="text-red-600 font-bold"
                >
                  Log Out
                </DropdownItem>
              </DropdownMenu>
            </Dropdown>
          </NavbarItem>
        </NavbarContent>
      </HeroNavbar>

      {/* ── Connected Threat Intelligence Engines Modal ── */}
      {showModal && (
        <div
          className="fixed inset-0 flex items-center justify-center z-50 animate-fade-in"
          style={{ background: 'rgba(24, 28, 46, 0.35)', backdropFilter: 'blur(6px)' }}
          onClick={() => setShowModal(false)}
        >
          <div
            className="neo-card animate-fade-in"
            style={{
              width: '100%',
              maxWidth: 520,
              padding: '24px',
              margin: '0 16px',
              borderRadius: '18px',
            }}
            onClick={e => e.stopPropagation()}
          >
            {/* Modal Header */}
            <div className="flex items-center justify-between mb-4 pb-3" style={{ borderBottom: '1px solid var(--border)' }}>
              <div className="flex items-center gap-3">
                <div
                  className="neo-card-sm flex items-center justify-center"
                  style={{ width: 40, height: 40, color: '#6366f1', borderRadius: '14px', background: 'rgba(99, 102, 241, 0.1)' }}
                >
                  <Server size={18} />
                </div>
                <div>
                  <h3 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '16px', color: '#181c2e' }}>
                    Connected Threat Intelligence Engines
                  </h3>
                  <p style={{ fontSize: '11px', color: '#626983' }}>5 active multi-modal defense connectors</p>
                </div>
              </div>
              <button
                onClick={() => setShowModal(false)}
                className="neo-btn flex items-center justify-center"
                style={{ width: 32, height: 32, color: '#626983', borderRadius: '10px' }}
              >
                <X size={15} />
              </button>
            </div>

            {/* API Service Cards */}
            <div className="flex flex-col gap-2.5">
              {APIS.map((api, idx) => {
                const Icon = api.icon;
                return (
                  <div
                    key={idx}
                    className="neo-inset p-3 flex items-center justify-between"
                    style={{ background: 'var(--neo-inset-bg)', borderRadius: '12px' }}
                  >
                    <div className="flex items-center gap-3">
                      <div
                        className="neo-card-xs flex items-center justify-center shrink-0"
                        style={{ width: 34, height: 34, color: api.accent, borderRadius: '10px', background: `${api.accent}12` }}
                      >
                        <Icon size={16} />
                      </div>
                      <div>
                        <span style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '13px', color: '#181c2e', display: 'block' }}>
                          {api.name}
                        </span>
                        <span style={{ fontSize: '10.5px', color: '#626983', fontFamily: "'JetBrains Mono', monospace" }}>
                          {api.url} · {api.type}
                        </span>
                      </div>
                    </div>
                    <Chip
                      variant="flat"
                      size="sm"
                      style={{
                        fontSize: '10px',
                        fontWeight: 800,
                        color: api.accent,
                        background: `${api.accent}14`,
                        border: `1px solid ${api.accent}30`,
                      }}
                    >
                      {api.status}
                    </Chip>
                  </div>
                );
              })}
            </div>

            <div className="mt-4 pt-3 flex items-center justify-between" style={{ borderTop: '1px solid rgba(185, 170, 220, 0.35)' }}>
              <span style={{ fontSize: '11px', color: '#626983', fontWeight: 500 }}>
                All endpoints active &amp; responding &lt;120ms
              </span>
              <button
                onClick={() => setShowModal(false)}
                className="neo-btn-primary px-4 py-1.5 text-xs"
                style={{ fontSize: '11.5px', borderRadius: '10px' }}
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
