from abc import ABC, abstractmethod
from typing import Optional, List
from ..core.schemas import PoseFrame, SessionMetrics, FeedbackEvent

class ISessionMonitor(ABC):
    @abstractmethod
    def update(self, pose: PoseFrame, feedback: Optional[FeedbackEvent]):
        """Updates internal state with latest frame and feedback."""
        pass

    @abstractmethod
    def get_metrics(self) -> SessionMetrics:
        """Returns current session metrics."""
        pass

    @abstractmethod
    def is_stabilized(self) -> bool:
        """Returns True if user has held pose stably for the required window."""
        pass

class ISnapshotCapture(ABC):
    @abstractmethod
    def process(self, frame_image, pose: PoseFrame, error_magnitude: float, is_perfect: bool, is_fall: bool):
        """
        Decides whether to save a snapshot based on triggers.
        """
        pass
