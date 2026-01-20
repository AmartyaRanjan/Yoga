from ..core.schemas import PoseFrame
from typing import Optional

class GestureDetector:
    def __init__(self):
        self.consecutive_frames = 0
        self.required_frames = 15 # ~0.5s at 30fps
        self.active_gesture = None
        
    def detect(self, pose: PoseFrame) -> Optional[str]:
        """
        Returns 'START', 'STOP', or None.
        """
        lm_map = {lm.id: lm for lm in pose.landmarks}
        
        # 15=left_wrist, 16=right_wrist
        # 7=left_ear, 8=right_ear
        
        if 15 not in lm_map or 16 not in lm_map or 7 not in lm_map or 8 not in lm_map:
            self.consecutive_frames = 0
            return None
            
        l_wrist = lm_map[15]
        r_wrist = lm_map[16]
        l_ear = lm_map[7]
        r_ear = lm_map[8]
        
        # Check: Hands near ears (The "Listening" Pose) -> START
        # Distance threshold
        d_left = ((l_wrist.x - l_ear.x)**2 + (l_wrist.y - l_ear.y)**2)**0.5
        d_right = ((r_wrist.x - r_ear.x)**2 + (r_wrist.y - r_ear.y)**2)**0.5
        
        threshold = 0.15 # normalized coords
        
        if d_left < threshold and d_right < threshold:
            self.consecutive_frames += 1
        else:
            self.consecutive_frames = 0
            self.active_gesture = None
            
        if self.consecutive_frames > self.required_frames and self.active_gesture != "START":
            self.active_gesture = "START"
            return "START"
            
        # Add STOP gesture (e.g. Cross arms or T-Pose) later
        
        return None
