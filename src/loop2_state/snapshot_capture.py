import cv2
import os
import threading
import time
from typing import Optional
from ..core.schemas import PoseFrame, SnapshotMetadata
from .interfaces import ISnapshotCapture

class SnapshotCapture(ISnapshotCapture):
    def __init__(self, output_dir: str = "data/snapshots"):
        self.output_dir = output_dir
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        
        self.max_error_score = 0.0
        self.last_perfect_time = 0.0
        self.cooldown = 2.0 # Seconds between snapshots of same type

    def process(self, frame_image, pose: PoseFrame, error_magnitude: float, is_perfect: bool, is_fall: bool) -> Optional[SnapshotMetadata]:
        
        trigger_type = None
        
        # Priority 1: Fall
        if is_fall:
            trigger_type = "FALL_EVENT"
        
        # Priority 2: Max Error (update if this frame is worse than previous max)
        # Only save if error is significant (> 15 deg)
        elif error_magnitude > 15.0 and error_magnitude > self.max_error_score:
            self.max_error_score = error_magnitude
            trigger_type = "MAX_ERROR"
            
        # Priority 3: Perfect Pose (throttled)
        elif is_perfect:
            now = time.time()
            if now - self.last_perfect_time > 5.0: # Snapshot every 5s of perfection
                trigger_type = "PERFECT_POSE"
                self.last_perfect_time = now

        if trigger_type:
            # Save Async
            filename = f"{trigger_type}_{int(pose.timestamp)}.jpg"
            path = os.path.join(self.output_dir, filename)
            
            # Write in thread to avoid I/O block
            threading.Thread(target=cv2.imwrite, args=(path, frame_image)).start()
            
            return SnapshotMetadata(
                filename=path,
                trigger_type=trigger_type,
                score=error_magnitude if trigger_type == "MAX_ERROR" else 0.0,
                timestamp=pose.timestamp
            )
            
        return None
