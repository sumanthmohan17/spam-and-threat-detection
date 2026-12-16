# Unified Phishing & Email Spam Threat Detection System

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg?style=flat&logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.2+-61DAFB.svg?style=flat&logo=react)](https://react.dev)
[![Vite](https://img.shields.io/badge/Vite-5.0+-646CFF.svg?style=flat&logo=vite)](https://vitejs.dev)
[![Tailwind CSS](https://img.shields.io/badge/TailwindCSS-3.4+-38B2AC.svg?style=flat&logo=tailwind-css)](https://tailwindcss.com)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB.svg?style=flat&logo=python)](https://python.org)
[![Pytest](https://img.shields.io/badge/Pytest-35%20Passed-brightgreen.svg?style=flat&logo=pytest)](https://docs.pytest.org)

An enterprise-grade, multi-modal cybersecurity defense system that unifies structural URL lexical analysis, 64-bit DCT perceptual image hashing (pHash), Domain Age / Newly Registered Domain (NRD) detection, VirusTotal v3 threat intelligence, RFC822 email parsing, stacked machine learning ensembles (Random Forest, XGBoost, Naive Bayes), and autonomous Groq AI explainability into a light-purplish tactile Soft-UI command center.

---

## Quickstart (Run Fastly & Smoothly)

### Option 1: One-Click Windows Launcher (Recommended)
Simply double-click **`start.bat`** from Windows Explorer or run from terminal:
```cmd
start.bat
```

### Option 2: PowerShell Launcher
```powershell
.\start.ps1
```
*The launcher automatically:*
- Verifies Python virtual environment and frontend `node_modules`
- Detects and cleans up any stale orphaned processes on ports `8000` and `5173` (preventing socket binding errors)
- Concurrently launches the FastAPI backend and Vite React dashboard
- Probes health endpoints and opens `http://localhost:5173` in your default browser once live
- Cleanly shuts down both processes when you press `Ctrl+C`

### Option 3: Node / npm Commands
From the project root:
```bash
npm start
# or
npm run dev
```

---

## Manual Execution (Terminal Split)

If you prefer to run the backend and frontend in separate terminals:

### Terminal 1: FastAPI Backend Server
```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run backend on port 8000
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
```
- **Backend API**: `http://localhost:8000`
- **Interactive Swagger Docs**: `http://localhost:8000/docs`
- **Health Check**: `http://localhost:8000/api/health`

### Terminal 2: React Vite Dashboard
```powershell
cd frontend
npm run dev
```
- **Command Center Dashboard**: `http://localhost:5173`

---

## Dependency Setup (For New Machines)

To install all dependencies from scratch on a new machine:

### Option A: One-Click Setup
```cmd
setup.bat
# or in PowerShell
.\setup.ps1
# or using npm
npm run setup
```

### Option B: Manual Setup
```powershell
# 1. Create Python virtual environment & install requirements
python -m venv venv
.\venv\Scripts\python.exe -m pip install --upgrade pip
.\venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Install frontend dependencies
cd frontend
npm install
cd ..
```

---

## Environment Variables (`.env`)

Configure your API keys in the `.env` file at the root of the repository:

```ini
# Groq AI Autonomous Threat Reasoning
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=qwen/qwen3.8-27b

# External Threat Feeds
VIRUSTOTAL_API_KEY=your_virustotal_api_key_here
GOOGLE_SAFE_BROWSING_API_KEY=your_gsb_api_key_here

# Server Configuration
APP_ENV=development
HOST=0.0.0.0
PORT=8000
CORS_ORIGINS=["http://localhost:5173", "http://localhost:3000"]
```

> **Note**: Even if external API keys are omitted or rate-limited, the system seamlessly cascades through built-in threat lab registries, RDAP protocol, and deterministic rule synthesizers so all inspection features remain fully operational.

---

## Running the Verification Test Suite

Run all 35 tests covering lexical extractors, perceptual brand hashing, email parsers, domain age heuristics, and live endpoints:

```powershell
.\test.ps1
# or via npm
npm test
# or direct pytest
$env:PYTHONPATH="."; venv\Scripts\pytest.exe backend/tests/ -v
```

---

## Core Capabilities & Architecture

```
Spam and Threat Detection/
├── start.bat / start.ps1       # One-click dual-server orchestrator & port guard
├── setup.bat / setup.ps1       # Automated dependency installer (Python + Node)
├── test.ps1                    # Automated test runner (35 verification tests)
├── requirements.txt            # Pinned backend dependencies
├── package.json                # Root monorepo scripts runner
├── .env                        # Local environment credentials
│
├── backend/                    # Python FastAPI Server & ML Engine
│   └── app/
│       ├── main.py             # App entry, CORS, and lifespan config
│       ├── config.py           # Pydantic environment settings
│       ├── api/
│       │   ├── endpoints.py    # /analyze-url, /analyze-email, /brand-vault, /compute-phash
│       │   └── schemas.py      # Strict Pydantic input/output contracts
│       └── modules/
│           ├── domain_age.py   # Domain age, WHOIS, RDAP, and NRD (<30d) detector
│           ├── url_extractor.py# Lexical entropy, IP host, and brand spoofing
│           ├── visual_hashing.py# 64-bit DCT pHash and Hamming distance brand vault
│           ├── email_parser.py # RFC822 parsing, header mismatch, link extraction
│           ├── phishing_classifier.py # Random Forest + XGBoost URL ensemble
│           ├── email_classifier.py    # Naive Bayes + XGBoost email ensemble
│           ├── threat_intel.py # VirusTotal v3 & Google Safe Browsing connectors
│           └── llm_explainability.py  # Groq Llama/Qwen CISO reasoning synthesis
│
└── frontend/                   # React + Vite Command Center
    └── src/
        ├── App.jsx             # Tab router & tactile container
        ├── index.css           # Soft-UI light purplish design system tokens
        └── components/
            ├── Navbar.jsx              # Status badges & API modal
            ├── UrlVisionInspector.jsx  # Multi-modal URL & screenshot inspection
            ├── EmailInspector.jsx      # RFC822 email & embedded link analyzer
            ├── BrandVault.jsx          # Visual brand reference database (16 brands)
            ├── Telemetry.jsx           # SHAP/Gini feature weights & performance metrics
            ├── ThreatVerdictCard.jsx   # 6-signal telemetry grid & Domain Age pill
            └── GroqExplanationCard.jsx # Plain-English CISO threat breakdown
```

---

## Port Reference Table

| Service | Port | URL | Description |
| :--- | :--- | :--- | :--- |
| **Vite Frontend Dashboard** | `5173` | `http://localhost:5173` | React Command Center UI |
| **FastAPI Core Backend** | `8000` | `http://localhost:8000` | REST API Engine |
| **Swagger UI Documentation**| `8000` | `http://localhost:8000/docs` | Interactive OpenAPI Explorer |
| **ReDoc Documentation** | `8000` | `http://localhost:8000/redoc`| Alternative API Documentation |
| **Health Probe Endpoint** | `8000` | `http://localhost:8000/api/health` | Live JSON Heartbeat |

---

## License

Developed by the **Department of Computer Science & Engineering**, Malnad College of Engineering (2025–2026). Released under the MIT License.

