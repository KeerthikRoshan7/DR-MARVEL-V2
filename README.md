# DR-MARVEL V2

**Multi-Agent RAG-augmented Vision-grounded Explanatory Lesion Analysis for Diabetic Retinopathy**

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://www.python.org/)
[![React](https://img.shields.io/badge/React-18.3-61dafb?logo=react)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-6.1-646cff?logo=vite)](https://vitejs.dev/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![RAG](https://img.shields.io/badge/RAG-FAISS%20Clinical-ff7a00)](https://github.com/facebookresearch/faiss)

---

## 🌟 Overview & Re-Design

**DR-MARVEL V2** is a re-engineered clinical AI screening and decision support system for Diabetic Retinopathy (DR). Moving away from traditional Streamlit wrappers, **V2** introduces a high-performance **FastAPI backend** paired with a modern **React + Vite single-page application** tailored with an **accessible Black - Electric Orange - Cyber Purple** GUI.

Traditional DR classification models provide only black-box severity scores without explaining the underlying clinical evidence or citing treatment protocols. DR-MARVEL V2 addresses this by coordinating **five specialized autonomous agents** grounded in authoritative clinical guidelines (AAO, ICO, ETDRS) via FAISS vector retrieval.

---

## 🎨 UI Architecture: Black-Orange-Purple Theme

- **Black Deep Base (`#06070a`, `#0a0b12`)**: High-contrast, dark-mode medical cockpit minimizing eye fatigue for clinicians in low-light reading rooms.
- **Electric Orange Accent (`#ff7a00`)**: Highlights primary clinical calls-to-action, microaneurysm/hemorrhage lesion markers, and critical diagnostic alerts.
- **Cyber Purple Secondary (`#a855f7`)**: Denotes RAG vector retrieval anchors, evidence verification, and specialist referral pathways.
- **Interactive Split Slider**: Real-time sliding curtain comparing raw fundus photographs against **Grad-CAM++** attention heatmaps with per-lesion toggle support (`MA`, `HE`, `EX`, `CWS`, `NV`, `VT`).
- **Dynamic API Key Modal**: Secure in-app key configuration for **Groq Llama 3.3 70B Versatile** with automatic fallback to guideline-anchored clinical reasoning.

---

## 🤖 Multi-Agent Architecture

```
[Retinal Fundus Image] ───► [Lesion Analysis Agent (ViT + CNN)]
                                       │
            ┌──────────────────────────┴──────────────────────────┐
            ▼                                                     ▼
 [Grad-CAM++ Attention Maps]                         [Pathology Profile Vector P]
 (MA, HE, EX, CWS, NV, VT)                                        │
                                                                  ▼
 [AAO / ICO / ETDRS Guidelines] ──► [Evidence Retrieval Agent (FAISS RAG)]
                                                                  │
                                                                  ▼
                                                   [Diagnostic Reasoning Agent]
                                                                  │
                                      ┌───────────────────────────┴──────────────────────────┐
                                      ▼                                                      ▼
                         [Referral Pathway Agent]                                [Explainability Agent]
                                      │                                                      │
                                      └───────────────────────────┬──────────────────────────┘
                                                                  ▼
                                                  [Explainable Clinical Report]
```

### Specialized Agents:
1. **Agent 1: Lesion Analysis Agent**
   - Hybrid CNN-Vision Transformer architecture extracting microaneurysms (MA), hemorrhages (HE), hard exudates (EX), cotton wool spots (CWS), neovascularization (NV), and venous tortuosity (VT).
   - Generates dual Grad-CAM++ maps (global severity + per-lesion isolation).
2. **Agent 2: Evidence Retrieval Agent (RAG)**
   - Queries FAISS vector index of AAO Preferred Practice Patterns, International Clinical DR Severity Scales, and clinical trial literature.
3. **Agent 3: Diagnostic Reasoning Agent**
   - Synthesizes quantitative lesion burden with retrieved clinical evidence to infer ICDR severity (Grade 0 through 4).
4. **Agent 4: Referral Recommendation Agent**
   - Recommends follow-up timelines, OCT imaging triggers, and urgency tiers (Immediate, Prompt 1-3 mo, Routine 6-12 mo).
5. **Agent 5: Explainability Agent**
   - Formulates plain-language diagnostic rationales for both ophthalmologists and patients, eliminating black-box opacity.

---

## 📂 Project Structure

```
DR-MARVEL-V2/
├── backend/
│   ├── agents/
│   │   ├── diagnostic_reasoning_agent.py
│   │   ├── evidence_formatting.py
│   │   ├── evidence_retrieval_agent.py
│   │   ├── explainability_agent.py
│   │   ├── lesion_analysis_agent.py
│   │   ├── llm_client.py                 # Dynamic Groq API integration
│   │   ├── orchestrator.py               # Pipeline orchestrator
│   │   └── referral_agent.py
│   ├── knowledge_base/
│   │   ├── documents/                    # Clinical guidelines (AAO, ICO, etc.)
│   │   └── index/                        # FAISS index and chunks
│   ├── models/
│   │   └── lesion_detector.py            # CNN + ViT model architecture
│   ├── utils/
│   │   └── gradcam.py                    # Grad-CAM++ heatmap generator
│   ├── main.py                           # FastAPI REST application
│   ├── requirements.txt                  # Python dependencies
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ApiKeyModal.jsx           # Groq API configuration modal
│   │   │   ├── EvidenceExplorer.jsx      # Interactive RAG guideline viewer
│   │   │   ├── ImageCompareSlider.jsx    # Dual-layer Grad-CAM slider
│   │   │   └── MetricsCharts.jsx         # Lesion burden & class probabilities
│   │   ├── App.jsx                       # Main application cockpit
│   │   ├── index.css                     # Black-Orange-Purple design system
│   │   ├── main.jsx
│   │   └── sampleImages.js               # Clinical test samples
│   ├── package.json
│   └── vite.config.js
├── docs/
│   └── DR-MARVEL_Draft_I.docx            # Architecture and research whitepaper
├── start_backend.bat                     # 1-Click Windows backend launcher
├── start_frontend.bat                    # 1-Click Windows frontend launcher
├── .gitignore
└── README.md
```

---

## 🚀 Quickstart Guide

### 1. Prerequisites
- **Python 3.10+** (Tested on Python 3.13)
- **Node.js 18+** & **npm**

### 2. Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate      # On Windows
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```
Backend API will be live at `http://localhost:8000`. Swagger documentation available at `http://localhost:8000/docs`.

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

---

## 🔑 Groq API Key Setup

DR-MARVEL V2 uses **Llama-3.3-70B-Versatile** hosted on Groq for sub-second agentic medical reasoning.
- Click the **"API Key Setup"** button in the top navigation bar.
- Enter your Groq API key (`gsk_...`) and click **"Test Key"**.
- *Fallback capability*: If no key is entered, DR-MARVEL V2 seamlessly switches to built-in **guideline-anchored clinical decision reasoning**, ensuring uninterrupted operation.

---

## 📜 Citation & Credits
Based on the research work:
*DR-MARVEL: Multi-Agent RAG-augmented Vision-grounded Explanatory Lesion Analysis for Diabetic Retinopathy*.
Original repository: [KeerthikRoshan7/DR-MARVEL](https://github.com/KeerthikRoshan7/DR-MARVEL)
