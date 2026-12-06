"""
FastAPI backend for DR-MARVEL-V2.
Multi-Agent RAG-augmented Vision-grounded Explanatory Lesion Analysis.
Reads GROQ_API_KEY directly from environment variables (.env or OS).
"""

import os
import io
import base64
import json
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, UploadFile, File, Form, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from PIL import Image
from dotenv import load_dotenv

# Load .env file from the current directory or parent (override stale OS env vars)
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)

from agents.orchestrator import AMRAGOrchestrator
from utils.gradcam import overlay_gradcam

CHECKPOINT_PATH = os.environ.get("LESION_CHECKPOINT_PATH", "checkpoints/best_model.pt")
DEVICE = os.environ.get("DEVICE", "cpu")

app = FastAPI(
    title="DR-MARVEL V2 API",
    description="Multi-Agent RAG-augmented Vision-grounded Explanatory Lesion Analysis for Diabetic Retinopathy",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

orchestrator: Optional[AMRAGOrchestrator] = None


@app.on_event("startup")
def load_pipeline():
    global orchestrator
    model_path = None
    if os.path.exists(CHECKPOINT_PATH):
        model_path = CHECKPOINT_PATH
    
    orchestrator = AMRAGOrchestrator(checkpoint_path=model_path, device=DEVICE)
    env_groq = os.environ.get("GROQ_API_KEY", "").strip()
    status_str = f"Live Groq (model={orchestrator.llm_client.active_model})" if env_groq else "Guideline RAG Engine"
    print(f"✓ DR-MARVEL-V2 Orchestrator ready on {DEVICE}. Mode: {status_str}")


@app.get("/health")
def health():
    env_key = os.environ.get("GROQ_API_KEY", "").strip()
    return {
        "status": "healthy",
        "version": "2.0.0",
        "orchestrator_loaded": orchestrator is not None,
        "env_groq_key_configured": bool(env_key),
        "active_model": orchestrator.llm_client.active_model if orchestrator else "llama-3.1-8b-instant",
        "device": DEVICE
    }


@app.get("/knowledge/documents")
def list_knowledge_docs():
    docs_dir = Path(__file__).resolve().parent / "knowledge_base" / "documents"
    docs = []
    if docs_dir.exists():
        for f in docs_dir.glob("*.md"):
            with open(f, "r", encoding="utf-8") as file:
                content = file.read()
            docs.append({
                "id": f.name,
                "title": f.stem.replace("_", " ").title(),
                "size_chars": len(content),
                "preview": content[:280] + "..."
            })
    return {"documents": docs}


@app.post("/analyze")
async def analyze(
    image: UploadFile = File(...),
    patient_metadata: Optional[str] = Form(default=None),
    x_groq_api_key: Optional[str] = Header(default=None, alias="X-Groq-Api-Key"),
):
    """
    Run multi-agent DR-MARVEL pipeline on fundus image:
    1. Lesion Analysis Agent (ViT + CNN Hybrid, Grad-CAM++)
    2. Evidence Retrieval Agent (FAISS RAG over AAO/ICO guidelines)
    3. Diagnostic Reasoning Agent (Semantic Clinical Alignment)
    4. Referral Recommendation Agent (Urgency & pathway)
    5. Explainability Agent (Human-interpretable decision rationale)
    """
    if orchestrator is None:
        raise HTTPException(status_code=503, detail="Pipeline engine not loaded yet.")

    try:
        contents = await image.read()
        pil_image = Image.open(io.BytesIO(contents)).convert("RGB")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid image format: {e}")

    metadata = None
    if patient_metadata:
        try:
            metadata = json.loads(patient_metadata)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="patient_metadata must be valid JSON")

    # Priority for Groq API key: 
    # 1. Environment variable GROQ_API_KEY (highest priority as requested)
    # 2. X-Groq-Api-Key header (if user wants to override)
    # 3. In-metadata key
    env_groq = os.environ.get("GROQ_API_KEY", "").strip()
    target_key = env_groq or x_groq_api_key or (metadata.get("groq_api_key") if isinstance(metadata, dict) else None)
    
    if target_key:
        orchestrator.llm_client.update_key(target_key)
    
    report, gradcam_map, lesion_gradcam_maps = orchestrator.run(pil_image, patient_metadata=metadata)

    gradcam_b64 = None
    if gradcam_map is not None:
        overlay_img = overlay_gradcam(pil_image, gradcam_map)
        buf = io.BytesIO()
        overlay_img.save(buf, format="PNG")
        gradcam_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

    lesion_gradcam_b64 = {}
    for name, cam in (lesion_gradcam_maps or {}).items():
        overlay_img = overlay_gradcam(pil_image, cam)
        buf = io.BytesIO()
        overlay_img.save(buf, format="PNG")
        lesion_gradcam_b64[name] = base64.b64encode(buf.getvalue()).decode("utf-8")

    # Encode original image
    orig_buf = io.BytesIO()
    pil_image.save(orig_buf, format="PNG")
    original_b64 = base64.b64encode(orig_buf.getvalue()).decode("utf-8")

    report["original_image_base64"] = original_b64
    report["gradcam_overlay_png_base64"] = gradcam_b64
    report["lesion_gradcam_overlays_png_base64"] = lesion_gradcam_b64
    
    is_live = orchestrator.llm_client.is_configured()
    active_m = orchestrator.llm_client.active_model
    report["agent_reasoning_mode"] = f"live_groq_{active_m}" if is_live else "guideline_anchored_clinical_engine"

    return JSONResponse(content=report)
