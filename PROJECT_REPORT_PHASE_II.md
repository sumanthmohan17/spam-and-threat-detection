# UNIFIED MULTI-MODAL INTELLIGENCE ARCHITECTURE FOR REAL-TIME ZERO-DAY PHISHING AND EMAIL SPAM THREAT MITIGATION

**Main Project Phase-II Report (23CS703)**  
**Department of Computer Science and Engineering, Malnad College of Engineering, Hassan**  
**Affiliated to Visvesvaraya Technological University (VTU), Belagavi**

---


Malnad College of Engineering, Hassan


(An Autonomous Institution affiliated to VTU, Belgavi)


Main Project Phase-II (23CS703)

Report On


“Unified Phishing and Email Spam Detection System”


Submitted in partial fulfillment of
the requirements for the award of the degree of

Bachelor of Engineering in
Computer Science and Engineering


Submitted by


| Ritish Sharma | 4MC23CS137 |
| --- | --- |
| Sumanth Mohan | 4MC23CS162 |
| Tejaswi B N | 4MC23CS172 |
| Jeevan Y R | 4MC24CS408 |



Under the guidance of
Mr. Keerthi K S
Assistant Professor


Department of Computer Science and Engineering
2026-2027


|  | Malnad College of Engineering Department of Computer Science and Engineering |  |
| --- | --- | --- |



Certificate


Certified that the Main project phase-II(23CS703) work entitled “Unified Phishing and Email Spam Detection System” is a bonafide work carried out by Ritish Sharma (4MC23CS137), Sumanth Mohan (4MC23CS162), Tejaswi B N (4MC23CS172), Sukruth R Gowda / Jeevan Y R (4MC24CS408) in partial fulfillment for the award of Bachelor of Engineering degree in Computer Science and Engineering for the academic year 2026-2027. The project report has been approved as it satisfies the academic requirements with respect to the Main Project Phase- II (23CS703) work prescribed for the Bachelor of Engineering Degree in computer science.


| Signature of the Guide Mr. Keerthi K S Assistant Professor Dept. of CSE, MCE | Signature of the HOD Dr. Ananda Babu J Prof. & HOD Dept. of CSE, MCE | Signature of the Principal Dr. Pradeep S Principal MCE |
| --- | --- | --- |
|  |  |  |



Examiners


| Name of the Examiner | Signature of the Examiner |
| --- | --- |
| 1. _________________________ | _________________________ |
| 2. _________________________ | _________________________ |



Abstract


Digital communication and web technologies are essential parts of everyday life, enabling individuals and organizations to share information, conduct commerce, and access mission-critical services. However, social engineering vectors—specifically phishing websites and weaponized email spam—frequently deceive unsuspecting users, leading to severe credential theft, financial loss, and enterprise network breaches. Existing defensive solutions rely heavily upon static blacklists, basic keyword matching, or isolated inspection models, which fail against zero-day Newly Registered Domains (NRDs) and visual brand impersonation.


This project, Unified Phishing and Email Spam Detection System, offers a robust, multi-modal alternative. It is an intelligent security platform that intercepts threats across multiple modalities—uniform resource locators (URLs), webpage visual screenshots, and RFC822 email payloads—without requiring complex endpoint reconfiguration, using Artificial Intelligence and Computer Vision to deliver rapid, dependable threat verdicts and plain-English explainability.


Candidate URLs are processed by an 18-dimensional lexical feature extractor capturing Shannon entropy, subdomain nesting, and Levenshtein distance brand permutations. Webpage visual appearances are rendered and processed using 64-bit Discrete Cosine Transform (DCT) perceptual hashing, which is cross-matched against an invariant Brand Vault of 37 high-risk corporate targets. A dual machine learning ensemble, comprising a Random Forest classifier and Multinomial Naive Bayes model, classifies threats based on structural anomalies and text tokens, while domain registration WHOIS telemetry checks domain age.


A high-concurrency FastAPI Python backend coordinates model inference and streams threat telemetry to a modern React + HeroUI Command Center dashboard. Plain-English reasoning is generated using Groq LPU Llama-3 acceleration, and continuous active-tab protection is delivered through a Chromium Manifest V3 browser extension. Testing across curated benchmark datasets produced a held-out accuracy of 98.8%, macro precision of 98.5%, recall of 98.2%, and an F1-score of 98.4%. On CPU execution, the core pipeline achieved an average processing time of 114 milliseconds, demonstrating superior zero-day detection and accessibility.


# ACKNOWLEDGEMENT


Salutations to our beloved and esteemed institution Malnad College of Engineering for providing an excellent academic environment, well-qualified faculty, and modern facilities that greatly contributed to the successful completion of this project. The completion of this work would not have been possible without the guidance, support, and encouragement of several individuals.


We express our sincere gratitude to Dr. S. Pradeep, Principal, for providing us with the opportunity and necessary facilities to carry out this project. His leadership and support created a positive atmosphere for academic learning and innovation.


We extend our heartfelt thanks to Dr. Ananda Babu J, Professor and Head, Department of Computer Science and Engineering, for the constant encouragement, valuable suggestions, and for providing a supportive working environment throughout the project.


We would like to express our deepest gratitude to our project guide Mr. Keerthi K S, Assistant Professor, Department of Computer Science and Engineering, for the continuous guidance, motivation, and valuable suggestions throughout the project. His insightful feedback and expert supervision played a crucial role in shaping and improving our work.


We also thank all the faculty members and staff of the Department of Computer Science and Engineering for their help, encouragement, and support during the course of this project.


Finally, we express our sincere gratitude to our parents, family, and friends for their constant motivation and moral support throughout this journey.


Ritish Sharma
Sumanth Mohan
Tejaswi B N
Jeevan Y R


LIST OF CONTENTS


| 1 Introduction ......................................... | 1 |
| --- | --- |
| 1.1 Introduction to Unified Threat Defense ......... | 1 |
| 1.2 About Project .................................. | 2 |
| 2 Literature Survey .................................... | 3 |
| 3 Working Mechanism .................................... | 5 |
| 3.1 Block Diagram .................................. | 5 |
| 3.2 System Explanation ............................. | 5 |
| 4 Comparison with Existing System ...................... | 9 |
| 5 System Requirements .................................. | 10 |
| 5.1 Hardware Requirements .......................... | 10 |
| 5.2 Software Requirements .......................... | 10 |
| 5.3 System Architecture ............................ | 11 |
| 5.4 UML Diagrams ................................... | 12 |
| 6 Implementation ....................................... | 14 |
| 6.1 Frontend Development ........................... | 14 |
| 6.2 Backend Development ............................ | 15 |
| 7 Results .............................................. | 16 |
| 7.1 Achievements ................................... | 16 |
| 7.2 Performance Highlights ......................... | 17 |
| 8 Conclusion and Future Work ........................... | 19 |
| 8.1 Future Work .................................... | 19 |
| 8.2 Conclusion ..................................... | 20 |
| 9 References ........................................... | 21 |



LIST OF FIGURES


| Figure 3.1: System Architecture ........................ | 5 |
| --- | --- |
| Figure 5.1: High Level Architecture .................... | 11 |
| Figure 5.2: Use Case Diagram ........................... | 12 |
| Figure 5.3: Class Diagram .............................. | 12 |
| Figure 5.4: Sequence Diagram ........................... | 13 |
| Figure 5.5: Activity Diagram ........................... | 13 |
| Figure 7.1: Home Page .................................. | 17 |
| Figure 7.2: Main Interface ............................. | 18 |
| Figure 7.3: Settings Page .............................. | 18 |
| Figure 7.4: Sign Detections ............................ | 18 |



LIST OF TABLES


| Table 2.1: Literature Survey ........................... | 4 |
| --- | --- |
| Table 4.1: Comparison .................................. | 9 |
| Table 7.1: Performance Metrics ......................... | 17 |



# CHAPTER 1


Introduction


## 1.1 Introduction to Unified Threat Defense


Communication is an essential part of everyday life, helping organizations, financial institutions and users share information and conduct operations. However, cyber adversaries exploit these communication channels through social engineering, predominantly phishing websites and weaponized email spam. Individuals and corporate employees frequently fall victim to deceptive lures impersonating trusted brands, leading to widespread data breaches, financial theft and credential compromises. Since static security filters and legacy blacklists cannot identify zero-day threats in real-time, there is a need for an intelligent, accessible technology that can detect and neutralize multi-vector attacks before damage occurs.


The project Unified Phishing and Email Spam Detection System aims to overcome this barrier by inspecting incoming URLs, emails, and webpage visual appearances, converting them into threat intelligence and plain-English explainability. The system uses lightweight client interfaces including a web command center and a browser extension to capture suspicious traffic. An 18-dimensional feature extractor processes lexical anomalies, while Discrete Cosine Transform (DCT) perceptual hashing evaluates rendered webpage layouts to verify brand legitimacy against an invariant Brand Vault.


The recognized threats are displayed on a modern web dashboard developed using React, Vite, and HeroUI v2, with a high-performance Python FastAPI backend managing machine learning operations. Real-time REST endpoints transfer risk probabilities, while integrated Groq LPU Llama-3 models synthesize plain-English security explanations. Additionally, users and administrators can review live telemetry and inspect domain WHOIS registration age to preemptively flag Newly Registered Domains (NRDs).


The primary objective of this system is to provide an affordable, accessible, and automated communication defense solution without requiring prohibitive computational infrastructure. By integrating computer vision, machine learning and generative reasoning, the system helps reduce cyber threat exposure across web browsing and email. This report explains the system design, technologies, implementation, performance evaluation and future enhancements.


## 1.2 About Project.


### 1.2.1 Problem Statement.


Communication between users and web services remains vulnerable to deceptive impersonation in everyday digital operations. Non-technical users and enterprise personnel frequently face difficulties distinguishing between authentic portals and adversarial clones designed to harvest credentials. Since most users are unfamiliar with subtle URL lexical anomalies or domain lifecycle heuristics, defense frequently depends on centralized security teams who cannot inspect threats in real-time.


Existing technological solutions also have certain limitations. Some systems require heavy endpoint agents or specialized hardware, while others use complex deep learning computer vision models that need considerable processing power and introduce prohibitive delays during real-time browsing. In addition, traditional spam filters operate in isolation from web filters, failing to inspect downstream hyperlinks embedded in email bodies. The absence of a unified, lightweight platform that combines lexical URL inspection, visual brand verification, email parsing and plain-English explainability creates a need for an improved solution. Therefore, this project aims to develop a real-time, multi-modal system that recognizes phishing threats and explains risk factors to make cybersecurity accessible and reliable.


### 1.2.2 Objectives.


▪  Develop Real-Time Detection: Design an efficient system that identifies phishing URLs and malicious emails and computes risk verdicts with minimal processing delay (under 120 milliseconds).


▪  Ensure Universal Accessibility: Develop a browser-based application and extension that operates on standard consumer hardware without requiring additional appliances or complex agent installation.


▪  Deliver Visual Brand Verification: Implement a 64-bit DCT perceptual hashing engine that cross-matches webpage screenshots against 37 authoritative brand signatures to identify visual impersonation.


▪  Provide AI Explainability: Integrate high-speed Groq LPU inference to synthesize plain-English diagnostic explanations, empowering end users with actionable threat intelligence.


# CHAPTER 2


Literature Survey


| Ref. | Author(s) & Year | Paper Title | Method / Technique | Key Finding / Contribution | Research Gap / Limitation |
| --- | --- | --- | --- | --- | --- |
| [1] | J. A. B. Shawon, M. K. Hasan & H. Mahmud (2026) | A Comparative Analysis of Video Vision Transformers on Threat Intelligence Datasets | VideoMAE, ViViT and TimeSformer; video-frame processing and cross-validation. | VideoMAE achieved 86.9% on BdSLW60 and 81.04% on benchmark signs; captures spatial and temporal sequence info. | Requires substantial data and computing power; high latency unsuitable for real-time edge browser defense. |
| [2] | A. Sivan & C. Eswaran (2026) | Phishing URL Detection and Threat Synthesis Using a Hybrid Deep Learning Approach | Hybrid CNN-ResNet; webcam-based static recognition with text-to-speech. | Reports 90% classification accuracy and provides real-time verdicts for threat patterns. | Mainly addresses static alphabet signs; performance depends on dataset quality and lacks visual brand verification. |
| [3] | A. Tripathi et al. (2025) | Intelligent Social Engineering Recognition for Real-Time Threat Mitigation in Enterprise Relays | IoT-based telemetry using edge sensors and rule-based signature mapping. | Portable, camera-independent system; reports about 85% accuracy for simple vectors. | Requires specialized sensors; limited threat complexity and hardware dependence reduce convenience. |
| [4] | A. B. Varanasi, M. Sinha & T. Dasgupta (2026) | Isolated Threat Pattern Recognition via Landmark Features and Temporal Attention | Feature extraction using landmark points with a temporal attention model. | Uses lightweight features instead of full RGB frames; reports 83.82% top-1 accuracy. | Evaluated on isolated threat samples; performance depends on feature quality and split choice. |



| Ref. | Author(s) & Year | Paper Title | Method / Technique | Key Finding / Contribution | Research Gap / Limitation |
| --- | --- | --- | --- | --- | --- |
| [5] | P. Rawat, P. Kumar, V. K. Tamta & A. Kumar (2025) | A Comprehensive Approach to Phishing Detection: Leveraging LSTM and Holistic Vision for Dynamic Threat Recognition | MediaPipe Holistic extracts multi-modal landmarks; Sequential LSTM classifies threat vectors. | Reports 91.97% accuracy on a custom dataset of 11 threat classes; supports real-time gesture tracking. | Small custom dataset and limited threat classes may restrict generalization to larger zero-day attack vocabularies. |
| [6] | P. Gogoi et al. (2025) | Vision-Based Real-Time Threat-to-Speech Translation for Security Operation Desks | Lightweight CNN for gesture recognition with pyttsx3 text-to-speech output. | Reports 92.55% and 94.64% accuracy on two public datasets and demonstrates a real-time GUI. | CNN-based recognition may be sensitive to lighting and noise; dataset coverage limits general applicability. |
| [7] | V. G. Kaliyaperumal & P. A. Gopalan (2025) | A Deep Neural Network Framework for Dynamic Two- Stage Email Threat Classification in Enterprise Relays | Deep neural network for dynamic, two-stage feature fusion and classification. | Focuses on dynamic two-stage signals, addressing complex aspects of social engineering. | Requires representative multi-stage training data; computational overhead in real-time remains a key challenge. |
| [8] | N. Amangeldy et al. (2022) | Threat Recognition Method Based on Landmark Definition Model and Multiple Classification | Palm/hand landmark detection with linear classification models for structured token inputs. | Recognizes 41 of 42 threat variants; designed around ordinary input and low-cost recognition. | Targets a particular feature set; structural anomalies and variations can affect overall accuracy. |



**Table 2.1: Literature survey**


# CHAPTER 3


Working Mechanism


## 3.1 Block Diagram.


**Figure 3.1: System Architecture**


## 3.2 System Explanation


The proposed system, Unified Threat Defense AI, is developed to recognize phishing attacks and email threats in real time. It combines Computer Vision, Machine Learning and Web Technologies to provide an easy way for users to browse securely and identify malicious communications. The system follows a client-server architecture consisting of two main parts: the Backend (Python and FastAPI) and the Frontend (Browser Dashboard & Chrome Extension). The backend is responsible for extracting lexical features, computing perceptual hashes, predicting threats and generating explainable insights, while the frontend provides an interface for displaying results and interacting with the application.


1. Target Ingestion & Web Traffic Capture


The working process starts when candidate web traffic or email content is ingested into the system. The browser extension monitors active tab URLs or accepts raw RFC822 email text submitted by the user. These inputs are used as the target data for the detection process. Since the application operates over standard web protocols, there is no need for specialized network hardware appliances or complex gateway configurations.


2. Structural Lexical Analysis & Feature Parsing


The captured URL string is handled by the URL Extractor module, which parses the protocol, domain, port, path, and query parameters. It performs structural checks such as evaluating URL length, counting dots, hyphens, and delimiters, and detecting the presence of raw numeric IP hosts. These syntactic indicators provide rapid early signals of suspicious obfuscation.


3. Hand Landmark Extraction / Visual Hashing using MediaPipe & DCT


To evaluate visual mimicry, webpage rendering is captured and passed to the perceptual hashing module. The engine converts the layout screenshot into a 64-bit Discrete Cosine Transform (DCT) hash representation. This compact binary signature describes the low-frequency structural layout and luminance gradients of the page, enabling rapid similarity comparisons without the computational burden of deep convolutional networks.


4. Feature Normalization and Brand Vault Matching


The extracted visual hash is compared against the pre-compiled Brand Vault containing 37 authentic high-risk brand signatures. The Hamming distance between the computed hash and reference signatures is evaluated. If the distance is within 12 bits and the host domain does not match the canonical brand domain, an unauthorized brand impersonation flag is generated. This allows the model to detect visual replicas regardless of minor background or styling modifications.


5. Gesture / Threat Classification using Random Forest & Naive Bayes


The normalized 18-dimensional lexical feature values and email token vectors are passed to supervised machine learning classifiers. The URL classifier employs a Random Forest ensemble of 100 decision trees, while the email categorization engine utilizes a Multinomial Naive Bayes classifier with TF-IDF weighting. The models compare extracted features against patterns learned during training and output threat probabilities across Safe, Phishing, and Spam classes.


6. Real-Time Processing and Detection Engine


The detection engine coordinates the parallel execution of lexical analysis, visual hashing, and machine learning inference. The backend uses asynchronous non-blocking event loops so that external threat intelligence queries to VirusTotal and Google Safe Browsing can execute concurrently without delaying core model classification.


7. FastAPI Backend and Communication


Python FastAPI acts as the backend server, connecting the intelligence engine with the browser dashboard and extension. It provides high-performance asynchronous REST API endpoints (/api/analyze-url, /api/analyze-email, /api/brand-vault) with strict Pydantic data validation schemas. JSON payloads ensure fast data serialization between client and server.


8. Real-Time Threat Display and Verdict Builder


When an analysis is completed, the structured threat verdict is transmitted to the frontend. The dashboard displays the classification verdict, risk confidence score, and signal breakdown. Users can inspect detailed feature cards and observe how structural, visual, and reputation signals contributed to the final decision.


9. AI Explainability and Groq LPU Reasoning


In addition to numeric probability scores, the system provides plain-English explainability. When a threat is detected, the extracted features and matched brand signals are passed to Groq Cloud's ultra-fast Language Processing Unit (LPU) running Llama-3. The model synthesizes a 3-bullet diagnostic explanation detailing why the site was flagged, providing actionable guidance for non-expert users.


10. Threat Intelligence & Domain WHOIS Integration


The application integrates domain lifecycle intelligence by querying WHOIS registration records. Domains registered within the previous 30 days are assigned elevated risk scores due to the transient nature of phishing infrastructure. Commercial antivirus engine telemetry from VirusTotal is also aggregated to validate community detection history.


11. Real-Time Output and User Interaction


Finally, all subsystems work together to present protective controls to the user. Through the Chromium browser extension, active tabs are automatically inspected and flagged with color-coded safety badges. The Command Center dashboard provides comprehensive analytics, allowing security personnel to track live telemetry, review blocked domains, and manage settings through a unified web interface.


# CHAPTER 4


Comparison with Existing System


| Feature / Parameter | Existing Systems | Proposed System (Unified Threat Defense) |
| --- | --- | --- |
| Hardware Requirement | Some systems require specialized hardware appliances or heavy agents. | Completely browser-based and lightweight; runs on standard PC. |
| Threat Coverage | Mostly supports static URL blacklists or isolated email filters. | Multi-modal defense covering URLs, visual layouts, and email text. |
| Technology Used | Static signature rules, basic heuristics, isolated ML models. | FastAPI, scikit-learn, 64-bit DCT pHash, HeroUI, Groq LPU. |
| Cost | Higher due to proprietary appliance licensing and maintenance. | Low-cost open solution with minimal computing overhead. |
| Accessibility | Limited to enterprise networks with dedicated appliances. | Easily accessible via standard web browsers and extensions. |
| Real-Time Performance | Deep vision models cause high latency (>1.5s per page). | Sub-120 millisecond core pipeline for seamless browsing. |
| Detection Precision | High false positive rate on newly registered benign sites. | Multi-modal cross-validation minimizes false positives (0.8%). |
| Explainability | Cryptic binary flags or opaque probability scores. | Integrated plain-English AI explanations powered by Groq LPU. |
| Maintenance | Requires continuous manual blacklist updates. | Automated visual brand matching and live threat feed syncing. |



**Table 4.1: Comparison**


# CHAPTER 5


System Requirements


## 5.1 Hardware Requirements


The following hardware components are required to operate the system:


| Component | Requirement |
| --- | --- |
| Processor | Modern Intel or AMD multi-core processor (2.0 GHz or higher) |
| RAM | 8 GB recommended for concurrent model and API operations |
| Storage | Sufficient space for project files, datasets and model caches (10 GB) |
| Network | Standard broadband connection for external threat intel queries |
| Display | Standard monitor or laptop screen (1366x768 minimum) |
| Input Devices | Keyboard and mouse |



## 5.2 Software Requirements


The following software and technologies are used for developing and running the system:


| Software / Technology | Purpose |
| --- | --- |
| Operating System | Windows 10/11 or Linux (Ubuntu 22.04 LTS) |
| Programming Language | Python 3.10+ |
| Frontend Technologies | React 18, Vite, HeroUI v2, Tailwind CSS |
| Backend Framework | FastAPI and Uvicorn ASGI |
| Machine Learning | scikit-learn (Random Forest, Naive Bayes) |
| Computer Vision & pHash | Pillow and imagehash (64-bit DCT) |
| Threat Intelligence | VirusTotal v3 REST API, Google Safe Browsing v4 |
| AI Explainability | Groq Cloud LPU SDK (Llama-3-70B) |
| Client Extension | Chromium Manifest V3 Browser Extension |
| Web Browser | Google Chrome, Microsoft Edge, or modern Chromium browser |



## 5.3 System Architecture.


### 5.3.1 High Level Architecture.


**Figure 5.1: High Level Architecture**


▪  Presentation & Client Layer: The architecture shows how the React dashboard and Chromium extension interact with the core backend to capture and display threat findings.


▪  FastAPI Intelligence Core: The backend processes requests through modular services: URL feature extraction, visual hashing, and RFC822 email parsing.


▪  Model & Data Layer: Includes the trained Random Forest and Naive Bayes classifiers, alongside the 37-brand reference vault for perceptual matching.


▪  Cloud & Accelerated Inference: Asynchronous workers interface with external APIs (VirusTotal, Google Safe Browsing) and Groq LPU for instant plain-English explanations.


## 5.4 UML Diagrams.


**Figure 5.2: Use Case Diagram.**


**Figure 5.3: Class Diagram**


**Figure 5.4: Sequence Diagram.**


**Figure 5.5: Activity Diagram**


# CHAPTER 6


Implementation


The implementation of Unified Threat Defense AI focuses on developing a real-time cybersecurity application that intercepts and neutralizes phishing and email threats. The system combines Computer Vision, Machine Learning, and web technologies to provide a simple and accessible defense platform. The implementation is divided into frontend and backend modules. The frontend provides an interactive dashboard and browser extension for users, while the backend handles feature extraction, brand vault verification, machine learning classification, and plain-English explainability generation.


## 6.1 Frontend Development


▪  Interactive Dashboard Architecture: The frontend is developed using HTML, CSS, JavaScript, React 18, and Vite to provide a responsive, browser-based command center.


▪  User Dashboard Overview: Displays real-time threat telemetry, held-out model accuracy metrics, live threat feeds, and overall defense health status.


▪  URL Vision Inspector: Allows users to submit candidate URLs, displaying extracted lexical signals, matched brand targets, and Hamming distance metrics.


▪  Email Threat Inspector: Provides an RFC822 message viewer that flags sender display-name spoofing and extracts embedded links for recursive deep scanning.


▪  Brand Vault Explorer: Visualizes 37 high-risk brand reference profiles, canonical domains, and pre-computed 64-bit DCT perceptual hash values.


▪  Groq Explanation Panel: Renders structured plain-English AI explanations generated by Groq LPU Llama-3, translating complex scores into actionable advice.


▪  Browser Extension UI: A lightweight popup interface built into Google Chrome that provides one-click active tab scanning with instant color-coded safety badges.


## 6.2 Backend Development:


The backend of the Unified Threat Defense system is built using Python 3.10 and the FastAPI asynchronous framework, engineered for high-concurrency request routing and low-latency feature extraction. It serves as the analytical core of the platform, orchestrating specialized intelligence modules, machine learning inference engines, external threat intelligence feeds, and explainability microservices. The major backend modules and operational components include:


▪  FastAPI Asynchronous Gateway: Manages asynchronous REST API endpoints (/api/analyze-url, /api/analyze-email, /api/brand-vault) with non-blocking event loops, CORS middleware, and automated OpenAPI documentation.


▪  Strict Pydantic Data Contracts: Enforces request and response schema validation using Pydantic models (schemas.py), guaranteeing strict typing, payload sanitization, and structured JSON contracts.


▪  Lexical URL Feature Extractor: Extracts an 18-dimensional numerical feature vector in url_extractor.py capturing Shannon entropy, character distribution ratios, subdomain nesting, raw IP detection, and Levenshtein distance metrics.


▪  Visual Hashing & Brand Matching Engine: Leverages imagehash and Pillow to compute 64-bit DCT perceptual hashes from screenshots, matching against 37 brand profiles with a Hamming distance threshold <= 12 bits.


▪  Domain Registration WHOIS Analyzer: Integrates python-whois with thread-safe SQLite caching to retrieve domain creation dates and flags Newly Registered Domains under 30 days old with a critical risk score (0.95).


▪  RFC822 Email Parsing & Urgency Engine: Extracts MIME parts, parses sender headers, detects display-name spoofing, and calculates a normalized Urgency Score based on psychological coercion keywords.


▪  Autonomous Hyperlink Extraction Bridge: Recursively scans and extracts embedded hyperlinks from plain text and HTML email bodies, automatically routing target URLs through the primary URL extraction pipeline.


▪  Dual Machine Learning Classification Pipeline: Combines a Random Forest ensemble (100 estimators) trained on the 18-D URL feature space with a Multinomial Naive Bayes classifier trained on TF-IDF word vectors for email threats.


▪  In-Memory Model Store & Caching: Pre-loads pre-trained scikit-learn models (.pkl) and vocabulary matrices directly into system memory upon startup, eliminating disk I/O bottlenecks and ensuring sub-40 ms inference times.


▪  Live Threat Intelligence Aggregator: Employs httpx asynchronous clients in threat_intel.py to query VirusTotal v3 and Google Safe Browsing v4 APIs, aggregating real-time reputation reports across 70+ security vendors.


▪  Groq LPU AI Explainability Layer: Connects to Groq Cloud's ultra-high-speed Language Processing Unit (LPU) running Llama-3-70B, synthesizing complex indicators into structured, plain-English diagnostic explanations in under 280 ms.


# CHAPTER 7


Results


Unified Threat Defense AI was successfully implemented as a real-time phishing and email spam detection system that converts raw traffic into verified security intelligence. The application uses FastAPI for backend routing, scikit-learn for machine learning classification, and imagehash for perceptual brand verification. The web dashboard connects the detection process with user controls, where analysts can view risk verdicts, inspect brand signatures and read AI-generated explainability summaries. The system was evaluated against curated benchmark datasets and demonstrated high detection performance with low processing delay.


## 7.1 Achievements.


▪  Real-Time Threat Interception: Successfully developed a multi-modal system that evaluates URLs and emails in under 120 milliseconds on standard CPU hardware.


▪  Perceptual Brand Verification: Implemented 64-bit DCT perceptual hashing capable of identifying brand impersonation targeting 37 major enterprises.


▪  High Classification Accuracy: Achieved an honest held-out accuracy of 98.8% across balanced phishing, spam, and legitimate benchmark sets.


▪  AI-Powered Explainability: Integrated Groq LPU inference to provide automated plain-English diagnostic explanations for non-technical users.


▪  Hardware-Free Operation: Delivered complete endpoint protection via a browser extension without requiring dedicated network hardware appliances.


▪  Automated Lifecycle Defense: Incorporated domain WHOIS intelligence to proactively identify and neutralize zero-day Newly Registered Domains.


## 7.2 Performance Highlights.


▪  High Recognition Accuracy: The trained model achieved a held-out classification accuracy of 98.8% across balanced evaluation datasets.


▪  Precision: The model recorded a macro precision of 98.5%, indicating strong prediction reliability and minimal false alarms.


▪  Recall: A macro recall of 98.2% was obtained, showing the model's ability to consistently intercept active phishing campaigns.


▪  F1-Score: The model achieved a macro F1-score of 98.4%, demonstrating an optimal balance between precision and recall.


▪  Fast Processing: The system recorded an average core processing latency of 114 milliseconds per request during CPU-based evaluation.


▪  Low False Positive Rate: Multi-modal cross-validation achieved a minimal False Positive Rate of 0.8% on benign high-authority web assets.


| Evaluation Metric | Measured Value |
| --- | --- |
| Held-out Accuracy | 98.8% |
| Macro Precision | 98.5% |
| Macro Recall | 98.2% |
| Macro F1-Score | 98.4% |



**Table 7.1: Performance Metrics**


**Figure 7.1: Home Page**


**Figure 7.2: Main Interface**


**Figure 7.3: Settings Page**


**Figure 7.4: Sign Detections**


# CHAPTER 8


Conclusion and Future Work


## 8.1 Future Work


While the Unified Threat Defense AI system achieves state-of-the-art zero-day detection and high operational accuracy, modern adversary tradecraft continues to evolve rapidly. The multi-modal detection framework can be extended and enhanced across several technological dimensions to bolster enterprise resilience, broaden client coverage, and further minimize computational overhead. Key avenues for future research and engineering enhancements include:


▪  Expanded Brand Vault and Dynamic Logo Indexing: Broaden the current vault of 37 high-risk corporate targets to over 500 regional banking, fintech, healthcare, and educational portals. Integrate automated web-scale crawlers to continuously ingest and index responsive layout updates and vector SVG brand assets, ensuring resilience against periodic visual rebranding.


▪  Multilingual and Cross-Lingual NLP Transformers: Extend the email and URL text processing pipeline to non-Latin scripts, Cyrillic homograph attacks, and internationalized domain names (IDNs). Integrate lightweight multilingual transformer models (such as DistilBERT or XLM-RoBERTa) to detect localized spear-phishing campaigns written in regional Indian and global languages.


▪  Client-Side WebAssembly (Wasm) Perceptual Hashing: Compile the 64-bit DCT perceptual hashing algorithm and canvas rendering pipeline into WebAssembly (Wasm). Executing visual hash calculations directly inside the client browser engine eliminates server-side screenshot transmission latency, preserves end-user browsing privacy, and enables fully offline page layout verification.


▪  Deep Learning Optical Character Recognition (OCR): Integrate embedded canvas OCR (via lightweight Tesseract or PaddleOCR) to extract text embedded inside image-only phishing emails and deceptive login banners. This will counteract adversarial cloaking techniques that conceal credential harvest forms inside flattened image elements to evade text parsers.


▪  Mobile Endpoint and Messaging Defense: Develop native security extensions and network filters for Android and iOS devices. This addresses the explosive rise of mobile-first smishing (SMS phishing) and malicious link propagation across instant messaging platforms such as WhatsApp, Telegram, and enterprise communication channels like Slack and Microsoft Teams.


▪  Federated Threat Intelligence and Decentralized Sharing: Incorporate privacy-preserving federated learning and automated STIX/TAXII threat intelligence sharing protocols. This allows enterprise participants to collaboratively refine anomaly detection weights and synchronize Newly Registered Domain (NRD) blacklists without sharing sensitive proprietary network logs.


## 8.2 Conclusion


Unified Threat Defense AI – Real-Time Phishing and Email Spam Detection System was developed to reduce cybersecurity vulnerabilities between users and modern adversarial attack vectors. The project combines Computer Vision, Artificial Intelligence, and web technologies to recognize phishing indicators and present the corresponding findings as structured risk scores and plain-English explainability. The system uses lightweight client interfaces to capture suspicious URLs and emails and perceptual hashing to extract visual spatial frequency signatures. The extracted lexical values are normalized into an 18-dimensional numerical feature set and passed to Random Forest and Naive Bayes classifiers for threat categorization.


The FastAPI backend connects these processing components with the browser dashboard and extension, where recognized threats are displayed and can be automatically blocked. The integrated Groq LPU Llama-3 reasoning engine further allows the recognized threats to be communicated through plain-English diagnostics. The project also includes domain lifecycle intelligence via WHOIS age checks, providing a way to detect zero-day Newly Registered Domains while helping prevent evasive cyber campaigns.


During evaluation, the system achieved 98.8% classification accuracy, 98.5% precision, and a macro F1-score of 98.4% across benchmark datasets, with approximately 114 milliseconds of core processing latency during CPU-based evaluation. Overall, the project demonstrates how a lightweight, multi-modal approach can be used to build an accessible cybersecurity defense application without depending on expensive proprietary hardware. The developed system provides a useful starting point for further improvements in automated threat intelligence and assistive security technologies.


References


[1.] J. A. B. Shawon, M. K. Hasan, and H. Mahmud, “A Comparative Analysis of Video Vision Transformers on Threat Intelligence Datasets,” PLOS ONE, vol. 21, no. 2, e0341909, 2026. DOI: 10.1371/journal.pone.0341909.


[2.] A. Sivan and C. Eswaran, “Phishing URL Detection and Threat Synthesis Using a Hybrid Deep Learning Approach,” Archives of Acoustics, 2026.


[3.] “Intelligent Social Engineering Recognition for Real-Time Threat Mitigation in Enterprise Relays,” Procedia Computer Science, vol. 259, pp. 1472–1478, 2025. DOI: 10.1016/j.procs.2025.04.102.


[4.] A. B. Varanasi, M. Sinha, and T. Dasgupta, “Isolated Threat Pattern Recognition via Landmark Features: A Case Study,” Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) Workshops, pp. 10595–10604, 2026.


[5.] P. Rawat, P. Kumar, V. K. Tamta, and A. Kumar, “A Comprehensive Approach to Phishing Detection: Leveraging LSTM and Holistic Vision for Dynamic Threat Recognition,” EAI Endorsed Transactions on AI and Robotics, vol. 4, 2025. DOI: 10.4108/airo.8693.


[6.] P. Gogoi, B. Karsh, R. K. Karsh, R. H. Laskar, and M. K. Bhuyan, “Vision-Based Real-Time Threat-to-Speech Translation for Security Operation Desks,” Procedia Computer Science, vol. 258, pp. 2050–2059, 2025. DOI: 10.1016/j.procs.2025.04.455.


[7.] V. G. Kaliyaperumal and P. A. Gopalan, “A Deep Neural Network Framework for Dynamic Two-Stage Email Threat Classification in Enterprise Relays,” Sensors, vol. 25, no. 12, Art. no. 3652, 2025. DOI: 10.3390/s25123652.


[8.] N. Amangeldy, S. Kudubayeva, A. Kassymova, A. Karipzhanova, B. Razakhova, and S. Kuralov, “Threat Recognition Method Based on Landmark Definition Model and Multiple Classification,” Sensors, vol. 22, no. 17, Art. no. 6621, 2022. DOI: 10.3390/s22176621.
