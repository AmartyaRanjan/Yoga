import json
import os
from typing import List
from ..core.schemas import SessionMetrics
from .interfaces import IMemoryStore

class JsonMemoryStore(IMemoryStore):
    def __init__(self, storage_dir: str = "data/memory"):
        self.storage_dir = storage_dir
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir)
        self.index_file = os.path.join(self.storage_dir, "index.json")
        self._load_index()

    def _load_index(self):
        if os.path.exists(self.index_file):
            with open(self.index_file, 'r') as f:
                self.index = json.load(f)
        else:
            self.index = []

    def _save_index(self):
        with open(self.index_file, 'w') as f:
            json.dump(self.index, f, indent=2)

    def store_session(self, metrics: SessionMetrics, summary_text: str):
        # Save detailed metrics
        filename = f"{metrics.session_id}.json"
        path = os.path.join(self.storage_dir, filename)
        
        # We also want to store the summary text for searching
        record = {
            "session_id": metrics.session_id,
            "timestamp": metrics.start_time,
            "asana": metrics.asana_name,
            "summary": summary_text,
            "stability_avg": sum(metrics.stability_scores)/len(metrics.stability_scores) if metrics.stability_scores else 0 
        }
        
        with open(path, 'w') as f:
            f.write(metrics.model_dump_json(indent=2))
            
        self.index.append(record)
        self._save_index()

    def retrieve_context(self, current_asana_name: str, limit: int = 3) -> str:
        # Simple retrieval: Get last N sessions for this asana
        relevant = [r for r in self.index if r['asana'] == current_asana_name]
        relevant.sort(key=lambda x: x['timestamp'], reverse=True)
        
        selected = relevant[:limit]
        
        context_str = "Recent Sessions:\n"
        for s in selected:
            context_str += f"- {s['timestamp']}: Stability {s['stability_avg']:.2f}. Notes: {s['summary']}\n"
            
        return context_str
