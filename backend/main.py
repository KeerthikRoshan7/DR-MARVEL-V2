"""
FastAPI backend for DR-MARVEL-V2.
Multi-Agent RAG-augmented Vision-grounded Explanatory Lesion Analysis.
"""

import os
import io
import base64
import json
from typing import Optional

from fastapi import FastAPI, UploadFile, File, Form, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from PIL import Image
from dotenv import load_dotenv

from agents.orchestrator import AMRAGOrchestrator
from agents.llm_client import LLMClient
from utils.gradcam import overlay_gradcam

load_dotenv()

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
    else:
        try:
            from huggingface_hub import hf_hub_download
            model_path = hf_hub_download(
                repo_id="ROZN/AMRAG-V1",
                filename="best_model.pt",
                local_dir="checkpoints"
            )
        except Exception as e:
            print(f"[Notice] Pre-trained weights not downloaded ({e}). Running in model architecture evaluation / clinical grounding mode.")
            model_path = None

    orchestrator = AMRAGOrchestrator(checkpoint_path=model_path, device=DEVICE)
    print("✓ DR-MARVEL-V2 multi-agent orchestrator initialized.")


@app.get("/health")
def health():
    groq_set = bool(os.environ.get("GROQ_API_KEY", "").strip())
    return {
        "status": "healthy",
        "version": "2.0.0",
        "orchestrator_loaded": orchestrator is not None,
        "env_groq_key_configured": groq_set,
        "device": DEVICE
    }


@app.post("/verify-key")
async def verify_key(body: dict):
    key = body.get("groq_api_key", "").strip()
    if not key:
        raise HTTPException(status_code=400, detail="Missing groq_api_key parameter")
    try:
        from groq import Groq
        test_client = Groq(api_key=key)
        res = test_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": "ping"}],
            max_tokens=5
        )
        return {"valid": True, "message": "Groq API key verified successfully!"}
    except Exception as e:
        return {"valid": False, "error": str(e)}


@app.get("/knowledge/documents")
def list_knowledge_docs():
    docs_dir = os.path.join(os.path.dirname(__file__), "knowledge_base", "documents")
    docs = []
    if os.path.exists(docs_dir):
        for f in os.listdir(docs_dir):
            if f.endswith(".md"):
                file_path = os.path.join(docs_dir, f)
                with open(file_path, "r", encoding="utf-8") as file:
                    content = file.read()
                docs.append({
                    "id": f,
                    "title": f.replace(".md", "").replace("_", " ").title(),
                    "size_chars": len(content),
                    "preview": content[:300] + "..."
                })
    return {"documents": docs}


@app.post("/analyze")
async def analyze(
    image: UploadFile = File(...),
    patient_metadata: Optional[str] = Form(default=None),
    x_groq_api_key: Optional[str] = Header(default=None, alias="X-Groq-Api-Key"),
):
    """
    Execute full multi-agent DR-MARVEL pipeline on fundus image:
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

    # If dynamic key is passed from frontend header, temporarily inject
    custom_key = x_groq_api_key or (metadata.get("groq_api_key") if isinstance(metadata, dict) else None)
    if custom_key:
        orchestrator.diagnostic_agent.llm_client.update_key(custom_key)
        orchestrator.referral_agent.llm_client.update_key(custom_key)
        orchestrator.explainability_agent.llm_client.update_key(custom_key)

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

    # Encode original image so frontend can display / compare seamlessly
    orig_buf = io.BytesIO()
    pil_image.save(orig_buf, format="PNG")
    original_b64 = base64.b64encode(orig_buf.getvalue()).decode("utf-8")

    report["original_image_base64"] = original_b64
    report["gradcam_overlay_png_base64"] = gradcam_b64
    report["lesion_gradcam_overlays_png_base64"] = lesion_gradcam_b64
    
    # Indicate whether live Groq was utilized or clinical rule engine
    is_live = orchestrator.diagnostic_agent.llm_client.is_configured()
    report["agent_reasoning_mode"] = "live_groq_llama_70b" if is_live else "guideline_anchored_clinical_engine"

    return JSONResponse(content=report)
