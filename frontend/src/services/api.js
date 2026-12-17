/**
 * Frontend Threat Intelligence & API Service Client
 * Connects Domainee API, VirusTotal Detection, and FastAPI Backend Ensemble
 */
import axios from 'axios';

const BACKEND_URL = 'http://localhost:8000';

/**
 * Extract clean domain name from a URL or raw hostname.
 * E.g. 'https://www.paypal.com/signin' -> 'paypal.com'
 */
export function extractDomain(url) {
  if (!url) return '';
  try {
    const cleanUrl = url.trim().startsWith('http') ? url.trim() : `http://${url.trim()}`;
    const parsed = new URL(cleanUrl);
    return parsed.hostname.replace(/^www\./, '');
  } catch {
    return url.replace(/^https?:\/\//, '').split('/')[0].split(':')[0].replace(/^www\./, '');
  }
}

/**
 * Helper function to simulate short domain ages for specific testing strings.
 * Integrates directly with your existing checkDomainAge function.
 */
export function getMockDomainAge(domainName) {
  if (!domainName) return null;
  const domainLower = domainName.toLowerCase();

  // Test Case 1: Simulate a brand-new 2-day-old phishing domain
  if (domainLower.includes("chase.top") || domainLower.includes("login-update")) {
    return {
      age_in_days: 2,
      status: "mocked_threat_test",
      source: "Sandbox Simulation Engine"
    };
  }

  // Test Case 2: Simulate a suspicious 12-day-old domain
  if (domainLower.includes("paypa1") || domainLower.includes("security-alert")) {
    return {
      age_in_days: 12,
      status: "mocked_threat_test",
      source: "Sandbox Simulation Engine"
    };
  }

  // Return null if it's not a test string, allowing the live API request to run normally
  return null;
}

/**
 * 1. Domainee API Free Domain Age Checker
 * Fetches domain age from Domainee, parses age in days, and flags as 'suspicious' if < 30 days.
 * 
 * @param {string} domainName - The clean target domain (e.g. 'example.com')
 * @param {AbortSignal} [signal] - Optional AbortSignal for race-condition cancellation
 * @returns {Promise<'suspicious' | 'clean' | 'unknown'>}
 */
export async function checkDomainAge(domainName, signal = null) {
  try {
    const cleanDomain = extractDomain(domainName);

    // Check the sandbox simulation engine first
    const mockData = getMockDomainAge(cleanDomain || domainName);
    if (mockData !== null) {
      console.log(`[SANDBOX TEST] Using mock age: ${mockData.age_in_days} days (${mockData.source})`);
      if (mockData.age_in_days < 30) {
        console.warn("⚠️ HIGH RISK: This domain was registered less than a month ago.");
        return "suspicious";
      }
      return "clean";
    }

    if (!cleanDomain || cleanDomain.match(/^(\d{1,3}\.){3}\d{1,3}$/)) {
      // Raw IP host: bypasses DNS domain registration
      console.warn("⚠️ HIGH RISK: Raw IP host detected — bypassing DNS domain age.");
      return "suspicious";
    }

    let data = null;

    // 1. Call the free domain age endpoint (try API v1, then direct domainee fallback)
    try {
      const response = await fetch(`https://api.domainee.dev/v1/tools/domain-age-checker?domain=${cleanDomain}`, {
        method: 'GET',
        headers: { 'Accept': 'application/json' },
        signal: signal || undefined,
      });
      if (response.ok) {
        data = await response.json();
      }
    } catch {
      // Fallback to direct domainee endpoint
    }

    if (!data || !data.data) {
      try {
        const response = await fetch(`https://domainee.dev/${cleanDomain}`, {
          method: 'GET',
          headers: { 'Accept': 'application/json' },
          signal: signal || undefined,
        });
        if (response.ok) {
          data = await response.json();
        }
      } catch {
        // Continue to check if data was received
      }
    }

    // Backend endpoint fallback in case Domainee hits upstream RDAP rate limits
    if (!data || !data.data) {
      try {
        const response = await fetch(`${BACKEND_URL}/api/check-domain-age?domain=${cleanDomain}`, {
          signal: signal || undefined,
        });
        if (response.ok) {
          const backendData = await response.json();
          if (backendData.age_in_days !== null && backendData.age_in_days !== undefined) {
            data = { ok: true, data: { ageDays: backendData.age_in_days } };
          }
        }
      } catch {
        // Fallback
      }
    }

    // 2. Extract the age in days from the JSON response
    const ageInDays = data?.age_in_days ?? data?.data?.ageDays ?? data?.ageDays;

    if (ageInDays !== undefined && ageInDays !== null) {
      console.log(`[Domainee API] Domain Age: ${ageInDays} days`);

      // 3. Evaluate the risk threshold
      if (ageInDays < 30) {
        console.warn("⚠️ HIGH RISK: This domain was registered less than a month ago.");
        return "suspicious";
      }

      return "clean";
    }

    return "clean";
  } catch (error) {
    if (error.name === 'AbortError') return 'unknown';
    console.error("Error fetching domain age from Domainee API:", error);
    return "unknown";
  }
}

/**
 * 2. VirusTotal Live Intel Detection
 * Evaluates target URL using VirusTotal v3 threat intelligence.
 * 
 * @param {string} url - Target URL
 * @param {AbortSignal} [signal] - Optional AbortSignal
 * @returns {Promise<{ is_flagged: boolean, malicious_count: number, message: string }>}
 */
export async function checkVirusTotal(url, signal = null) {
  try {
    const res = await axios.post(`${BACKEND_URL}/api/analyze-url`, { url }, { signal: signal || undefined });
    return res.data?.threat_intel || { is_flagged: false, malicious_count: 0, message: "VirusTotal checked." };
  } catch (error) {
    if (axios.isCancel(error)) return { is_flagged: false, malicious_count: 0, message: "Cancelled." };
    console.error("VirusTotal detection check error:", error);
    return { is_flagged: false, malicious_count: 0, message: "VirusTotal unavailable." };
  }
}

/**
 * 3. Unified URL Threat Evaluation Pipeline
 * Executes Domainee Domain Age check and VirusTotal detection in parallel alongside the multi-modal ML ensemble.
 * 
 * @param {object} params - { url, pageText, phashHex, signal }
 * @returns {Promise<object>} Combined threat analysis response
 */
export async function evaluateUrlThreat({ url, pageText = '', phashHex = null, signal = null }) {
  const domain = extractDomain(url);

  // Execute Domainee Domain Age check and Backend Analysis in parallel with AbortSignal
  const [domaineeVerdict, backendResponse] = await Promise.allSettled([
    checkDomainAge(domain, signal),
    axios.post(
      `${BACKEND_URL}/api/analyze-url`,
      {
        url,
        page_text: pageText,
        phash_hex: phashHex || null,
      },
      { signal: signal || undefined }
    ),
  ]);

  if (backendResponse.status !== 'fulfilled') {
    const err = backendResponse.reason;
    if (axios.isCancel(err) || err?.name === 'CanceledError') {
      throw err;
    }
    throw new Error(err?.response?.data?.detail || err?.response?.data?.error || 'Failed to connect to backend threat engine.');
  }

  const result = backendResponse.value.data;
  const domaineeResult = domaineeVerdict.status === 'fulfilled' ? domaineeVerdict.value : 'unknown';

  // Attach Domainee API evaluation alongside VirusTotal signals
  if (result.domain_age) {
    result.domain_age.domainee_verdict = domaineeResult;
    if (domaineeResult === 'suspicious') {
      result.domain_age.is_nrd = true;
      if (result.domain_age.risk_level !== 'CRITICAL') {
        result.domain_age.risk_level = 'CRITICAL';
      }
    }
  }

  return result;
}

/**
 * 4. Unified Email Threat Analysis Pipeline
 * Evaluates RFC822/plain email content, extracts embedded links, runs Naive Bayes + XGBoost,
 * and checks Link-to-Text Mismatch Matrix.
 * 
 * @param {object} params - { rawEmail, signal }
 * @returns {Promise<object>} Email threat analysis response
 */
export async function analyzeEmailThreat({ rawEmail, signal = null }) {
  const res = await axios.post(
    `${BACKEND_URL}/api/analyze-email`,
    { raw_email: rawEmail },
    { signal: signal || undefined }
  );
  return res.data;
}

/**
 * 5. Compute 64-Bit pHash from Uploaded Image File
 */
export async function computePhashFromFile(formData, signal = null) {
  const res = await axios.post(`${BACKEND_URL}/api/compute-phash`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    signal: signal || undefined,
  });
  return res.data;
}

/**
 * 6. Fetch Brand Vault catalog with abort control
 */
export async function fetchBrandVault(signal = null) {
  const res = await axios.get(`${BACKEND_URL}/api/brand-vault`, {
    signal: signal || undefined,
  });
  return res.data;
}

/**
 * 7. Health check with abort control
 */
export async function checkHealth(signal = null) {
  const res = await axios.get(`${BACKEND_URL}/api/health`, {
    signal: signal || undefined,
  });
  return res.data;
}

/**
 * 8. 2FA Authentication - Dispatch OTP
 */
export async function sendAuthOtp(email, signal = null) {
  const res = await axios.post(`${BACKEND_URL}/api/auth/send-otp`, { email }, {
    signal: signal || undefined,
  });
  return res.data;
}

/**
 * 9. 2FA Authentication - Verify OTP
 */
export async function verifyAuthOtp(email, otp, signal = null) {
  const res = await axios.post(`${BACKEND_URL}/api/auth/verify-otp`, { email, otp }, {
    signal: signal || undefined,
  });
  return res.data;
}

/**
 * 10. Email + Password Authentication - Register New Account
 */
export async function registerUser(email, password, rememberMe = true, signal = null) {
  const res = await axios.post(
    `${BACKEND_URL}/api/auth/register`,
    { email, password, remember_me: rememberMe },
    { signal: signal || undefined }
  );
  return res.data;
}

/**
 * 10b. Verify Email Code to Complete Sign Up
 */
export async function verifyRegistration(email, code, signal = null) {
  const res = await axios.post(
    `${BACKEND_URL}/api/auth/verify-registration`,
    { email, code },
    { signal: signal || undefined }
  );
  return res.data;
}

/**
 * 10c. Resend Sign-Up Email Verification Code
 */
export async function resendRegistrationVerification(email, signal = null) {
  const res = await axios.post(
    `${BACKEND_URL}/api/auth/resend-verification`,
    { email },
    { signal: signal || undefined }
  );
  return res.data;
}

/**
 * 11. Email + Password Authentication - Sign In
 */
export async function loginUser(email, password, rememberMe = true, signal = null) {
  const res = await axios.post(
    `${BACKEND_URL}/api/auth/login`,
    { email, password, remember_me: rememberMe },
    { signal: signal || undefined }
  );
  return res.data;
}

/**
 * 12. Verify Active Session Token with Backend
 */
export async function fetchCurrentUser(token, signal = null) {
  const res = await axios.get(`${BACKEND_URL}/api/auth/me`, {
    headers: { Authorization: `Bearer ${token}` },
    signal: signal || undefined,
  });
  return res.data;
}

/**
 * 13. Revoke Active Session Token on Sign Out
 */
export async function logoutUser(token) {
  if (!token) return { success: true };
  const res = await axios.post(
    `${BACKEND_URL}/api/auth/logout`,
    {},
    { headers: { Authorization: `Bearer ${token}` } }
  );
  return res.data;
}

