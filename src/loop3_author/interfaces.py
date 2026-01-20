from abc import ABC, abstractmethod
from typing import Optional, List
from ..core.schemas import AsanaDef, SessionMetrics, FeedbackConfig

class IAsanaProvider(ABC):
    @abstractmethod
    def get_asana(self, name: str) -> Optional[AsanaDef]:
        """
        Retrieves AsanaDef. 
        If not in DB, implementation should trigger LLM workflow to generate it.
        """
        pass

class IMemoryStore(ABC):
    @abstractmethod
    def store_session(self, metrics: SessionMetrics, summary_text: str):
        """Persists session data and embeddings."""
        pass

    @abstractmethod
    def retrieve_context(self, current_user_id: str, limit: int = 5) -> str:
        """Retrieves relevant past session summaries for context."""
        pass

class IReportGenerator(ABC):
    @abstractmethod
    def generate_report(self, metrics: SessionMetrics, context: str) -> str:
        """Generates a text/markdown report using LLM."""
        pass
