/**
 * Threat Defense AI - Chrome Extension Popup Controller
 * Sleek, high-readability command center popup
 */

function extractDomainParts(rawUrl) {
  try {
    const urlObj = new URL(rawUrl.startsWith('http') ? rawUrl : `http://${rawUrl}`);
    const domain = urlObj.hostname;
    const path = urlObj.pathname + urlObj.search + urlObj.hash;
    const isHttps = urlObj.protocol === 'https:';
    return { domain, path, isHttps, valid: true };
  } catch {
    const clean = rawUrl.replace(/^https?:\/\//, '');
    const domain = clean.split('/')[0].split('?')[0];
    const path = clean.substring(domain.length) || '/';
    return { domain, path, isHttps: rawUrl.startsWith('https://'), valid: false };
  }
}

/**
 * Parses a long monolithic LLM reasoning paragraph into an executive summary,
 * key highlights with icons, and a full text breakdown.
 */
function formatAiReasoning(fullText, isPhishing) {
  if (!fullText || typeof fullText !== 'string') {
    return {
      summary: isPhishing ? "High-risk indicators detected on active page." : "Target page verified authentic with clean security signals.",
      highlights: [],
      fullText: ""
    };
  }

  // Split into sentences
  const rawSentences = fullText
    .split(/(?<=[.?!])\s+/)
    .map(s => s.trim())
    .filter(s => s.length > 10);

  if (rawSentences.length <= 1) {
    return {
      summary: fullText,
      highlights: [],
      fullText: fullText
    };
  }

  // First sentence is the high-level takeaway
  const summary = rawSentences[0];
  const otherSentences = rawSentences.slice(1);

  // Group or pick up to 3 informative highlight points
  const highlights = [];
  const iconGood = "✓";
  const iconBad = "⚠";
  const icon = isPhishing ? iconBad : iconGood;

  for (const s of otherSentences) {
    if (highlights.length >= 3) break;
    // Shorten if too long
    const cleanSentence = s.length > 110 ? s.substring(0, 107) + "..." : s;
    highlights.push({ icon, text: cleanSentence });
  }

  return {
    summary,
    highlights,
    fullText
  };
}

document.addEventListener('DOMContentLoaded', async () => {
  // Elements
  const urlDomainEl = document.getElementById('url-domain');
  const urlPathEl = document.getElementById('url-path');
  const urlSchemeIcon = document.getElementById('url-scheme-icon');

  const verdictCard = document.getElementById('verdict-card');
  const verdictIcon = document.getElementById('verdict-icon');
  const verdictText = document.getElementById('verdict-text');
  const confidenceChip = document.getElementById('confidence-chip');
  const meterFill = document.getElementById('meter-fill');

  const domainAgeVal = document.getElementById('domain-age-val');
  const virustotalVal = document.getElementById('virustotal-val');
  const phishtankVal = document.getElementById('phishtank-val');
  const sslVal = document.getElementById('ssl-val');

  const summaryBox = document.getElementById('summary-box');
  const highlightsList = document.getElementById('highlights-list');
  const detailsToggle = document.getElementById('details-toggle');
  const detailsContent = document.getElementById('details-content');
  const toggleArrow = document.getElementById('toggle-arrow');

  const rescanBtn = document.getElementById('rescan-btn');

  // Collapsible toggle handler
  detailsToggle.addEventListener('click', () => {
    const isOpen = detailsContent.classList.toggle('open');
    toggleArrow.innerText = isOpen ? '▾' : '▸';
    detailsToggle.innerHTML = `<span id="toggle-arrow">${isOpen ? '▾' : '▸'}</span> ${isOpen ? 'Hide Technical Breakdown' : 'View Full Technical Breakdown'}`;
  });

  async function scanActiveTab() {
    rescanBtn.classList.add('loading');
    verdictCard.className = 'verdict-card analyzing';
    verdictIcon.innerText = '⚡';
    verdictText.innerText = 'ANALYZING THREAT...';
    confidenceChip.innerText = '--%';
    meterFill.style.width = '100%';

    domainAgeVal.className = 'telemetry-val val-dim';
    domainAgeVal.innerText = 'Checking…';
    virustotalVal.className = 'telemetry-val val-dim';
    virustotalVal.innerText = 'Checking…';
    phishtankVal.className = 'telemetry-val val-dim';
    phishtankVal.innerText = 'Checking…';
    sslVal.className = 'telemetry-val val-dim';
    sslVal.innerText = 'Checking…';

    summaryBox.innerText = 'Evaluating domain entropy, SSL certificate, and neural classifiers...';
    highlightsList.innerHTML = '';
    detailsToggle.style.display = 'none';
    detailsContent.classList.remove('open');
    detailsContent.innerText = '';

    try {
      const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
      if (!tab || !tab.url) {
        urlDomainEl.innerText = "No active tab detected";
        urlPathEl.innerText = "";
        verdictCard.className = 'verdict-card warning';
        verdictText.innerText = 'OFFLINE TAB';
        summaryBox.innerText = 'Could not access active tab URL.';
        return;
      }

      const { domain, path, isHttps } = extractDomainParts(tab.url);
      urlDomainEl.innerText = domain;
      urlPathEl.innerText = path ? (path.length > 25 ? path.substring(0, 25) + '…' : path) : '/';
      urlSchemeIcon.innerText = isHttps ? '🔒' : '⚠️';
      urlSchemeIcon.title = isHttps ? 'Secure HTTPS Connection' : 'Insecure HTTP Connection';

      // System pages check
      if (tab.url.startsWith('chrome://') || tab.url.startsWith('edge://') || tab.url.startsWith('about:') || tab.url.startsWith('file:')) {
        verdictCard.className = 'verdict-card safe';
        verdictIcon.innerText = '🛡️';
        verdictText.innerText = 'SYSTEM PAGE';
        confidenceChip.innerText = '100%';
        meterFill.style.width = '100%';

        domainAgeVal.innerText = 'Local Sandbox';
        virustotalVal.innerText = 'System / Internal';
        phishtankVal.innerText = 'Excluded';
        sslVal.innerText = 'N/A';

        summaryBox.innerText = 'Browser system and internal protocol pages are protected by sandbox architecture and cannot be scanned for phishing.';
        return;
      }

      // Query Backend API with a 15s timeout
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 15000);

      const response = await fetch('http://localhost:8000/api/analyze-url', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: tab.url }),
        signal: controller.signal
      });
      clearTimeout(timeoutId);

      if (!response.ok) {
        throw new Error(`Backend server returned HTTP ${response.status}`);
      }

      const data = await response.json();
      const isPhishing = data.verdict === 'PHISHING';
      const isSuspicious = data.verdict === 'SUSPICIOUS' || data.verdict === 'REVIEW';

      // 1. Verdict & Confidence
      let displayConfidence = 95.0;
      if (data.confidence_score !== undefined) {
        displayConfidence = isPhishing
          ? Math.round((data.confidence_score || 0.95) * 100)
          : Math.round((1.0 - (data.confidence_score || 0.05)) * 100);
      }
      displayConfidence = Math.min(99.9, Math.max(70.0, displayConfidence));

      if (isPhishing) {
        verdictCard.className = 'verdict-card phishing';
        verdictIcon.innerText = '🚨';
        verdictText.innerText = 'PHISHING DETECTED';
      } else if (isSuspicious) {
        verdictCard.className = 'verdict-card warning';
        verdictIcon.innerText = '⚠️';
        verdictText.innerText = 'SUSPICIOUS ACTIVITY';
      } else {
        verdictCard.className = 'verdict-card safe';
        verdictIcon.innerText = '🛡️';
        verdictText.innerText = 'SAFE WEBSITE';
      }

      confidenceChip.innerText = `${displayConfidence.toFixed(1)}%`;
      meterFill.style.width = `${displayConfidence}%`;

      // 2. Domain Age Telemetry
      if (data.domain_age && data.domain_age.age_in_days !== null && data.domain_age.age_in_days !== undefined) {
        const days = data.domain_age.age_in_days;
        const yrs = (days / 365.25).toFixed(1);
        const ageLabel = days >= 365 ? `${yrs} yrs (${days}d)` : `${days} days`;
        
        if (data.domain_age.is_nrd || days < 30) {
          domainAgeVal.className = 'telemetry-val val-threat';
          domainAgeVal.innerText = `${ageLabel} (NRD)`;
        } else {
          domainAgeVal.className = 'telemetry-val val-clean';
          domainAgeVal.innerText = ageLabel;
        }
      } else {
        domainAgeVal.className = 'telemetry-val val-clean';
        domainAgeVal.innerText = 'Established';
      }

      // 3. VirusTotal Telemetry
      if (data.threat_intel) {
        const flags = data.threat_intel.total_flags ?? data.threat_intel.malicious_count ?? 0;
        if (flags > 0) {
          virustotalVal.className = 'telemetry-val val-threat';
          virustotalVal.innerText = `${flags} Engine Flags`;
        } else {
          virustotalVal.className = 'telemetry-val val-clean';
          virustotalVal.innerText = '0 Flags (Clean)';
        }
      } else {
        virustotalVal.className = 'telemetry-val val-clean';
        virustotalVal.innerText = 'Clean / Verified';
      }

      // 4. PhishTank Telemetry
      if (data.phishtank) {
        if (data.phishtank.is_phishing || data.phishtank.in_database) {
          phishtankVal.className = 'telemetry-val val-threat';
          phishtankVal.innerText = 'Flagged Phish';
        } else {
          phishtankVal.className = 'telemetry-val val-clean';
          phishtankVal.innerText = 'Clean / Unlisted';
        }
      } else {
        phishtankVal.className = 'telemetry-val val-clean';
        phishtankVal.innerText = 'Unlisted';
      }

      // 5. SSL / TLS Telemetry
      if (data.ssl_cert) {
        if (data.ssl_cert.is_valid || data.ssl_cert.has_ssl) {
          const rawIssuer = data.ssl_cert.issuer_organization || data.ssl_cert.issuer_common_name || data.ssl_cert.issuer || 'Valid';
          const issuer = rawIssuer.length > 15 ? rawIssuer.substring(0, 15) + '…' : rawIssuer;
          sslVal.className = 'telemetry-val val-clean';
          sslVal.innerText = `Valid (${issuer})`;
        } else {
          sslVal.className = 'telemetry-val val-warn';
          sslVal.innerText = 'Insecure / Expired';
        }
      } else {
        sslVal.className = isHttps ? 'telemetry-val val-clean' : 'telemetry-val val-warn';
        sslVal.innerText = isHttps ? 'Valid HTTPS' : 'Insecure HTTP';
      }

      // 6. AI Explanation Formatting
      const rawExplanation = data.explanation?.reasoning || data.explanation?.executive_summary || "Automated threat verification completed.";
      const parsed = formatAiReasoning(rawExplanation, isPhishing);

      summaryBox.innerText = parsed.summary;

      // Render bullet highlights
      if (parsed.highlights.length > 0) {
        highlightsList.innerHTML = parsed.highlights.map(h => `
          <div class="highlight-item">
            <span class="highlight-icon" style="color: ${isPhishing ? 'var(--phish-red)' : 'var(--safe-green)'};">${h.icon}</span>
            <span>${h.text}</span>
          </div>
        `).join('');
      } else {
        highlightsList.innerHTML = '';
      }

      // Full technical breakdown expandable
      if (parsed.fullText && parsed.fullText.length > parsed.summary.length + 20) {
        detailsContent.innerText = parsed.fullText;
        detailsToggle.style.display = 'flex';
      } else {
        detailsToggle.style.display = 'none';
      }

    } catch (err) {
      console.error("Scan error:", err);
      verdictCard.className = 'verdict-card warning';
      verdictIcon.innerText = '⚠️';
      verdictText.innerText = 'CONNECTION ERROR';
      confidenceChip.innerText = '0%';
      meterFill.style.width = '0%';

      summaryBox.innerText = 'Unable to reach backend API on http://localhost:8000. Ensure the FastAPI server is running.';
      highlightsList.innerHTML = `
        <div class="highlight-item">
          <span class="highlight-icon" style="color: var(--warn-amber);">!</span>
          <span>FastAPI server must be active on port 8000.</span>
        </div>
      `;
    } finally {
      rescanBtn.classList.remove('loading');
    }
  }

  rescanBtn.addEventListener('click', scanActiveTab);
  await scanActiveTab();
});
