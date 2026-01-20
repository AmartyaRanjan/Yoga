from abc import ABC, abstractmethod
from typing import Optional, List, Tuple
from ..core.schemas import PoseFrame, AsanaDef, FeedbackEvent

class IPoseEstimator(ABC):
    @abstractmethod
    def process_frame(self, image_array) -> Optional[PoseFrame]:
        """Detects pose in a numpy image array."""
        pass

class ISafetyMonitor(ABC):
    @abstractmethod
    def check_safety(self, current_pose: PoseFrame, previous_pose: Optional[PoseFrame]) -> Tuple[bool, str]:
        """
        Checks for safety violations (falls, sudden movements).
        Returns (is_unsafe, reason).
        """
        pass

class IComparator(ABC):
    @abstractmethod
    def compare(self, pose: PoseFrame, asana: AsanaDef) -> List[dict]:
        """
        Compares live pose against asana definition.
        Returns a list of raw error dictionaries (e.g., {'joint': 'knee', 'error': 15.0}).
        """
        pass

class IFeedbackManager(ABC):
    @abstractmethod
    def decide_feedback(self, errors: List[dict], stability_score: float) -> Optional[FeedbackEvent]:
        """
        Decides if feedback should be shown based on errors and policies (cooldowns, priority).
        """
        pass
