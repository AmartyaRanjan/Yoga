from typing import Tuple, Optional
import numpy as np
from ..core.schemas import PoseFrame
from .interfaces import ISafetyMonitor

class SafetyMonitor(ISafetyMonitor):
    def __init__(self, velocity_threshold: float = 0.3, fall_threshold_y: float = 0.1):
        """
        velocity_threshold: Max allowed movement per frame (normalized coords 0-1).
        fall_threshold_y: Min downward movement per frame to consider a fall.
        """
        self.max_velocity = velocity_threshold
        self.fall_threshold = fall_threshold_y

    def check_safety(self, current_pose: PoseFrame, previous_pose: Optional[PoseFrame]) -> Tuple[bool, str]:
        if previous_pose is None:
            return True, "Initializing"

        dt = current_pose.timestamp - previous_pose.timestamp
        if dt <= 0:
            return True, "Safe"

        # Check Nose and Hips for rapid movement
        # 0=nose, 23=left_hip, 24=right_hip
        key_ids = [0, 23, 24]
        
        current_map = {lm.id: lm for lm in current_pose.landmarks}
        prev_map = {lm.id: lm for lm in previous_pose.landmarks}

        for pid in key_ids:
            if pid not in current_map or pid not in prev_map:
                continue
                
            curr = current_map[pid]
            prev = prev_map[pid]
            
            # 1. Velocity Check
            dist = np.sqrt((curr.x - prev.x)**2 + (curr.y - prev.y)**2)
            # Normalize by time? For now, per-frame is simpler if FPS is stable.
            # If 30fps, dt ~ 0.033. velocity = dist/dt.
            velocity = dist / dt
            
            # Heuristic: If velocity > threshold (normalized units per second)
            # Let's assume threshold is passed as per-frame or per-second.
            # Let's say max_velocity is in units/sec. 
            # 0.3 units/sec means it takes 3 seconds to cross the screen. That's slow.
            # A fall is fast. Maybe 2.0 units/sec?
            # Let's use a simpler per-frame delta for robustness against jitter.
            
            if dist > self.max_velocity:
                 return False, f"Sudden Movement Detected (Joint {pid})"

            # 2. Fall Check (Rapid Y increase = going down in image coords)
            # If hip drops faster than threshold
            if pid in [23, 24]:
                y_drop = curr.y - prev.y # Positive y is down
                if y_drop > self.fall_threshold:
                    return False, "Fall Detected"

        return True, "Safe"
