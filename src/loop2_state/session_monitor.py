import time
import uuid
from typing import Optional
from ..core.schemas import PoseFrame, SessionMetrics, FeedbackEvent
from .interfaces import ISessionMonitor
from .buffer import CircularBuffer

class SessionMonitor(ISessionMonitor):
    def __init__(self, asana_name: str):
        self.session_id = str(uuid.uuid4())
        self.metrics = SessionMetrics(
            session_id=self.session_id,
            start_time=time.time(),
            asana_name=asana_name
        )
        self.buffer = CircularBuffer(capacity_seconds=30)
        self.pose_start_timestamp = None
        self.min_hold_time = 5.0 # Seconds before feedback starts
        self.active_hold_duration = 0.0

    def update(self, pose: PoseFrame, feedback: Optional[FeedbackEvent]):
        self.buffer.add_pose(pose)
        if feedback:
            self.buffer.add_feedback(feedback)
            self.metrics.feedback_events.append(feedback)

        # Logic for hold duration
        # Simple heuristic: If stability deviation is low, we are "holding"
        deviation = self.buffer.get_stability_std_dev(window_frames=15)
        self.metrics.stability_scores.append(1.0 - deviation) # Store raw score

        # Check if "holding" (arbitrary threshold for deviation)
        is_stable = deviation < 0.05 # Need to tune this
        
        if is_stable:
            if self.pose_start_timestamp is None:
                self.pose_start_timestamp = pose.timestamp
            
            # Update cumulative hold time
            self.active_hold_duration = pose.timestamp - self.pose_start_timestamp
        else:
            # Reset if user moves too much? 
            # Or just pause counting. Let's pause counting for now, 
            # but reset start timestamp if we break pose completely.
            # For simplicity, if Deviation > 0.1, we reset the "Stabilization Window".
            if deviation > 0.1:
                self.pose_start_timestamp = None
                self.active_hold_duration = 0.0

    def get_metrics(self) -> SessionMetrics:
        self.metrics.hold_duration_seconds = self.active_hold_duration
        self.metrics.end_time = time.time()
        return self.metrics

    def is_stabilized(self) -> bool:
        """Returns True if user has held pose stably for > 5 seconds."""
        return self.active_hold_duration >= self.min_hold_time
