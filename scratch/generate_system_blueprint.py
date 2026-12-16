"""
Script to generate the comprehensive, immutable system_blueprint.json
"""
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

blueprint = {
    "metadata": {
        "blueprint_version": "1.0.0",
        "created_at": "2026-11-02T23:15:00+05:30",
        "author": "Rigorous Principal DevOps Engineer & Systems Architect",
        "system_name": "Unified Phishing and Email Spam Detection System",
        "repository_root": str(ROOT_DIR),
        "purpose": "Immutable single source of truth for complete full-stack architecture, layout dimensions, API contracts, and runtime recovery"
    },
    "frontend_layout_matrix": {
        "framework": {
            "core": "React 18.3.1",
            "bundler": "Vite 5.4.21",
            "styling": "Tailwind CSS 3.4.19 + Custom Tactile Soft-UI Design System",
            "icons": "Lucide React 0.344.0",
            "http_client": "Axios 1.20.0 (with AbortSignal cancellation support)"
        },
        "design_tokens": {
            "css_custom_properties": {
                "--neo-bg": "#f3f0f9 (Backdrop background)",
                "--neo-surface": "#f9f6fd (Primary tactile card surface)",
                "--neo-surface-warm": "#f4eefa (Header and secondary panel surface)",
                "--neo-surface-card": "#f8f4fc (Card body surface)",
                "--neo-shadow-d": "rgba(155, 140, 190, 0.32) (Ambient dark purplish drop shadow)",
                "--neo-shadow-l": "rgba(255, 255, 255, 0.98) (Specular white highlight shadow)",
                "--neo-shadow-warm": "rgba(130, 115, 175, 0.16) (Warm lavender rim shadow)",
                "--neo-inset-bg": "#ece5f6 (Debossed well background)",
                "--neo-inset-deep": "#e6ddf2 (Deeper inset well for textarea inputs)",
                "--neo-inset-border": "rgba(185, 170, 220, 0.45) (Debossed well border)",
                "--neo-text-main": "#181c2e (Primary high-contrast dark text)",
                "--neo-text-body": "#2e334a (Body copy text)",
                "--neo-text-muted": "#626983 (Secondary informational text)",
                "--neo-text-faint": "#8e95ac (Subtle captions and timestamps)",
                "--neo-accent": "#6366f1 (Primary indigo brand accent)",
                "--neo-accent-glow": "rgba(99, 102, 241, 0.32)",
                "--neo-purple": "#7c3aed (Module 2 email / Groq purple accent)",
                "--neo-danger": "#dc2626 (Phishing / critical threat alert)",
                "--neo-warning": "#d97706 (Spam / review required alert)",
                "--neo-success": "#059669 (Verified safe clean alert)",
                "--neo-radius": "20px (Primary card corner radius)",
                "--neo-radius-sm": "14px (Secondary input and button corner radius)",
                "--neo-radius-xs": "9px (Small badge corner radius)"
            },
            "custom_utility_classes": {
                ".neo-card": "Raised tactile porcelain card with dual dark/light shadow and 1px crisp white highlight border",
                ".neo-card-sm": "Medium tactile raised container for badges, headers, and toolbars",
                ".neo-card-xs": "Small tactile icon wrapper",
                ".neo-inset": "Debossed well for inputs and status preview containers",
                ".neo-inset-deep": "Deep debossed well for high-contrast code and email textareas",
                ".neo-btn": "Physical tactile raised button with hover elevation and active deboss",
                ".neo-btn-primary": "Sleek indigo gradient CTA button (linear-gradient(135deg, #6366f1 0%, #4f46e5 100%))",
                ".neo-btn-purple": "Vibrant violet gradient CTA button (linear-gradient(135deg, #7c3aed 0%, #6d28d9 100%))",
                ".neo-badge": "Pill capsule badge for status chips and metrics",
                ".neo-dot": "Pulsing/solid status indicator dot",
                ".neo-progress-track": "Debossed progress bar track in soft lavender (#e2daf0)",
                ".neo-progress-fill": "Elevated dynamic progress bar indicator"
            },
            "typography": {
                "font_sans": "Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif",
                "font_headings": "Nunito, -apple-system, BlinkMacSystemFont, sans-serif (weight: 800/900)",
                "font_mono": "JetBrains Mono, ui-monospace, Menlo, Monaco, Consolas, monospace"
            }
        },
        "navigation_selection_matrix": {
            "component_path": "frontend/src/components/Navbar.jsx",
            "container_dimensions": {
                "height": "62px (fixed shrink-0)",
                "background": "#f9f6fd",
                "border_bottom": "1px solid rgba(255, 255, 255, 0.95)",
                "box_shadow": "0 4px 18px rgba(155, 140, 190, 0.22)",
                "padding": "0 24px (px-6)",
                "z_index": 40
            },
            "pills_tray_dimensions": {
                "container_class": "flex items-center gap-1.5 p-1.5 neo-inset",
                "border_radius": "16px",
                "background": "#ece5f6",
                "pill_button_padding": "6px 16px",
                "pill_button_radius": "12px",
                "active_pill_style": "background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%), color: #ffffff, font-weight: 800",
                "inactive_pill_style": "background: transparent, color: #4b5563, font-weight: 700"
            },
            "exact_tabs": [
                {
                    "id": "url",
                    "label": "URL & Vision",
                    "icon": "Globe",
                    "target_component": "UrlVisionInspector",
                    "purpose": "Module 1: Lexical URL feature extraction, 64-bit pHash screenshot impersonation, Domainee domain age, SSL/TLS certificate tracking, PhishTank blocklist, VirusTotal v3, and Groq LLM synthesis"
                },
                {
                    "id": "email",
                    "label": "Email & Links",
                    "icon": "Sparkles",
                    "target_component": "EmailInspector",
                    "purpose": "Module 2: Primary text-body urgency gatekeeper, Naive Bayes + XGBoost ensemble, Link-to-Text Mismatch Matrix, and downstream hyperlink verification layer"
                },
                {
                    "id": "brand",
                    "label": "Brand Vault",
                    "icon": "Database",
                    "target_component": "BrandVault",
                    "purpose": "Visual Brand Perceptual Hash Reference Catalog (37 major institutions with official domains and Hamming distance thresholds)"
                },
                {
                    "id": "telemetry",
                    "label": "Telemetry",
                    "icon": "Radio",
                    "target_component": "Telemetry",
                    "purpose": "Ensemble performance benchmarks, cross-validation metrics, feature weighting breakdown, and 4-vector threat definitions"
                }
            ],
            "expansion_invariance_rules": {
                "rule_1": "Navbar uses shrink-0 with fixed height 62px. Adding new tabs must append to NAV_ITEMS array and TAB_REGISTRY object.",
                "rule_2": "The pills tray uses flex-row with overflow-x-auto, ensuring that adding a 5th tab (e.g. Gmail OAuth) will not warp header height or cause vertical element clipping.",
                "rule_3": "State binding must always use isolated string ID toggle (activeTab). Tab components must never share mutable reference handles or leak asynchronous state across activeTab changes."
            }
        },
        "component_hierarchy_and_layout_wrappers": {
            "root_wrapper": {
                "component": "frontend/src/App.jsx",
                "html_element": "div",
                "tailwind_classes": "h-screen flex flex-col overflow-hidden select-none",
                "inline_styles": {"background": "#f3f0f9", "fontFamily": "'Inter', sans-serif"},
                "children": [
                    "Navbar (height: 62px, shrink-0)",
                    "main (flex-1 min-h-0 overflow-hidden, padding: 12px 22px 10px)",
                    "footer (height: 36px, shrink-0, background: #f9f6fd, borderTop: 1px solid rgba(255, 255, 255, 0.95))"
                ]
            },
            "error_boundary_layer": {
                "component": "frontend/src/components/ErrorBoundary.jsx",
                "pattern": "React Class Component componentDidCatch / getDerivedStateFromError",
                "wrapper": "<ErrorBoundary key={activeTab} viewName={currentTab.label}>",
                "failure_containment": "Catches render and lifecycle crashes locally. Renders isolated soft-UI error card with reload button. Completely prevents global white-screen collapse."
            },
            "view_url_vision_inspector": {
                "file": "frontend/src/components/UrlVisionInspector.jsx",
                "layout_type": "12-Column Responsive Bento Grid",
                "grid_wrapper": "flex-1 min-h-0 grid grid-cols-12 gap-3.5",
                "state_variables": [
                    {"name": "url", "type": "string", "default": "''", "description": "Target inspection URL string"},
                    {"name": "pageText", "type": "string", "default": "''", "description": "Visible page text for social engineering analysis"},
                    {"name": "phashHex", "type": "string", "default": "''", "description": "64-bit hexadecimal perceptual hash"},
                    {"name": "loading", "type": "boolean", "default": "false", "description": "Analysis in-flight loading state"},
                    {"name": "result", "type": "object | null", "default": "null", "description": "FastAPI UrlAnalysisResponse response payload"},
                    {"name": "error", "type": "string | null", "default": "null", "description": "Inspection error banner text"},
                    {"name": "selectedFile", "type": "File | null", "default": "null", "description": "Uploaded screenshot image file"},
                    {"name": "imagePreview", "type": "string | null", "default": "null", "description": "Object URL string for screenshot preview"},
                    {"name": "uploadingImage", "type": "boolean", "default": "false", "description": "Perceptual hashing upload status"},
                    {"name": "visualMatchInfo", "type": "object | null", "default": "null", "description": "Immediate brand match metadata from pHash upload"},
                    {"name": "isDragging", "type": "boolean", "default": "false", "description": "File drag-over visual feedback toggle"}
                ],
                "refs": [
                    {"name": "reportRef", "type": "useRef", "purpose": "Scroll target for results pane"},
                    {"name": "abortControllerRef", "type": "useRef", "purpose": "Cancels in-flight URL threat evaluation on unmount or tab switch"},
                    {"name": "imageAbortRef", "type": "useRef", "purpose": "Cancels in-flight pHash computation on unmount or file reset"},
                    {"name": "fileInputRef", "type": "useRef", "purpose": "HTML file input reference"}
                ],
                "left_column": {
                    "span": "col-span-5 neo-card p-3.5 flex flex-col gap-2.5 min-h-0",
                    "components": [
                        "Target Website URL input field with Analyze URL CTA button (.neo-btn-primary)",
                        "Visible Page Text & Content textarea (.neo-inset-deep)",
                        "Visual Brand Impersonation Matcher dropzone with drag-and-drop file upload, instant pHash generation, and clear button"
                    ]
                },
                "right_column": {
                    "span": "col-span-7 flex flex-col min-h-0 h-full",
                    "results_pane": "overflow-y-auto thin-scrollbar h-full pr-1.5 flex flex-col gap-3",
                    "components_rendered": [
                        "ThreatVerdictCard (Primary verdict, confidence score, risk level badge, 4-metric risk telemetry row)",
                        "Visual Brand Impersonation Matcher Card (Matched brand, Hamming distance, authentic vs spoofed status)",
                        "6-Signal Radar Feature Breakdown Grid (Domain Entropy, Subdomain Depth, IP Host, Shortener, Visual Match, HTTPS)",
                        "Multi-Signal Threat Intelligence Engine Card (PhishTank Community Blocklist, VirusTotal v3 70+ security vendors, Domainee Domain Age & NRD flag, Native SSL/TLS Certificate inspection)",
                        "GroqExplanationCard (Llama-3.3-70b plain-English reasoning, executive summary, technical risk breakdown, countermeasures checklist, recommended action badge)"
                    ]
                }
            },
            "view_email_inspector": {
                "file": "frontend/src/components/EmailInspector.jsx",
                "layout_type": "12-Column Responsive Bento Grid",
                "grid_wrapper": "flex-1 min-h-0 grid grid-cols-12 gap-3.5",
                "state_variables": [
                    {"name": "rawEmail", "type": "string", "default": "''", "description": "Raw RFC822 / plain email text"},
                    {"name": "loading", "type": "boolean", "default": "false", "description": "Analysis in-flight indicator"},
                    {"name": "result", "type": "object | null", "default": "null", "description": "FastAPI EmailAnalysisResponse payload"},
                    {"name": "error", "type": "string | null", "default": "null", "description": "Error banner text"}
                ],
                "refs": [
                    {"name": "reportRef", "type": "useRef", "purpose": "Scroll target for results stream"},
                    {"name": "abortControllerRef", "type": "useRef", "purpose": "Lifecycle AbortController cancelling in-flight email analysis on unmount or preset change"}
                ],
                "left_column": {
                    "span": "col-span-5 neo-card p-3.5 flex flex-col min-h-0",
                    "components": [
                        "Top label with 'Ctrl+Enter to Run' badge and Clear button",
                        "Raw RFC822 / Plain Email textarea (.neo-inset-deep, JetBrains Mono font)",
                        "Footer row with extraction note and Analyze Email CTA button (.neo-btn-purple)"
                    ]
                },
                "right_column": {
                    "span": "col-span-7 flex flex-col min-h-0 h-full",
                    "results_pane": "overflow-y-auto thin-scrollbar h-full pr-1.5 flex flex-col gap-3",
                    "components_rendered": [
                        "EmailPrimaryVerdictCard: Primary Dashboard Top Verdict judging message body (SPAM, PROMOTIONAL, LEGITIMATE SAFE) with Panic / Coercion Score progress bar and Repetition Density progress bar",
                        "EmailVectorsGrid: Dynamic 4-vector threat matrix (Phishing Infiltration, Spam Campaigns, Malware Delivery, Legitimate Correspondence)",
                        "Machine Learning Ensemble Telemetry Card: Phase-I Multinomial Naive Bayes + XGBoost probabilities across 4 categories",
                        "Header Analysis & Threat Indicators Grid: From, Subject, Reply-To, Mismatch flags, Sender CSV Allowlist verification, Brand Spoofing Anomaly status",
                        "Link-to-Text Mismatch Matrix Card: Evaluates HTML anchor tags, comparing visible text vs href destination, flagging Critical Deceptive Link anomalies",
                        "Downstream Link Verification Layer Card: Extracted URLs evaluated against PhishTank, VirusTotal, Domain Age, and SSL trackers with status badge ('Contains Phishing Infrastructure', 'Clean Downstream Links')",
                        "GroqExplanationCard: Text-first executive summary, technical risk breakdown, countermeasures, recommended action badge"
                    ]
                }
            },
            "view_brand_vault": {
                "file": "frontend/src/components/BrandVault.jsx",
                "layout_type": "Searchable Tactile Grid Catalog",
                "state_variables": [
                    {"name": "brands", "type": "Array<object>", "default": "fallbackCatalog (37 brands)", "description": "Loaded reference brand vault"},
                    {"name": "loading", "type": "boolean", "default": "false", "description": "API refresh indicator"},
                    {"name": "error", "type": "string | null", "default": "null", "description": "Error banner text"},
                    {"name": "copiedIdx", "type": "number | null", "default": "null", "description": "Index of copied pHash with 2s timeout"},
                    {"name": "searchQuery", "type": "string", "default": "''", "description": "Active brand search filter"},
                    {"name": "selectedCategory", "type": "string", "default": "'All'", "description": "Selected category filter"}
                ],
                "refs": [
                    {"name": "abortControllerRef", "type": "useRef", "purpose": "Cancels in-flight brand vault fetch on unmount or manual reload"}
                ],
                "structure": [
                    "Header bar with total brand count badge and Refresh Vault button",
                    "Category filter tray (All, Technology & Cloud, Financial & Banking, E-Commerce & Retail, Logistics & Delivery, Social Media & Gaming, Streaming & Media)",
                    "Search input box with icon and clear button",
                    "Responsive grid (grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5) rendering 37 brand cards with official domain badges, 64-bit hexadecimal pHash, copy button, and Hamming threshold"
                ]
            },
            "view_telemetry": {
                "file": "frontend/src/components/Telemetry.jsx",
                "layout_type": "Model Performance & Telemetry Dashboard",
                "structure": [
                    "Header bar with 'Ensemble Telemetry Active' glowing green dot",
                    "4 Key Benchmark Cards (Unified Accuracy Target: 97-98%, Module 1 RF+XGB: 100.0%, Module 2 NB+XGB: 100.0%, Inference Latency: <120ms)",
                    "Feature Weighting Matrix (Shannon Entropy, Subdomains, IP Host, Shortener, Visual Match, Non-HTTPS)",
                    "4-Vector Threat Classification Explanations (Phishing, Spam, Malware, Legitimate)"
                ]
            }
        }
    },
    "backend_architecture": {
        "server_runtime": {
            "entrypoint": "backend/app/main.py",
            "framework": "FastAPI (ASGI)",
            "server": "Uvicorn",
            "host": "0.0.0.0",
            "port": 8000,
            "config_loader": "backend/app/config.py (pydantic-settings BaseSettings reading .env)"
        },
        "middleware_stack": [
            {
                "name": "global_resilience_middleware",
                "type": "HTTP Middleware (@app.middleware('http'))",
                "function": "global_resilience_middleware(request: Request, call_next)",
                "behavior": "Catches all unhandled exceptions across any route. Logs traceback and returns standard 500 JSON response: {'success': False, 'data': None, 'error': ..., 'detail': ..., 'trace': ..., 'status_code': 500}. Completely prevents Uvicorn worker process crashes or hung TCP connections."
            },
            {
                "name": "CORSMiddleware",
                "type": "FastAPI Middleware",
                "configuration": {
                    "allow_origins": ["*"],
                    "allow_credentials": True,
                    "allow_methods": ["*"],
                    "allow_headers": ["*"]
                }
            }
        ],
        "centralized_exception_handlers": [
            {
                "exception": "starlette.exceptions.HTTPException",
                "status_code": "exc.status_code (e.g. 400, 404, 422)",
                "payload": {"success": False, "data": None, "error": "exc.detail", "detail": "exc.detail", "trace": None, "status_code": "exc.status_code"}
            },
            {
                "exception": "fastapi.exceptions.RequestValidationError",
                "status_code": 422,
                "payload": {"success": False, "data": None, "error": "Validation Error: ...", "detail": "Validation Error: ...", "trace": None, "status_code": 422}
            },
            {
                "exception": "Exception (Generic Uncaught)",
                "status_code": 500,
                "payload": {"success": False, "data": None, "error": "Internal Server Error: ...", "detail": "Internal Server Error: ...", "trace": "traceback.format_exc()", "status_code": 500}
            }
        ],
        "api_endpoints": [
            {
                "path": "/api/health",
                "methods": ["GET"],
                "request_payload": None,
                "response_model": "HealthResponse",
                "response_schema": {
                    "success": "bool (True)",
                    "data": "Optional[Dict[str, Any]]",
                    "error": "Optional[str] (None)",
                    "trace": "Optional[str] (None)",
                    "status": "str ('online')",
                    "app_name": "str",
                    "environment": "str ('development')",
                    "version": "str ('1.0.0')"
                },
                "upstream_integrations": []
            },
            {
                "path": "/api/compute-phash",
                "methods": ["POST"],
                "request_payload": "multipart/form-data: file: UploadFile (PNG, JPG, WEBP, GIF)",
                "response_model": "PhashComputeResponse",
                "response_schema": {
                    "success": "bool (True)",
                    "data": "Optional[Dict[str, Any]]",
                    "error": "Optional[str] (None)",
                    "trace": "Optional[str] (None)",
                    "phash_hex": "Optional[str] (16-char hex, e.g. '8f0f0f0f0f0f0f0f')",
                    "filename": "str",
                    "visual_match": {
                        "matched_brand": "Optional[str]",
                        "closest_brand": "Optional[str]",
                        "hamming_distance": "int (0-64)",
                        "is_impersonation_detected": "bool",
                        "is_authentic_brand": "bool",
                        "threshold": "int (12)",
                        "impersonation_source": "Optional[str]"
                    }
                },
                "upstream_integrations": ["Pillow", "ImageHash (64-bit DCT pHash)"]
            },
            {
                "path": "/api/check-domain-age",
                "methods": ["GET"],
                "query_params": {"domain": "str (required)"},
                "response_model": "Dict[str, Any]",
                "response_schema": {
                    "domain": "str",
                    "age_in_days": "Optional[int]",
                    "age_formatted": "str",
                    "creation_date": "Optional[str]",
                    "is_nrd": "bool (age < 30 days)",
                    "risk_level": "str ('CRITICAL' | 'HIGH' | 'MODERATE' | 'LOW' | 'SAFE' | 'UNKNOWN')",
                    "summary": "str",
                    "source": "str ('Domainee API' | 'RDAP' | 'WHOIS' | 'Mock Sandbox Simulation')"
                },
                "upstream_integrations": ["Domainee API (timeout=4.5s)", "RDAP (timeout=3.5s)", "python-whois (timeout=2.5s)"]
            },
            {
                "path": "/api/check-ssl-cert",
                "methods": ["GET"],
                "query_params": {"url": "str (required)"},
                "response_model": "Dict[str, Any]",
                "response_schema": {
                    "has_ssl": "bool",
                    "cert_age_in_days": "Optional[int]",
                    "cert_age_formatted": "str",
                    "issuer_organization": "str",
                    "not_before": "str",
                    "not_after": "str",
                    "is_self_signed": "bool",
                    "is_newly_minted": "bool",
                    "risk_level": "str ('CRITICAL' | 'HIGH' | 'SAFE' | 'UNKNOWN')",
                    "summary": "str"
                },
                "upstream_integrations": ["Native Python socket + ssl.create_default_context() (port 443, timeout=3.0s)"]
            },
            {
                "path": "/api/analyze-url",
                "methods": ["POST"],
                "request_payload": "UrlAnalysisRequest: { url: str, page_text: Optional[str] = '', phash_hex: Optional[str] = None }",
                "response_model": "UrlAnalysisResponse",
                "response_schema": {
                    "success": "bool (True)",
                    "data": "Optional[Dict[str, Any]]",
                    "error": "Optional[str] (None)",
                    "trace": "Optional[str] (None)",
                    "url": "str",
                    "verdict": "str ('PHISHING' | 'SAFE')",
                    "confidence_score": "float (0.0 to 1.0)",
                    "url_features": {
                        "domain": "str",
                        "entropy": "float",
                        "url_length": "int",
                        "subdomain_count": "int",
                        "uses_ip": "bool",
                        "is_shortened": "bool",
                        "is_typosquatted": "bool",
                        "target_brand": "Optional[str]",
                        "is_brand_spoofed": "bool",
                        "is_official_domain": "bool",
                        "is_high_authority": "bool"
                    },
                    "visual_match": "Dict[str, Any] (pHash match details)",
                    "threat_intel": {
                        "status": "str",
                        "total_flags": "int",
                        "malicious_count": "int",
                        "suspicious_count": "int",
                        "harmless_count": "int",
                        "total_engines": "int",
                        "is_flagged": "bool",
                        "message": "str"
                    },
                    "domain_age": "Dict[str, Any] (Domainee WHOIS/RDAP age)",
                    "ssl_cert": "Dict[str, Any] (SSL/TLS certificate metadata)",
                    "page_text_signals": {
                        "risk_score": "int (0-100)",
                        "matched_keywords": "List[str]",
                        "status": "str"
                    },
                    "phishtank": {
                        "is_phishing": "bool",
                        "flags": "int",
                        "malicious_count": "int",
                        "in_database": "bool",
                        "valid": "bool",
                        "phish_id": "Optional[str]",
                        "source": "str"
                    },
                    "explanation": {
                        "engine": "str ('Groq LLM (model)' | 'Rule-Based Fallback')",
                        "executive_summary": "str",
                        "detailed_risk_analysis": "str",
                        "countermeasures": "List[str]",
                        "threat_level": "str",
                        "recommended_action": "str ('BLOCK' | 'REVIEW' | 'SAFE TO PROCEED')",
                        "reasoning": "str"
                    }
                },
                "upstream_integrations": [
                    "PhishTank API (timeout=5.0s)",
                    "Domainee API / RDAP / WHOIS (timeout=5.0s)",
                    "SSL Certificate Inspection (timeout=5.0s)",
                    "VirusTotal v3 API (timeout=5.0s)",
                    "Google Safe Browsing v4 API (timeout=5.0s)",
                    "Groq Cloud API (timeout=10.0s)"
                ]
            },
            {
                "path": "/api/analyze-email",
                "methods": ["POST"],
                "request_payload": "EmailAnalysisRequest: { raw_email: str }",
                "response_model": "EmailAnalysisResponse",
                "response_schema": {
                    "success": "bool (True)",
                    "data": "Optional[Dict[str, Any]]",
                    "error": "Optional[str] (None)",
                    "trace": "Optional[str] (None)",
                    "email_category": "str ('SPAM' | 'PROMOTIONAL' | 'LEGITIMATE SAFE' | 'Phishing' | 'Malware')",
                    "primary_text_verdict": "str ('SPAM' | 'PROMOTIONAL' | 'LEGITIMATE SAFE')",
                    "urgency_and_panic_metric": {
                        "urgency_score": "float",
                        "repetition_density": "float",
                        "matched_urgency_words": "List[str]",
                        "urgency_level": "str",
                        "primary_verdict": "str",
                        "verdict_reason": "str"
                    },
                    "confidence_score": "float (0.0 to 1.0)",
                    "parsed_headers": {
                        "from": "str",
                        "subject": "str",
                        "reply_to": "str",
                        "from_reply_mismatch": "int (0 | 1)",
                        "suspicious_sender_domain": "int (0 | 1)",
                        "has_suspicious_attachment": "int (0 | 1)"
                    },
                    "urgency_score": "float",
                    "embedded_urls_scanned": "int",
                    "url_analysis_results": "List[UrlAnalysisResponse]",
                    "has_malicious_link": "bool",
                    "downstream_link_badge": "str ('Critical Deceptive Link' | 'Contains Phishing Infrastructure' | 'Contains Malware Payload' | 'Clean Downstream Links' | 'No Hyperlinks Detected')",
                    "link_mismatch_matrix": {
                        "total_anchors_evaluated": "int",
                        "has_mismatch": "bool",
                        "deceptive_links": "List[{ visible_text: str, href: str, displayed_domain: str, target_domain: str, reason: str }]"
                    },
                    "has_deceptive_link": "bool",
                    "nb_predicted_category": "Optional[str]",
                    "xgb_predicted_category": "Optional[str]",
                    "probabilities": "Dict[str, float] ({'Legitimate': float, 'Spam': float, 'Phishing': float, 'Malware': float})",
                    "ensemble_method": "str ('Voting / Stacking Ensemble (Naive Bayes + XGBoost)')",
                    "classification_vectors": "List[{ label: str, badge: str, risk_level: str, is_active: bool, desc: str }]",
                    "email_telemetry": "Dict[str, Any]",
                    "explanation": "Dict[str, Any] (Groq AI explanation)"
                },
                "upstream_integrations": [
                    "BeautifulSoup4 (HTML anchor tag parsing)",
                    "Module 1 Phishing Ensemble per embedded URL",
                    "PhishTank Blocklist (timeout=5.0s)",
                    "VirusTotal v3 (timeout=5.0s)",
                    "Domainee / RDAP / WHOIS (timeout=5.0s)",
                    "Native SSL Inspection (timeout=5.0s)",
                    "Scikit-Learn MultinomialNB (joblib)",
                    "XGBoost Classifier (joblib)",
                    "Groq Cloud API (timeout=10.0s)"
                ]
            },
            {
                "path": "/api/brand-vault (also /api/brands, /api/vault)",
                "methods": ["GET"],
                "request_payload": None,
                "response_model": "List[BrandVaultEntry]",
                "response_schema": "Array of BrandVaultEntry: [{ brand_name: str, hash_hex: str, description: str, threshold: int, category: str, official_domains: List[str] }]",
                "upstream_integrations": []
            }
        ],
        "core_modules_manifest": {
            "url_extractor.py": "Pure functional lexical feature extraction (calculate_shannon_entropy, is_ip_address, extract_url_features, typosquatting checks, brand keyword matching)",
            "visual_hashing.py": "Perceptual hashing computation (Pillow + ImageHash DCT pHash), 64-bit Hamming distance calculation, and BRAND_VAULT dictionary (37 official brands)",
            "email_parser.py": "RFC822 email parsing, BeautifulSoup4 HTML anchor tag extraction, Link-to-Text Mismatch Matrix detection, and compute_text_urgency_panic_metric",
            "phishing_classifier.py": "PhishingClassifier ensemble using Random Forest (phishing_rf.joblib) + XGBoost (phishing_xgb.joblib) with 10-feature vector and domain age / SSL / page text risk fusion",
            "email_classifier.py": "EmailClassifier ensemble combining TF-IDF vectorizer (email_tfidf.joblib), Multinomial Naive Bayes (email_nb.joblib), and XGBoost (email_xgb.joblib) across 4 exact categories: [Legitimate, Spam, Phishing, Malware]",
            "threat_intel.py": "Async VirusTotal v3 and Google Safe Browsing v4 HTTP connectors with simulated testing dictionaries (PHISHTANK_TEST_PRESETS, VIRUSTOTAL_SIMULATED_THREATS) and live requests",
            "domain_age.py": "Domain age calculator checking Domainee API, RDAP, WHOIS socket, and local sandbox simulation helper get_mock_domain_age",
            "ssl_tracker.py": "SSL/TLS certificate metadata inspector querying port 443 via native socket SSLContext",
            "page_text_analyzer.py": "Page text heuristic analyzer evaluating social engineering urgency keywords and calculating risk score (0-100)",
            "email_evaluator.py": "Four-pronged email telemetry evaluator cross-referencing legitimate_domains.csv allowlist and detecting high-risk brand spoofing anomalies",
            "llm_explainability.py": "Groq Cloud API explainable AI reasoning layer constructing elaborate prompt matrix embedding ensemble probabilities, VirusTotal flags, PhishTank indicators, and Link Mismatch data"
        },
        "persisted_model_weights": {
            "email_metadata.joblib": "Metadata, class mappings, and feature labels for Email Classifier",
            "email_nb.joblib": "Trained Multinomial Naive Bayes model for semantic TF-IDF email processing",
            "email_tfidf.joblib": "Fitted TF-IDF Vectorizer wrapper for email text body and subject",
            "email_xgb.joblib": "Trained XGBoost Classifier mapping non-linear tabular interactions for email vectors",
            "phishing_rf.joblib": "Trained Random Forest Classifier for URL structural and visual features",
            "phishing_xgb.joblib": "Trained XGBoost Classifier for URL phishing risk scoring"
        },
        "reference_data_files": {
            "legitimate_domains.csv": "Official whitelist of verified legitimate domains used by sender verification prong",
            "brandVaultCatalog.json": "37 reference brand hashes, thresholds, and official domains",
            "email_dataset.csv": "Training/validation dataset for email spam, phishing, and malware classification",
            "phishing_url_dataset.csv": "Training/validation dataset for URL phishing detection"
        }
    },
    "runtime_dependency_manifest": {
        "python_environment": {
            "python_version": "3.13.14 (win32)",
            "virtual_env_path": "venv/Scripts/python.exe",
            "installed_pip_packages": {
                "fastapi": "0.142.2",
                "uvicorn": "0.54.0",
                "starlette": "1.7.0",
                "pydantic": "2.13.5",
                "pydantic-settings": "2.15.0",
                "scikit-learn": "1.9.1",
                "xgboost": "3.4.1",
                "joblib": "1.6.0",
                "pandas": "3.0.6",
                "numpy": "2.5.3",
                "scipy": "1.18.1",
                "nltk": "3.10.3",
                "pillow": "12.3.0",
                "imagehash": "4.3.2",
                "tldextract": "5.4.0",
                "python-whois": "0.9.6",
                "beautifulsoup4": "4.15.0",
                "groq": "1.7.0",
                "httpx": "0.28.1",
                "requests": "2.34.2",
                "python-multipart": "0.0.32",
                "python-dotenv": "1.2.4",
                "pytest": "9.1.1",
                "pytest-asyncio": "1.4.0",
                "anyio": "4.15.1"
            }
        },
        "node_environment": {
            "package_manager": "npm / npx",
            "installed_npm_packages": {
                "react": "18.3.1",
                "react-dom": "18.3.1",
                "lucide-react": "0.344.0",
                "axios": "1.20.0",
                "vite": "5.4.21",
                "@vitejs/plugin-react": "4.7.0",
                "tailwindcss": "3.4.19",
                "postcss": "8.5.29",
                "autoprefixer": "10.6.1",
                "shadcn": "4.23.0",
                "class-variance-authority": "0.7.1",
                "radix-ui": "1.8.1",
                "cn": "0.5.2",
                "tw-animate-css": "1.4.0",
                "@fontsource-variable/geist": "5.3.0"
            }
        },
        "environment_variables": {
            "file": ".env",
            "example_file": ".env.example",
            "variables": [
                {
                    "name": "GROQ_API_KEY",
                    "required": True,
                    "description": "API key for Groq Cloud LLM explainability inference (e.g. gsk_...)",
                    "fallback_behavior": "If empty or unavailable, falls back automatically to deterministic cybersecurity reasoning synthesizer"
                },
                {
                    "name": "VIRUSTOTAL_API_KEY",
                    "required": False,
                    "description": "API key for VirusTotal v3 REST intelligence checks",
                    "fallback_behavior": "If empty, uses simulated testing dictionary for preset targets and local ML ensemble"
                },
                {
                    "name": "GOOGLE_SAFE_BROWSING_API_KEY",
                    "required": False,
                    "description": "API key for Google Safe Browsing v4 threatMatches:find API",
                    "fallback_behavior": "If empty, bypassed gracefully without errors"
                },
                {
                    "name": "GROQ_MODEL",
                    "required": False,
                    "default": "qwen/qwen3.8-27b",
                    "description": "Primary Groq model identifier (also automatically falls back to llama-3.3-70b-versatile and llama-3.1-8b-instant)"
                },
                {
                    "name": "APP_ENV",
                    "required": False,
                    "default": "development",
                    "description": "Runtime environment tag"
                },
                {
                    "name": "HOST",
                    "required": False,
                    "default": "0.0.0.0",
                    "description": "FastAPI host binding address"
                },
                {
                    "name": "PORT",
                    "required": False,
                    "default": 8000,
                    "description": "FastAPI port number"
                },
                {
                    "name": "CORS_ORIGINS",
                    "required": False,
                    "default": "[\"http://localhost:5173\", \"http://localhost:3000\"]",
                    "description": "Allowed CORS origin URLs"
                }
            ]
        },
        "execution_commands": {
            "backend_dev": {
                "command": ".\\venv\\Scripts\\python.exe -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload",
                "port": 8000,
                "health_probe": "http://localhost:8000/api/health",
                "docs_url": "http://localhost:8000/docs"
            },
            "frontend_dev": {
                "command": "node node_modules/vite/bin/vite.js --port 5173 --host 0.0.0.0 (inside frontend/)",
                "port": 5173,
                "url": "http://localhost:5173"
            },
            "frontend_build": {
                "command": "npm.cmd run build --prefix frontend",
                "output_dir": "frontend/dist"
            },
            "test_suite": {
                "command": ".\\venv\\Scripts\\python.exe -m pytest backend/tests -v",
                "test_count": 69
            },
            "devops_watchdog": {
                "command": ".\\venv\\Scripts\\python.exe scripts/devops_watcher.py check",
                "purpose": "Verifies dependency sync, checks backend/frontend health, and performs AST syntax checks"
            }
        },
        "disaster_recovery_playbook": {
            "step_1_verify_syntax": "Run '.\\venv\\Scripts\\python.exe -m py_compile backend/app/**/*.py' or 'python scripts/devops_watcher.py check' to ensure 0 syntax errors.",
            "step_2_verify_dependencies": "Compare active environment against 'requirements.txt' and 'frontend/package.json'. Run 'pip install -r requirements.txt' and 'npm install --prefix frontend' if packages are missing.",
            "step_3_check_models": "Verify that all 6 .joblib files exist in 'backend/app/data/trained_models/'. If missing, rerun training scripts in backend/app/modules/.",
            "step_4_check_ports": "Ensure port 8000 (FastAPI) and port 5173 (Vite) are not occupied by orphaned processes.",
            "step_5_execute_tests": "Run '.\\venv\\Scripts\\python.exe -m pytest backend/tests -v' to confirm all 69 tests pass.",
            "step_6_verify_ui": "Open 'http://localhost:5173' and click through all 4 tabs ('URL & Vision', 'Email & Links', 'Brand Vault', 'Telemetry') to verify no Error Boundary alerts or styling collapse."
        }
    }
}

output_path = ROOT_DIR / "system_blueprint.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(blueprint, f, indent=2)

print(f"Successfully generated {output_path} ({len(json.dumps(blueprint))} bytes)")

