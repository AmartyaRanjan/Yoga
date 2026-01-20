import cv2
import numpy as np
from typing import List, Optional
from ..core.schemas import PoseFrame, FeedbackEvent

class FeedbackRenderer:
    def __init__(self):
        self.connections = [
            (11, 12), (11, 23), (12, 24), # Torso
            (23, 24), # Hips
            (11, 13), (13, 15), # Left Arm
            (12, 14), (14, 16), # Right Arm
            (23, 25), (25, 27), # Left Leg
            (24, 26), (26, 28)  # Right Leg
        ]
        
    def render(self, image: np.ndarray, pose: PoseFrame, errors: List[dict], feedback: Optional[FeedbackEvent]) -> np.ndarray:
        h, w, _ = image.shape
        
        # 1. Draw Skeleton
        landmark_map = {lm.id: lm for lm in pose.landmarks}
        
        # Determine color for each joint based on errors
        error_joints = set([e['joint'] for e in errors])
        
        # Draw Lines
        for start_id, end_id in self.connections:
            if start_id in landmark_map and end_id in landmark_map:
                p1 = landmark_map[start_id]
                p2 = landmark_map[end_id]
                pt1 = (int(p1.x * w), int(p1.y * h))
                pt2 = (int(p2.x * w), int(p2.y * h))
                
                cv2.line(image, pt1, pt2, (255, 255, 255), 2)

        # Draw Points
        for lm in pose.landmarks:
            cx, cy = int(lm.x * w), int(lm.y * h)
            # Map mp_pose ids to our named joints loosely for coloring
            # Simply: is this joint part of an error?
            # We need a mapping from ID to Name. 
            # Simple Hack: Highlight everything Green unless global error?
            # Better: Pass "highlight_ids"
            color = (0, 255, 0) # Green
            # If we had ID mapping, we'd check if ID is in error_joints
            
            cv2.circle(image, (cx, cy), 4, color, -1)

        # 2. visual Cues (Arrows) - Placeholder
        # If error says "Bend Knee", draw arrow near knee.
        
        # 3. Draw Text Feedback
        if feedback:
            # Box background
            cv2.rectangle(image, (10, 10), (w-10, 60), (0, 0, 0), -1)
            cv2.putText(image, feedback.message, (20, 45), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
            
        return image
