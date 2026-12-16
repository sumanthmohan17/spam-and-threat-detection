"""
Autonomous DevOps Controller & Server Watchdog
Tracks Python dependencies, server uptimes, self-healing code checks, and auto-recovery.
"""
import sys
import os
import time
import json
import subprocess
import urllib.request
import ast
import re
from pathlib import Path
from datetime import datetime, timezone

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
VENV_PYTHON = WORKSPACE_DIR / "venv" / "Scripts" / "python.exe"
REQUIREMENTS_FILE = WORKSPACE_DIR / "requirements.txt"
STATUS_FILE = WORKSPACE_DIR / "devops_status.json"
ALERTS_LOG = WORKSPACE_DIR / "devops_alerts.log"

BACKEND_URL = "http://localhost:8000/api/health"
FRONTEND_URL = "http://localhost:5173"

def log_alert(message: str, level: str = "INFO"):
    timestamp = datetime.now(timezone.utc).isoformat()
    entry = f"[{timestamp}] [{level}] {message}\n"
    print(entry, end="", flush=True)
    try:
        with open(ALERTS_LOG, "a", encoding="utf-8") as f:
            f.write(entry)
    except Exception:
        pass

def check_http(url: str, timeout: float = 2.5) -> bool:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "DevOps-Watcher/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status in (200, 304)
    except Exception:
        return False

def audit_dependencies():
    """
    Scans Python files for imports and cross-checks against requirements.txt.
    Appends missing packages and executes pip install.
    """
    py_files = list(WORKSPACE_DIR.glob("backend/**/*.py"))
    stdlib = getattr(sys, "stdlib_module_names", set())

    PACKAGE_MAP = {
        "PIL": "Pillow",
        "sklearn": "scikit-learn",
        "dotenv": "python-dotenv",
        "whois": "python-whois",
        "yaml": "PyYAML",
        "cv2": "opencv-python",
        "bs4": "beautifulsoup4",
    }

    found_imports = set()
    for f in py_files:
        try:
            tree = ast.parse(f.read_text(encoding="utf-8"), filename=str(f))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for n in node.names:
                        top = n.name.split(".")[0]
                        found_imports.add(top)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    top = node.module.split(".")[0]
                    found_imports.add(top)
        except Exception:
            continue

    req_text = REQUIREMENTS_FILE.read_text(encoding="utf-8") if REQUIREMENTS_FILE.exists() else ""
    req_packages = set()
    for line in req_text.splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            pkg = re.split(r"[=<>]", line)[0].strip().lower().replace("_", "-").replace("[standard]", "")
            req_packages.add(pkg)

    INTERNAL_MODULES = {"backend", "app", "main", "scripts", "modules", "tests", "api"}
    missing = []
    for imp in sorted(found_imports):
        if imp in stdlib or imp in INTERNAL_MODULES or imp.startswith("backend"):
            continue
        pkg_name = PACKAGE_MAP.get(imp, imp)
        norm_name = pkg_name.lower().replace("_", "-")
        if norm_name not in req_packages:
            missing.append(pkg_name)

    if missing:
        log_alert(f"Discovered unlisted dependencies: {missing}", "WARNING")
        with open(REQUIREMENTS_FILE, "a", encoding="utf-8") as f:
            for m in missing:
                f.write(f"\n{m}\n")
        log_alert(f"Appended {missing} to requirements.txt", "INFO")

        py_exe = str(VENV_PYTHON) if VENV_PYTHON.exists() else sys.executable
        try:
            subprocess.run([py_exe, "-m", "pip", "install", *missing], check=True, capture_output=True)
            log_alert(f"Successfully installed missing dependencies: {missing}", "SUCCESS")
        except Exception as e:
            log_alert(f"Failed to install dependencies {missing}: {e}", "ERROR")

    return missing

def verify_code_syntax() -> list:
    """
    Compiles all Python files to detect syntax errors before rebooting.
    """
    errors = []
    py_files = list(WORKSPACE_DIR.glob("backend/**/*.py"))
    for f in py_files:
        try:
            ast.parse(f.read_text(encoding="utf-8"), filename=str(f))
        except SyntaxError as e:
            err_msg = f"SyntaxError in {f.name} line {e.lineno}: {e.msg}"
            errors.append(err_msg)
            log_alert(err_msg, "CRITICAL")
    return errors

def ensure_services_running(backend_ok: bool, frontend_ok: bool, syntax_errors: list):
    py_exe = str(VENV_PYTHON) if VENV_PYTHON.exists() else sys.executable

    # If backend is down and syntax is clean, auto-restart FastAPI
    if not backend_ok:
        if len(syntax_errors) > 0:
            log_alert(f"Cannot boot backend due to syntax errors: {syntax_errors}", "ERROR")
        else:
            log_alert("Backend on port 8000 is OFFLINE. Triggering auto-recovery...", "WARNING")
            try:
                subprocess.Popen(
                    [py_exe, "-m", "uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"],
                    cwd=str(WORKSPACE_DIR),
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
                )
                log_alert("FastAPI backend Uvicorn reboot command dispatched.", "SUCCESS")
            except Exception as e:
                log_alert(f"Failed to spawn backend process: {e}", "CRITICAL")

    # If frontend is down, auto-restart Vite
    if not frontend_ok:
        log_alert("Frontend on port 5173 is OFFLINE. Triggering auto-recovery...", "WARNING")
        frontend_dir = WORKSPACE_DIR / "frontend"
        try:
            cmd = "node node_modules/vite/bin/vite.js --port 5173 --host 0.0.0.0"
            subprocess.Popen(
                ["powershell", "-Command", cmd],
                cwd=str(frontend_dir),
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
            )
            log_alert("Vite frontend reboot command dispatched.", "SUCCESS")
        except Exception as e:
            log_alert(f"Failed to spawn frontend process: {e}", "CRITICAL")

def update_status(backend_ok: bool, frontend_ok: bool, syntax_errors: list):
    status = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "backend": {
            "url": BACKEND_URL,
            "healthy": backend_ok,
            "status": "ONLINE" if backend_ok else "OFFLINE"
        },
        "frontend": {
            "url": FRONTEND_URL,
            "healthy": frontend_ok,
            "status": "ONLINE" if frontend_ok else "OFFLINE"
        },
        "syntax_check": {
            "clean": len(syntax_errors) == 0,
            "error_count": len(syntax_errors),
            "errors": syntax_errors
        }
    }
    try:
        with open(STATUS_FILE, "w", encoding="utf-8") as f:
            json.dump(status, f, indent=2)
    except Exception:
        pass

def run_once(auto_recover: bool = True):
    syntax_errs = verify_code_syntax()
    audit_dependencies()
    backend_ok = check_http(BACKEND_URL)
    frontend_ok = check_http(FRONTEND_URL)
    
    if auto_recover and (not backend_ok or not frontend_ok):
        ensure_services_running(backend_ok, frontend_ok, syntax_errs)
        # Re-check after 3 seconds grace period
        time.sleep(3)
        backend_ok = check_http(BACKEND_URL)
        frontend_ok = check_http(FRONTEND_URL)

    update_status(backend_ok, frontend_ok, syntax_errs)
    log_alert(f"Status Summary: Backend={'ONLINE' if backend_ok else 'OFFLINE'}, Frontend={'ONLINE' if frontend_ok else 'OFFLINE'}, SyntaxErrors={len(syntax_errs)}")
    return {
        "backend": backend_ok,
        "frontend": frontend_ok,
        "syntax_errors": syntax_errs
    }

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "check"
    if mode == "check":
        res = run_once(auto_recover=True)
        print(json.dumps(res, indent=2))
    elif mode == "loop":
        log_alert("Autonomous DevOps Watchdog daemon started.", "INFO")
        while True:
            try:
                run_once(auto_recover=True)
            except Exception as ex:
                log_alert(f"Watcher loop exception: {ex}", "ERROR")
            time.sleep(15)
