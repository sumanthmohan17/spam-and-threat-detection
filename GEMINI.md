# Unified Phishing and Email Spam Detection System - Codebase Guidelines

Welcome to the **Unified Phishing and Email Spam Detection System** codebase (`Spam and Threat Detection`). This document outlines the directory structure, design paradigms, styling rules, and development practices.

---

## 1. System Architecture & Directory Structure

The repository is structured into a clean monorepo layout:

```
Spam and Threat Detection/
│
├── GEMINI.md                        # Codebase guidelines and architectural rules
├── requirements.txt                 # Root Python dependencies list
├── .env.example                     # Template for environment variables (GROQ, VT, GSB API keys)
│
├── backend/                         # FastAPI Python Backend Server & ML Engine
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                  # FastAPI app entry point & CORS middleware
│   │   ├── config.py                # Environment configuration loader (pydantic-settings)
│   │   │
│   │   ├── api/                     # REST API Layer
│   │   │   ├── __init__.py
│   │   │   ├── endpoints.py         # Routes: /api/analyze-url, /api/analyze-email, /api/brand-vault, /api/health
│   │   │   └── schemas.py           # Pydantic data models for request & response validation
│   │   │
│   │   └── modules/                 # Core Intelligence & Feature Engineering Modules
│   │       ├── __init__.py
│   │       ├── url_extractor.py     # Structural URL feature extraction (entropy, subdomains, IP presence)
│   │       ├── visual_hashing.py    # 64-bit pHash computation & Hamming distance brand matcher
│   │       ├── email_parser.py      # RFC822/plain text email parsing & embedded link extraction
│   │       ├── phishing_classifier.py# Random Forest + XGBoost phishing ensemble
│   │       ├── email_classifier.py   # Naive Bayes + XGBoost email spam/phishing/malware classifier
│   │       ├── threat_intel.py      # VirusTotal v3 & Google Safe Browsing API connectors
│   │       └── llm_explainability.py# Groq API Llama-3 plain-English reasoning layer
│   │
│   └── tests/                       # Pytest Verification Suite
│       ├── __init__.py
│       ├── test_url_extractor.py    # Unit tests for URL lexical & entropy analysis
│       ├── test_email_parser.py     # Unit tests for email header/body parsing & link routing
│       ├── test_visual_hashing.py   # Unit tests for pHash & Hamming distance matching
│       └── test_api_endpoints.py    # Integration tests for FastAPI endpoints
│
├── frontend/                        # React + Vite + Tailwind CSS Command Center Dashboard
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   └── src/
│       ├── main.jsx
│       ├── App.jsx                  # Main Command Center UI layout & navigation
│       ├── index.css                # Global dark-mode design system & glassmorphism tokens
│       ├── components/              # Modular UI components
│       │   ├── Navbar.jsx           # Command Center header bar & status badges
│       │   ├── UrlVisionInspector.jsx# Module 1 URL & screenshot inspection UI
│       │   ├── EmailInspector.jsx   # Module 2 Email & hyperlink inspection UI
│       │   ├── BrandVault.jsx       # Visual brand reference database viewer
│       │   ├── Telemetry.jsx        # Model metrics & threat analytics panel
│       │   ├── ThreatVerdictCard.jsx# Combined threat confidence score & risk breakdown
│       │   └── GroqExplanationCard.jsx# Plain-English AI reasoning & action badge
│       └── services/
│           └── api.js               # API service client for FastAPI backend
│
└── extension/                       # Chrome Browser Extension Manifest V3
    ├── manifest.json                # Manifest V3 extension definition
    ├── popup.html                   # Extension popup interface
    ├── popup.js                     # Content & active tab URL analysis script
    └── popup.css                    # Extension UI dark mode styles
```

---

## 2. Design & Styling Paradigms

1. **Backend & Python Code**:
   - PEP 8 code formatting with strict type hinting (`Pydantic`, Python `typing`).
   - Asynchronous I/O using `async` / `await` for HTTP calls (`httpx`) and FastAPI route handlers.
   - Modular separation of concerns: Extractors perform pure calculation; Classifiers perform model inference; Endpoints manage request/response flow.

2. **Frontend UI Aesthetics**:
   - **Theme**: Dark mode command center aesthetic with vibrant accent colors (`#0f172a` slate background, `#3b82f6` primary blue, `#10b981` safe green, `#ef4444` malicious red, `#f59e0b` review amber).
   - **Glassmorphism**: Subtle backdrops, semi-transparent panels (`bg-slate-900/80 backdrop-blur-md`), thin glowing borders (`border border-slate-800`).
   - **Typography**: Clean sans-serif fonts (`Inter`, `System-UI`).
   - **Icons**: Lucide React icons for crisp, modern cybersecurity iconography.

3. **API & Data Contracts**:
   - All REST requests and responses MUST be strictly validated using Pydantic schemas (`schemas.py`).
   - Unified threat responses return a structured JSON contract:
     ```json
     {
       "verdict": "PHISHING | SPAM | SAFE | MALWARE",
       "confidence_score": 0.96,
       "signals": {
         "url_structural_risk": 0.85,
         "visual_impersonation": "PayPal",
         "pash_hamming_distance": 4,
         "email_category": "Phishing",
         "virustotal_malicious_count": 12
       },
       "explanation": {
         "reasoning": "The URL uses an IP-based host with high entropy...",
         "recommended_action": "BLOCK"
       }
     }
     ```

---

## 3. Verification & Testing Standards

- **Backend Tests**: Run `pytest` inside `backend/` to verify URL extraction, email parsing, visual hashing, and FastAPI route responses.
- **Frontend Verification**: Run `npm run dev` in `frontend/` to launch Vite dev server on port `5173`.
- **Command Loop**: Before declaring any feature or fix complete, execute the test suite to confirm zero regressions.

---

## 4. Autonomous DevOps Controller Directives

Every AI assistant or agent modifying this repository MUST strictly abide by the following three DevOps operational directives for every file edit:

1. **Dependency Sync**:
   - Whenever any new external Python library or package import is added (`requests`, `pandas`, `imagehash`, etc.), immediately execute `pip install <package>` in the active environment and append the exact pinned package name to `requirements.txt`.
   - Run `python scripts/devops_watcher.py check` to automatically discover and sync any unregistered dependencies.

2. **Automated Server Lifecycle**:
   - Whenever a change is saved to the Python backend (`backend/app/**`), immediately probe `http://localhost:8000/api/health` and `http://localhost:5173`.
   - If the FastAPI backend or Vite frontend process has crashed or stopped responding, instantly re-launch it with the appropriate runtime commands (`venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload` and `node node_modules/vite/bin/vite.js --port 5173 --host 0.0.0.0`) with `BypassSandbox: true` and `IsDaemon: true`.

3. **Self-Healing Code Checks**:
   - Before rebooting or whenever a boot fails, run an AST syntax verification (`python -m py_compile` or `python scripts/devops_watcher.py check`).
   - If an error occurs, inspect the terminal stack trace, isolate the exact file name and line number, patch the syntax error or typo instantly, and re-execute the health probe until both backend and frontend are 100% online and responsive.
