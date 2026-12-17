import React, { useState, useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import { Shield, Mail, Lock, Eye, EyeOff, ArrowRight, ArrowLeft, KeyRound, RotateCcw, CheckCircle2 } from 'lucide-react';
import { Card, CardBody, Button, Input, Chip, Switch } from './heroui';
import { DotPattern, BorderBeam } from './magicui';
import { loginUser, registerUser, verifyRegistration, resendRegistrationVerification } from '../services/api';

export default function LoginGateway({ onLogin, isDark = false, onToggleDark }) {
  const [userId, setUserId] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [isSignUp, setIsSignUp] = useState(false);
  const [rememberMe, setRememberMe] = useState(true);

  // 'credentials' | 'verify-email'
  const [step, setStep] = useState('credentials');
  const [otpDigits, setOtpDigits] = useState(['', '', '', '', '', '']);
  const [countdown, setCountdown] = useState(60);
  const [isResending, setIsResending] = useState(false);
  const [infoMsg, setInfoMsg] = useState('');

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');
  const digitInputRefs = useRef([]);

  useEffect(() => {
    let timer = null;
    if (step === 'verify-email' && countdown > 0) {
      timer = setInterval(() => {
        setCountdown((prev) => prev - 1);
      }, 1000);
    }
    return () => {
      if (timer) clearInterval(timer);
    };
  }, [step, countdown]);

  useEffect(() => {
    if (step === 'verify-email') {
      setTimeout(() => {
        digitInputRefs.current[0]?.focus();
      }, 150);
    }
  }, [step]);

  const handleCredentialsSubmit = async (e) => {
    if (e) e.preventDefault();
    setErrorMsg('');
    setInfoMsg('');
    const typedEmailValue = userId.trim();

    if (!typedEmailValue) {
      setErrorMsg('Please enter your analyst email address.');
      return;
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(typedEmailValue)) {
      setErrorMsg('Please enter a valid email address (e.g. name@domain.com).');
      return;
    }

    if (!password || password.length < 6) {
      setErrorMsg('Password must contain at least 6 characters.');
      return;
    }

    setIsSubmitting(true);
    try {
      const authRes = isSignUp
        ? await registerUser(typedEmailValue, password, rememberMe)
        : await loginUser(typedEmailValue, password, rememberMe);

      if (authRes && authRes.requires_verification) {
        setStep('verify-email');
        setOtpDigits(['', '', '', '', '', '']);
        setCountdown(60);
        setInfoMsg(authRes.message || `Verification code sent to ${typedEmailValue}. Check your inbox.`);
        return;
      }

      if (authRes && authRes.success && authRes.auth_token) {
        if (onLogin) {
          onLogin({
            email: authRes.email || typedEmailValue,
            role: authRes.role || 'Security Analyst',
            token: authRes.auth_token,
            rememberMe,
          });
        }
      } else {
        setErrorMsg(authRes?.message || 'Authentication failed.');
      }
    } catch (err) {
      const detail = err.response?.data?.detail || err.response?.data?.message || err.message;
      setErrorMsg(detail || 'Authentication request failed.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleOtpDigitChange = (index, value) => {
    const cleanVal = value.replace(/[^0-9]/g, '');
    if (!cleanVal && value !== '') return;

    const newDigits = [...otpDigits];
    newDigits[index] = cleanVal ? cleanVal.slice(-1) : '';
    setOtpDigits(newDigits);
    setErrorMsg('');

    if (cleanVal && index < 5) {
      digitInputRefs.current[index + 1]?.focus();
    }
  };

  const handleOtpKeyDown = (index, e) => {
    if (e.key === 'Backspace' && !otpDigits[index] && index > 0) {
      digitInputRefs.current[index - 1]?.focus();
    }
  };

  const handleOtpPaste = (e) => {
    e.preventDefault();
    const pastedData = e.clipboardData.getData('text').trim().replace(/[^0-9]/g, '');
    if (pastedData.length >= 6) {
      setOtpDigits(pastedData.slice(0, 6).split(''));
      digitInputRefs.current[5]?.focus();
    }
  };

  const handleResendCode = async () => {
    if (countdown > 0 || isResending) return;
    setIsResending(true);
    setErrorMsg('');
    try {
      const res = await resendRegistrationVerification(userId.trim());
      if (res && res.success) {
        setCountdown(60);
        setOtpDigits(['', '', '', '', '', '']);
        setInfoMsg(res.message || `A new verification code has been sent to ${userId.trim()}.`);
        digitInputRefs.current[0]?.focus();
      } else {
        setErrorMsg(res?.message || 'Could not resend verification code.');
      }
    } catch (err) {
      const detail = err.response?.data?.detail || err.response?.data?.message || err.message;
      setErrorMsg(detail || 'Failed to resend verification code.');
    } finally {
      setIsResending(false);
    }
  };

  const handleVerifySubmit = async (e) => {
    if (e) e.preventDefault();
    const fullCode = otpDigits.join('');
    if (fullCode.length < 6) {
      setErrorMsg('Please enter the full 6-digit verification code.');
      return;
    }

    setIsSubmitting(true);
    setErrorMsg('');
    try {
      const res = await verifyRegistration(userId.trim(), fullCode);
      if (res && res.success && res.auth_token) {
        if (onLogin) {
          onLogin({
            email: res.email || userId.trim(),
            role: res.role || 'Security Analyst',
            token: res.auth_token,
            rememberMe,
          });
        }
      } else {
        setErrorMsg(res?.message || 'Invalid or expired verification code.');
      }
    } catch (err) {
      const detail = err.response?.data?.detail || err.response?.data?.message || err.message;
      setErrorMsg(detail || 'Email verification failed.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div
      className="min-h-screen w-full flex flex-col justify-between items-center relative overflow-hidden transition-colors duration-200"
      style={{
        background: 'var(--neo-bg)',
        color: 'var(--neo-text-main)',
        fontFamily: "'Inter', sans-serif",
      }}
    >
      {/* ── Magic UI Subtle Dot Pattern Grid ── */}
      <DotPattern
        width={24}
        height={24}
        cx={1}
        cy={1}
        cr={1}
        className="[mask-image:radial-gradient(ellipse_at_center,white,transparent_80%)] opacity-40 pointer-events-none"
      />

      {/* ── Ambient Decorative Background Blurs ── */}
      <div
        className="absolute -top-32 -left-32 w-96 h-96 rounded-full pointer-events-none opacity-40 blur-3xl"
        style={{ background: 'radial-gradient(circle, rgba(99, 102, 241, 0.35) 0%, transparent 70%)' }}
      />
      <div
        className="absolute -bottom-32 -right-32 w-96 h-96 rounded-full pointer-events-none opacity-40 blur-3xl"
        style={{ background: 'radial-gradient(circle, rgba(124, 58, 237, 0.35) 0%, transparent 70%)' }}
      />

      {/* ── Top Auxiliary Bar: Systems Chip & Theme Switch ── */}
      <header className="w-full max-w-5xl px-6 py-5 flex items-center justify-between z-10">
        <div className="flex items-center gap-2">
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
            Defense Network Online
          </Chip>
        </div>

        {onToggleDark && (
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
              aria-label="Toggle dark theme"
            />
          </div>
        )}
      </header>

      {/* ── Center Login / Register Box ── */}
      <main className="w-full flex-1 flex items-center justify-center px-4 py-6 z-10">
        <motion.div
          initial={{ opacity: 0, y: 16, scale: 0.98 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          transition={{ duration: 0.4, ease: [0.16, 1, 0.3, 1] }}
          className="w-full max-w-[430px]"
        >
          <Card
            variant="flat"
            radius="lg"
            className="w-full border shadow-xl relative overflow-hidden"
            style={{
              background: 'var(--neo-surface)',
              borderRadius: '26px',
              border: isDark ? '1px solid rgba(255, 255, 255, 0.08)' : '1px solid rgba(255, 255, 255, 0.98)',
              boxShadow: isDark
                ? '0 18px 48px rgba(0, 0, 0, 0.6), 0 0 1px rgba(255, 255, 255, 0.1)'
                : '0 18px 48px rgba(155, 140, 190, 0.28), 0 2px 10px rgba(255, 255, 255, 0.95)',
            }}
          >
            {/* Magic UI Ambient Rotating Border Beam */}
            <BorderBeam size={280} duration={12} borderWidth={1.5} colorFrom="#6366f1" colorTo="#a855f7" />

            <CardBody className="p-7 flex flex-col gap-5">
              {/* Header Icon & Title */}
              <div className="flex flex-col items-center text-center gap-3">
                <div
                  className="neo-card-sm flex items-center justify-center shrink-0"
                  style={{
                    width: 54,
                    height: 54,
                    color: step === 'verify-email' ? '#10b981' : '#6366f1',
                    borderRadius: '18px',
                    background: isDark
                      ? step === 'verify-email' ? 'linear-gradient(135deg, #064e3b 0%, #065f46 100%)' : 'linear-gradient(135deg, #1e1b4b 0%, #312e81 100%)'
                      : step === 'verify-email' ? 'linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%)' : 'linear-gradient(135deg, #f5f3ff 0%, #ede9fe 100%)',
                    boxShadow: step === 'verify-email' ? '0 6px 16px rgba(16, 185, 129, 0.2)' : '0 6px 16px rgba(99, 102, 241, 0.18)',
                  }}
                >
                  {step === 'verify-email' ? (
                    <KeyRound size={28} strokeWidth={2.4} />
                  ) : (
                    <Shield size={28} strokeWidth={2.4} />
                  )}
                </div>

                <div>
                  <h1
                    className="text-slate-900 dark:text-white"
                    style={{
                      fontFamily: "'Nunito', sans-serif",
                      fontWeight: 900,
                      fontSize: '18px',
                      color: 'var(--neo-text-main)',
                      lineHeight: 1.15,
                    }}
                  >
                    {step === 'verify-email' ? 'Verify Your Email' : 'Phishing & Spam Defense'}
                  </h1>
                  <p
                    className="text-slate-500 dark:text-slate-400"
                    style={{ fontSize: '11px', color: 'var(--neo-text-muted)', marginTop: 3, fontWeight: 500 }}
                  >
                    {step === 'verify-email'
                      ? `Enter the 6-digit verification code sent to ${userId}`
                      : isSignUp
                      ? 'Create Operator Account (Email Verification Required)'
                      : 'Sign In to Access Threat Command Center'}
                  </p>
                </div>
              </div>

              {/* Error Banner */}
              {errorMsg && (
                <div className="p-2.5 rounded-xl bg-red-500/10 border border-red-500/30 text-red-600 dark:text-red-400 text-xs font-semibold flex items-center gap-2">
                  <span className="text-sm">⚠️</span>
                  <span className="break-words">{errorMsg}</span>
                </div>
              )}

              {/* STEP 1: EMAIL + PASSWORD FORM */}
              {step === 'credentials' && (
                <form onSubmit={handleCredentialsSubmit} className="flex flex-col gap-3.5 pt-1">
                  <Input
                    label="Analyst Identity / Email"
                    type="email"
                    value={userId}
                    onChange={(e) => {
                      setUserId(e.target.value);
                      if (errorMsg) setErrorMsg('');
                    }}
                    placeholder="analyst@gmail.com"
                    startContent={<Mail size={16} className="text-slate-400" />}
                    size="md"
                    radius="lg"
                    autoComplete="username"
                    autoFocus
                  />

                  <Input
                    label="Password"
                    type={showPassword ? 'text' : 'password'}
                    value={password}
                    onChange={(e) => {
                      setPassword(e.target.value);
                      if (errorMsg) setErrorMsg('');
                    }}
                    placeholder="••••••••••••"
                    startContent={<Lock size={16} className="text-slate-400" />}
                    endContent={
                      <button
                        type="button"
                        onClick={() => setShowPassword(!showPassword)}
                        className="text-slate-400 hover:text-indigo-600 transition-colors focus:outline-none"
                        title={showPassword ? 'Hide password' : 'Show password'}
                      >
                        {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                      </button>
                    }
                    size="md"
                    radius="lg"
                    autoComplete={isSignUp ? 'new-password' : 'current-password'}
                  />

                  <div className="flex items-center justify-between text-xs px-0.5 pt-0.5">
                    <label className="flex items-center gap-2 cursor-pointer select-none text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-slate-300">
                      <input
                        type="checkbox"
                        checked={rememberMe}
                        onChange={(e) => setRememberMe(e.target.checked)}
                        className="rounded border-slate-300 dark:border-slate-700 text-indigo-600 focus:ring-indigo-500 cursor-pointer"
                      />
                      <span className="text-[11px] font-medium">Keep workstation session active</span>
                    </label>
                  </div>

                  <Button
                    type="submit"
                    color="primary"
                    variant="shadow"
                    radius="lg"
                    size="lg"
                    isLoading={isSubmitting}
                    endContent={!isSubmitting ? <ArrowRight size={16} /> : undefined}
                    className="w-full mt-1 hover:-translate-y-0.5 transition-transform duration-200"
                    style={{
                      height: '46px',
                      fontFamily: "'Nunito', sans-serif",
                      fontWeight: 800,
                      fontSize: '13.5px',
                      letterSpacing: '0.02em',
                    }}
                  >
                    {isSubmitting
                      ? isSignUp
                        ? 'Sending Verification Email...'
                        : 'Signing In...'
                      : isSignUp
                      ? 'Send Verification Code'
                      : 'Sign In'}
                  </Button>

                  <div className="flex items-center justify-center pt-0.5">
                    <button
                      type="button"
                      onClick={() => {
                        setIsSignUp(!isSignUp);
                        setErrorMsg('');
                        setInfoMsg('');
                      }}
                      className="text-[11.5px] font-semibold text-slate-500 dark:text-slate-400 hover:text-indigo-600 dark:hover:text-indigo-400 transition-colors cursor-pointer"
                      style={{ fontFamily: "'Nunito', sans-serif" }}
                    >
                      {isSignUp ? (
                        <>
                          Already have an operator profile?{' '}
                          <span className="font-bold text-indigo-600 dark:text-indigo-400 underline underline-offset-2">
                            Sign In
                          </span>
                        </>
                      ) : (
                        <>
                          New workstation operator?{' '}
                          <span className="font-bold text-indigo-600 dark:text-indigo-400 underline underline-offset-2">
                            Register Credentials
                          </span>
                        </>
                      )}
                    </button>
                  </div>
                </form>
              )}

              {/* STEP 2: SIGN-UP EMAIL VERIFICATION VIEW */}
              {step === 'verify-email' && (
                <form onSubmit={handleVerifySubmit} className="flex flex-col gap-4 pt-1">
                  {infoMsg && (
                    <div className="p-2.5 rounded-xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-600 dark:text-indigo-300 text-xs font-medium flex items-center gap-2">
                      <CheckCircle2 size={15} className="shrink-0 text-indigo-500" />
                      <span className="text-[11.5px] leading-tight">{infoMsg}</span>
                    </div>
                  )}

                  <div className="flex flex-col items-center gap-2">
                    <label className="text-[11px] font-semibold tracking-wider text-slate-500 dark:text-slate-400 uppercase">
                      Email Verification Code
                    </label>
                    <div className="flex items-center justify-center gap-2 w-full" onPaste={handleOtpPaste}>
                      {otpDigits.map((digit, idx) => (
                        <input
                          key={idx}
                          ref={(el) => (digitInputRefs.current[idx] = el)}
                          type="text"
                          inputMode="numeric"
                          maxLength={1}
                          value={digit}
                          onChange={(e) => handleOtpDigitChange(idx, e.target.value)}
                          onKeyDown={(e) => handleOtpKeyDown(idx, e)}
                          className="w-11 h-13 text-center text-xl font-bold rounded-xl transition-all outline-none"
                          style={{
                            background: isDark ? 'rgba(30, 41, 59, 0.7)' : 'rgba(241, 245, 249, 0.85)',
                            border: digit
                              ? '2px solid #6366f1'
                              : isDark
                              ? '1px solid rgba(255, 255, 255, 0.12)'
                              : '1px solid rgba(0, 0, 0, 0.12)',
                            color: 'var(--neo-text-main)',
                            fontFamily: "'JetBrains Mono', monospace",
                            boxShadow: digit ? '0 0 10px rgba(99, 102, 241, 0.25)' : 'none',
                          }}
                        />
                      ))}
                    </div>
                  </div>

                  <div className="flex items-center justify-between text-xs px-1">
                    <button
                      type="button"
                      disabled={countdown > 0 || isResending}
                      onClick={handleResendCode}
                      className={`flex items-center gap-1.5 text-[11px] font-semibold transition-colors ${
                        countdown > 0 || isResending
                          ? 'text-slate-400 dark:text-slate-600 cursor-not-allowed'
                          : 'text-indigo-600 dark:text-indigo-400 hover:underline cursor-pointer'
                      }`}
                    >
                      <RotateCcw size={12} className={isResending ? 'animate-spin' : ''} />
                      {countdown > 0 ? `Resend code in ${countdown}s` : 'Resend Code'}
                    </button>

                    <button
                      type="button"
                      onClick={() => {
                        setStep('credentials');
                        setErrorMsg('');
                        setInfoMsg('');
                      }}
                      className="flex items-center gap-1 text-[11px] text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 cursor-pointer"
                    >
                      <ArrowLeft size={12} />
                      Change Email
                    </button>
                  </div>

                  <Button
                    type="submit"
                    color="primary"
                    variant="shadow"
                    radius="lg"
                    size="lg"
                    isLoading={isSubmitting}
                    endContent={!isSubmitting ? <CheckCircle2 size={16} /> : undefined}
                    className="w-full mt-1 hover:-translate-y-0.5 transition-transform duration-200"
                    style={{
                      height: '46px',
                      fontFamily: "'Nunito', sans-serif",
                      fontWeight: 800,
                      fontSize: '13.5px',
                      letterSpacing: '0.02em',
                    }}
                  >
                    {isSubmitting ? 'Verifying Email...' : 'Verify & Create Account'}
                  </Button>
                </form>
              )}

              {/* Enterprise Security Assurance Banner */}
              <div
                className="neo-inset p-2.5 flex items-center justify-between gap-2 mt-1"
                style={{ borderRadius: '13px', background: 'rgba(99, 102, 241, 0.05)' }}
              >
                <div className="flex items-center gap-1.5">
                  <Lock size={12} className="text-indigo-600 dark:text-indigo-400 shrink-0" />
                  <span style={{ fontSize: '10.5px', color: 'var(--neo-text-muted)', fontWeight: 600 }}>
                    PBKDF2 Encrypted Credentials
                  </span>
                </div>
                <div className="flex items-center gap-1.5">
                  <span className="neo-dot" style={{ background: '#059669', color: '#059669', width: 6, height: 6 }} />
                  <span
                    style={{
                      fontSize: '9.5px',
                      fontFamily: "'JetBrains Mono', monospace",
                      color: '#059669',
                      fontWeight: 800,
                    }}
                  >
                    SESSION GUARD ACTIVE
                  </span>
                </div>
              </div>
            </CardBody>
          </Card>
        </motion.div>
      </main>

      {/* ── Bottom Tactile Footer ── */}
      <footer
        className="w-full shrink-0 flex items-center justify-between px-6 z-10 transition-colors duration-200"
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
            style={{ background: '#059669', color: '#059669', width: 6, height: 6 }}
          />
          <span style={{ fontSize: '11px', fontWeight: 800, color: 'var(--neo-text-main)', fontFamily: "'Nunito', sans-serif" }}>
            Unified Threat Defense Gateway
          </span>
          <span style={{ fontSize: '10px', color: 'var(--neo-text-faint)' }}>·</span>
          <span style={{ fontSize: '10.5px', color: 'var(--neo-text-muted)', fontWeight: 600 }}>Zero Trust Ready</span>
        </div>
        <span style={{ fontSize: '10.5px', color: 'var(--neo-text-muted)', fontFamily: "'JetBrains Mono', monospace", fontWeight: 700 }}>
          Malnad College of Engineering · CSE · 2025–2026
        </span>
      </footer>
    </div>
  );
}
