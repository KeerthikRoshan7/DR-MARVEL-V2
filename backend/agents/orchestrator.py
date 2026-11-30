"""
Agentic Clinical Reasoning Engine orchestrator for DR-MARVEL-V2.
"""

import time
import torch
import numpy as np
from PIL import Image
from agents.lesion_analysis_agent import LesionAnalysisAgent
from agents.evidence_retrieval_agent import EvidenceRetrievalAgent
from agents.diagnostic_reasoning_agent import DiagnosticReasoningAgent
from agents.referral_agent import ReferralAgent
from agents.explainability_agent import ExplainabilityAgent
from agents.llm_client import LLMClient


class AMRAGOrchestrator:
    def __init__(self, checkpoint_path: str | None = None, device: str = "cpu"):
        self.llm_client = LLMClient()
        
        self.model = None
        if checkpoint_path:
            try:
                self.model = self.load_checkpoint(checkpoint_path)
            except Exception as e:
                print(f"[Orchestrator] Could not load checkpoint from {checkpoint_path}: {e}")
                self.model = None
            
        self.lesion_agent = LesionAnalysisAgent(
            checkpoint_path=checkpoint_path, 
            model=self.model, 
            device=device
        )
        
        self.retrieval_agent = EvidenceRetrievalAgent()
        self.diagnostic_agent = DiagnosticReasoningAgent(llm_client=self.llm_client)
        self.referral_agent = ReferralAgent(llm_client=self.llm_client)
        self.explainability_agent = ExplainabilityAgent(llm_client=self.llm_client)
      
    def load_checkpoint(self, checkpoint_path):
        torch.serialization.add_safe_globals([
            np.core.multiarray.scalar,
            np.dtype,
            np.dtypes.Float64DType
        ])
        return torch.load(checkpoint_path, map_location="cpu", weights_only=True)
      
    def run(self, image: Image.Image, patient_metadata: dict | None = None,
            top_k_evidence: int = 5) -> dict:
        timings = {}

        t0 = time.time()
        lesion_findings = self.lesion_agent.analyze(image)
        timings["lesion_analysis_s"] = round(time.time() - t0, 2)

        t0 = time.time()
        evidence = self.retrieval_agent.retrieve_sync(lesion_findings, top_k=top_k_evidence)
        timings["evidence_retrieval_s"] = round(time.time() - t0, 2)

        t0 = time.time()
        diagnostic_result = self.diagnostic_agent.reason(
            lesion_findings, evidence, patient_metadata=patient_metadata
        )
        timings["diagnostic_reasoning_s"] = round(time.time() - t0, 2)

        t0 = time.time()
        referral_result = self.referral_agent.recommend(diagnostic_result)
        timings["referral_recommendation_s"] = round(time.time() - t0, 2)

        t0 = time.time()
        explanation = self.explainability_agent.explain(
            lesion_findings, diagnostic_result, referral_result
        )
        timings["explainability_s"] = round(time.time() - t0, 2)

        # Grad-CAM maps are numpy arrays -- keep separate from the JSON-safe report
        gradcam_map = lesion_findings.pop("gradcam_map", None)
        lesion_gradcam_maps = lesion_findings.pop("lesion_gradcam_maps", None)
        lesion_findings.pop("fused_features", None)

        report = {
            "model_checkpoint_status": "trained" if lesion_findings.pop("is_trained_checkpoint", False) else "UNTRAINED_DEMO_MODE",
            "lesion_findings": lesion_findings,
            "retrieved_evidence": evidence,
            "diagnosis": {
                k: v for k, v in diagnostic_result.items() if not k.startswith("_")
            },
            "referral": referral_result,
            "explanation": explanation,
            "timings": timings,
        }
        return report, gradcam_map, lesion_gradcam_maps
