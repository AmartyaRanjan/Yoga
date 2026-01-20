import cv2
import mediapipe as mp
import time
import numpy as np
from typing import Optional
from ..core.schemas import PoseFrame, Landmark
from .interfaces import IPoseEstimator

class MediaPipePoseEstimator(IPoseEstimator):
    def __init__(self, 
                 model_complexity: int = 1, 
                 min_detection_confidence: float = 0.5, 
                 min_tracking_confidence: float = 0.5):
        try:
            self.mp_pose = mp.solutions.pose
            self.pose = self.mp_pose.Pose(
                model_complexity=model_complexity,
                min_detection_confidence=min_detection_confidence,
                min_tracking_confidence=min_tracking_confidence,
                static_image_mode=False 
            )
            self.disabled = False
        except AttributeError as e:
            print(f"[WARNING] MediaPipe Pose not available: {e}")
            print("[WARNING] Running in NO-OP mode (Pose detection disabled).")
            self.disabled = True
        except Exception as e:
            print(f"[WARNING] MediaPipe Init failed: {e}")
            self.disabled = True

    def process_frame(self, image_array: np.ndarray) -> Optional[PoseFrame]:
        if self.disabled:
             return None
             
        # Convert BGR to RGB
        image_rgb = cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB)
        
        # Process
        results = self.pose.process(image_rgb)
        
        if not results.pose_landmarks:
            return None
            
        # Convert to Schema
        landmarks = []
        for idx, lm in enumerate(results.pose_landmarks.landmark):
            landmarks.append(Landmark(
                id=idx,
                x=lm.x,
                y=lm.y,
                z=lm.z,
                visibility=lm.visibility
            ))
            
        return PoseFrame(
            timestamp=time.time(),
            landmarks=landmarks
        )

    def close(self):
        if not self.disabled:
            self.pose.close()
