# Unified Phishing & Email Spam Threat Detection System

A cybersecurity project that combines phishing-URL inspection and email-spam analysis in a single web application. It includes a React dashboard, a FastAPI backend, machine-learning classifiers, domain and URL signals, threat-intelligence integrations, and AI-generated explanations.

## Features

- **URL inspection:** lexical URL analysis, suspicious-host checks, domain-age signals, SSL/TLS inspection, and phishing classification.
- **Email inspection:** RFC 822 / `.eml` parsing, SPF/DKIM/DMARC header checks, link extraction, link-to-text anchor mismatch detection, and spam/phishing/malware classification.
- **Machine learning:** ensemble-based classification using Random Forest, XGBoost, and Naive Bayes components with pre-trained models in `backend/app/data/trained_models/`.
- **Threat intelligence:** integrations for VirusTotal, Google Safe Browsing, and PhishTank, when API keys / feeds are available.
- **Visual brand checks:** 64-bit perceptual image hashing (pHash) against 37 brand logos in `backend/app/data/brand_logos/`.
- **AI explanations:** Groq-powered plain-English explanations when a valid API key is configured (with a deterministic fallback when offline).
- **Authentication & account management:** SQLite-backed user registration and sign-in (`PBKDF2-HMAC-SHA256` password hashing, disposable-email blocking, one-time 6-digit SMTP email verification on sign-up, server-verified session tokens, and an Account Settings view).
- **Web interface:** React + Vite dashboard with URL Inspector, Email Inspector, Brand Vault, Telemetry & Scan History, and Threat Guide.
- **Browser extension:** Manifest V3 Chrome extension in `extension/` that scans active-tab URLs directly without requiring dashboard login.

> **Note:** Detection results are intended as security guidance, not a guarantee that a URL or email is safe. External services may have API limits or require credentials.

## Technology Stack

| Area | Technologies |
|---|---|
| Frontend | React, Vite, Tailwind CSS |
| Backend | Python, FastAPI, Uvicorn, Pydantic |
| Machine learning | scikit-learn, XGBoost, Naive Bayes, pandas, NumPy |
| URL / domain analysis | tldextract, WHOIS/RDAP-related lookups, Beautiful Soup |
| Image analysis | Pillow, ImageHash (pHash) |
| Threat intelligence / AI | VirusTotal, Google Safe Browsing, PhishTank, Groq |
| Authentication & storage | SQLite (`sqlite3`), PBKDF2-HMAC-SHA256, SMTP (`smtplib`) |
| Testing | Pytest |

## Project Structure

```text
.
├── backend/              # FastAPI application, API routes, ML and analysis modules
├── frontend/             # React + Vite dashboard
├── extension/            # Chrome extension (Manifest V3)
├── scripts/              # DevOps watchdog / dependency & server check helpers
├── requirements.txt      # Python dependencies
├── package.json          # Root scripts
├── setup.bat / setup.ps1 # Windows setup helpers
├── start.bat / start.ps1 # Windows launch helpers
├── test.ps1              # Windows test helper
└── .env.example          # Environment variable template
```

## Prerequisites

- Python 3.10 or later
- Node.js and npm
- Git
- API keys only for the optional external integrations you intend to use

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/sumanthmohan17/spam-and-threat-detection.git
cd spam-and-threat-detection
```

### 2. Configure environment variables

Create your local `.env` file by copying the example:

**Windows PowerShell**
```powershell
Copy-Item .env.example .env
```

**macOS / Linux**
```bash
cp .env.example .env
```

Open `.env` and add your own API credentials as needed:

- `GROQ_API_KEY`
- `VIRUSTOTAL_API_KEY`
- `GOOGLE_SAFE_BROWSING_API_KEY`
- SMTP settings (`SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM`, `SMTP_USE_TLS`) — required to send the 6-digit verification email when new users register (supports any SMTP relay such as Brevo or Gmail App Passwords). Regular sign-in uses Email + Password only.

Do not commit `.env` or publish API keys, passwords, tokens, or other secrets.

### 3. Install backend dependencies

From the repository root:

```bash
python -m venv venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows Command Prompt**
```cmd
venv\Scripts\activate.bat
```

**macOS / Linux**
```bash
source venv/bin/activate
```

Then install dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Install frontend dependencies

```bash
cd frontend
npm install
cd ..
```

## Run the application

Open two terminals from the repository root.

**Terminal 1 — Backend**

Activate the virtual environment, then run:

```bash
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

**Terminal 2 — Frontend**

```bash
cd frontend
npm run dev
```

Open the dashboard at: <http://localhost:5173>

Backend API: <http://localhost:8000>

Interactive API documentation: <http://localhost:8000/docs>

Health endpoint: <http://localhost:8000/api/health>

### Windows helper scripts

The repository also includes Windows setup and launch scripts. From the project root, you can use:

```powershell
.\setup.ps1
.\start.ps1
```

Or run `setup.bat` / `start.bat` from Command Prompt or File Explorer.

## Datasets & Model Training

Pre-trained models are already included in `backend/app/data/trained_models/`. To re-download public datasets (OpenPhish, UCI PhiUSIIL, and Hugging Face phishing/spam corpora) into `backend/app/data/raw/` and retrain the models:

```bash
python backend/scripts/dataset_preprocessing.py
python backend/scripts/train_models.py
```

## Run tests

From the repository root, activate the Python virtual environment and run:

```bash
python -m pytest backend/tests/ -v
```

## Browser extension

The extension source is in the `extension/` folder. To load it in a Chromium-based browser, open the browser's Extensions page, enable **Developer mode**, choose **Load unpacked**, and select the repository's `extension/` directory. Review the extension permissions and behavior before enabling it.

## Configuration and security

- Keep `.env` and `backend/app/data/users.db` out of version control (both are excluded in `.gitignore`; `users.db` is created automatically at runtime). The repository's `.env.example` is a template; replace its placeholder values locally.
- Never paste real credentials into source files, screenshots, issue reports, or commits.
- If a credential was accidentally committed or shared, revoke/rotate it. Removing it in a later commit does not erase it from Git history.
- Use the application only with URLs, emails, and data you are authorized to analyze.

## License

The project metadata specifies the MIT License. Include a `LICENSE` file in the repository if you intend to distribute it under that license.
