# Unified Phishing & Email Spam Threat Detection System

A cybersecurity project that combines phishing-URL inspection and email-spam analysis in a single web application. It includes a React dashboard, a FastAPI backend, machine-learning classifiers, domain and URL signals, threat-intelligence integrations, and AI-generated explanations.

## Features

- **URL inspection:** lexical URL analysis, suspicious-host checks, domain-age signals, and phishing classification.
- **Email inspection:** RFC 822 email parsing, header analysis, link extraction, and spam classification.
- **Machine learning:** ensemble-based classification using Random Forest, XGBoost, and Naive Bayes components (as configured in the project).
- **Threat intelligence:** integrations for VirusTotal and Google Safe Browsing, when API keys are configured.
- **Visual brand checks:** perceptual image hashing (pHash) to compare submitted images against the project's brand reference data.
- **AI explanations:** Groq-powered explanations when a valid API key is configured.
- **Web interface:** React + Vite dashboard.
- **Browser extension:** Chrome extension source is included in the `extension/` directory.

> **Note:** Detection results are intended as security guidance, not a guarantee that a URL or email is safe. External services may have API limits or require credentials.

## Technology Stack

| Area | Technologies |
|---|---|
| Frontend | React, Vite, Tailwind CSS |
| Backend | Python, FastAPI, Uvicorn, Pydantic |
| Machine learning | scikit-learn, XGBoost, Naive Bayes, pandas, NumPy |
| URL / domain analysis | tldextract, WHOIS/RDAP-related lookups, Beautiful Soup |
| Image analysis | Pillow, ImageHash (pHash) |
| Threat intelligence / AI | VirusTotal, Google Safe Browsing, Groq |
| Testing | Pytest |

## Project Structure

```text
.
├── backend/              # FastAPI application, API routes, ML and analysis modules
├── frontend/             # React + Vite dashboard
├── extension/            # Browser extension source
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
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
cd YOUR_REPOSITORY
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
- SMTP settings (`SMTP_USER`, `SMTP_PASSWORD`, and related values) if using email/OTP functionality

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

## Run tests

From the repository root, activate the Python virtual environment and run:

```bash
python -m pytest backend/tests/ -v
```

## Browser extension

The extension source is in the `extension/` folder. To load it in a Chromium-based browser, open the browser's Extensions page, enable **Developer mode**, choose **Load unpacked**, and select the repository's `extension/` directory. Review the extension permissions and behavior before enabling it.

## Configuration and security

- Keep `.env` out of version control. The repository's `.env.example` is a template; replace its placeholder values locally.
- Never paste real credentials into source files, screenshots, issue reports, or commits.
- If a credential was accidentally committed or shared, revoke/rotate it. Removing it in a later commit does not erase it from Git history.
- Use the application only with URLs, emails, and data you are authorized to analyze.

## License

The project metadata specifies the MIT License. Include a `LICENSE` file in the repository if you intend to distribute it under that license.
