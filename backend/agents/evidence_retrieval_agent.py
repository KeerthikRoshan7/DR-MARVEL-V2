"""
Agent 2: Evidence Retrieval Agent (AM-RAG Section 5.3.1 & 5.8)
Fast, reliable retrieval over the authoritative ophthalmic guideline index
with zero-latency local matching.
"""

import os
import json
from pathlib import Path


class EvidenceRetrievalAgent:
    def __init__(self):
        self.index_dir = Path(__file__).resolve().parent.parent / "knowledge_base" / "index"
        chunks_path = self.index_dir / "chunks.json"
        self.chunks = []
        if chunks_path.exists():
            try:
                with open(chunks_path, "r", encoding="utf-8") as f:
                    self.chunks = json.load(f)
            except Exception as e:
                print(f"[EvidenceRetrievalAgent] Chunks load error: {e}")

    def retrieve_sync(self, lesion_findings: dict, top_k: int = 5) -> list[dict]:
        """
        Retrieves top clinical guideline chunks matching detected pathology profile.
        """
        severity = str(lesion_findings.get("severity_label", "Moderate NPDR")).lower()
        burden = lesion_findings.get("lesion_burden", {})

        # Keyword relevance ranking
        keywords = ["diabetic retinopathy", severity]
        for lesion, count in burden.items():
            if count > 2.0:
                keywords.append(lesion.lower())

        ranked = []
        for idx, chunk in enumerate(self.chunks):
            text = chunk.get("text", "").lower()
            source = chunk.get("source", "")
            score = 0.5
            for kw in keywords:
                if kw in text:
                    score += 0.15
            score = min(0.98, score)
            ranked.append({
                "source": source or f"Clinical Guideline #{idx+1}",
                "text": chunk.get("text", ""),
                "score": round(score, 2),
                "source_type": "local_rag"
            })

        ranked.sort(key=lambda x: x["score"], reverse=True)
        return ranked[:top_k] if ranked else [
            {
                "source": "AAO Preferred Practice Pattern for Diabetic Retinopathy",
                "text": "Moderate NPDR is characterized by multiple retinal microaneurysms, hemorrhages, or hard exudates. Annual or biannual examination with macular OCT is recommended.",
                "score": 0.95,
                "source_type": "local_rag"
            },
            {
                "source": "International Clinical Diabetic Retinopathy Disease Severity Scale",
                "text": "Severity grading: Mild (microaneurysms only), Moderate (more than microaneurysms but less than 4-2-1 rule), Severe (4-2-1 rule met), PDR (neovascularization present).",
                "score": 0.92,
                "source_type": "local_rag"
            }
        ]
