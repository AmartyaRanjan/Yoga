from collections import deque
import numpy as np
from typing import List, Optional
from ..core.schemas import PoseFrame, FeedbackEvent

class CircularBuffer:
    def __init__(self, capacity_seconds: int = 10, fps: int = 30):
        self.capacity = capacity_seconds * fps
        self.poses: deque[PoseFrame] = deque(maxlen=self.capacity)
        self.feedbacks: deque[FeedbackEvent] = deque(maxlen=self.capacity)
        
    def add_pose(self, pose: PoseFrame):
        self.poses.append(pose)
        
    def add_feedback(self, feedback: FeedbackEvent):
        self.feedbacks.append(feedback)
        
    def get_stability_std_dev(self, window_frames: int = 30) -> float:
        """
        Calculates standard deviation of mean landmark movements over window.
        Lower is more stable.
        """
        if len(self.poses) < window_frames:
            return 1.0 # Unstable default
            
        recent = list(self.poses)[-window_frames:]
        
        # Calculate movement of hips (center of mass proxy)
        # 23=left_hip, 24=right_hip
        
        coords = []
        for p in recent:
            l_hip = next((lm for lm in p.landmarks if lm.id==23), None)
            r_hip = next((lm for lm in p.landmarks if lm.id==24), None)
            if l_hip and r_hip:
                cx = (l_hip.x + r_hip.x) / 2
                cy = (l_hip.y + r_hip.y) / 2
                coords.append((cx, cy))
                
        if not coords:
            return 1.0
            
        coords_arr = np.array(coords)
        std_x = np.std(coords_arr[:, 0])
        std_y = np.std(coords_arr[:, 1])
        
        return float((std_x + std_y) / 2)
