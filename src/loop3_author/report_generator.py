from typing import List
from ..core.schemas import SessionMetrics
from .interfaces import IReportGenerator, IMemoryStore
from .llm_client import LLMClient

class ReportGenerator(IReportGenerator):
    def __init__(self, memory_store: IMemoryStore):
        self.memory = memory_store
        self.llm = LLMClient()

    def generate_report(self, metrics: SessionMetrics) -> str:
        # 1. Gather Context
        context = self.memory.retrieve_context(metrics.asana_name)
        
        # 2. Prepare Data Summary
        avg_stability = 0.0
        if metrics.stability_scores:
            avg_stability = sum(metrics.stability_scores) / len(metrics.stability_scores)
            
        summary_data = f"""
        Asana: {metrics.asana_name}
        Duration: {metrics.hold_duration_seconds:.1f}s
        Avg Stability Score: {avg_stability:.2f} (1.0 is perfect)
        Fall Detected: {metrics.fall_detected}
        Feedback Events: {len(metrics.feedback_events)}
        Snapshots taken: {len(metrics.snapshots)}
        Previous Context:
        {context}
        """
        
        # 3. Call LLM
        print("[Loop 3] Generating Report via LLM...")
        report_text = self.llm.generate_report(summary_data)
        
        # 4. Save to Memory
        self.memory.store_session(metrics, report_text)
        
        return report_text
