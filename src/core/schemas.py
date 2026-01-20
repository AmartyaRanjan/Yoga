from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
import time

class Landmark(BaseModel):
    id: int
    x: float
    y: float
    z: float
    visibility: float

class PoseFrame(BaseModel):
    timestamp: float = Field(default_factory=time.time)
    landmarks: List[Landmark]
    # Useful to carry raw mediapipe output if needed, but keeping it clean for now

class AngleRange(BaseModel):
    min_deg: float
    max_deg: float

class AsanaDef(BaseModel):
    name: str
    key_joints: List[str]
    ideal_angles: Dict[str, AngleRange]
    # Mapping of "condition" (e.g., "right_knee < 90") to "correction_id"
    alignment_rules: Dict[str, str] 

class FeedbackConfig(BaseModel):
    active_nudges: List[str] = Field(default_factory=list) # List of allowed correction IDs
    threshold_scaling: float = 1.0 # Multiplier for tolerance (1.0 = standard, 1.5 = easier)
    style: str = "Standard" # "Standard", "Encouraging", "Strict", "Minimal"
    cooldown_seconds: float = 3.0

class FeedbackEvent(BaseModel):
    timestamp: float = Field(default_factory=time.time)
    correction_id: str
    message: str
    tone: str

class SnapshotMetadata(BaseModel):
    filename: str
    trigger_type: str # "MAX_ERROR", "PERFECT_POSE", "FALL_EVENT"
    score: float
    timestamp: float

class SessionMetrics(BaseModel):
    session_id: str
    start_time: float
    end_time: Optional[float] = None
    asana_name: str
    stability_scores: List[float] = Field(default_factory=list)
    hold_duration_seconds: float = 0.0
    feedback_events: List[FeedbackEvent] = Field(default_factory=list)
    snapshots: List[SnapshotMetadata] = Field(default_factory=list)
    fall_detected: bool = False
