import math
import numpy as np
from typing import Dict, List, Optional
from ..core.schemas import PoseFrame, Landmark

class GeometryEngine:
    
    @staticmethod
    def calculate_angle(a: Landmark, b: Landmark, c: Landmark) -> float:
        """
        Calculates the angle at B between A-B-C in degrees.
        Uses 3D coordinates (x, y, z).
        """
        # Convert to numpy arrays
        va = np.array([a.x, a.y, a.z])
        vb = np.array([b.x, b.y, b.z])
        vc = np.array([c.x, c.y, c.z])
        
        # Vectors
        ba = va - vb
        bc = vc - vb
        
        # Norms
        norm_ba = np.linalg.norm(ba)
        norm_bc = np.linalg.norm(bc)
        
        # Avoid division by zero
        if norm_ba == 0 or norm_bc == 0:
            return 0.0
            
        # Cosine rule
        cosine_angle = np.dot(ba, bc) / (norm_ba * norm_bc)
        
        # Clamp to [-1, 1] to handle floating point errors
        cosine_angle = np.clip(cosine_angle, -1.0, 1.0)
        
        angle = np.degrees(np.arccos(cosine_angle))
        
        return angle

    @staticmethod
    def get_landmark_by_id(pose: PoseFrame, idx: int) -> Optional[Landmark]:
        for lm in pose.landmarks:
            if lm.id == idx:
                return lm
        return None

    @classmethod
    def analyze_pose(cls, pose: PoseFrame) -> Dict[str, float]:
        """
        Calculates all relevant joint angles for the pose.
        Returns a dictionary of angle_name -> degrees.
        MediaPipe IDs:
        11=left_shoulder, 12=right_shoulder
        13=left_elbow, 14=right_elbow
        15=left_wrist, 16=right_wrist
        23=left_hip, 24=right_hip
        25=left_knee, 26=right_knee
        27=left_ankle, 28=right_ankle
        """
        angles = {}
        
        # Helper to get points
        def get_pts(id1, id2, id3):
            return (cls.get_landmark_by_id(pose, id1),
                    cls.get_landmark_by_id(pose, id2),
                    cls.get_landmark_by_id(pose, id3))
        
        # Left Knee (Hip-Knee-Ankle)
        a, b, c = get_pts(23, 25, 27)
        if all([a, b, c]):
            angles['left_knee'] = cls.calculate_angle(a, b, c)

        # Right Knee (Hip-Knee-Ankle)
        a, b, c = get_pts(24, 26, 28)
        if all([a, b, c]):
            angles['right_knee'] = cls.calculate_angle(a, b, c)

        # Left Hip (Shoulder-Hip-Knee) - Extension
        a, b, c = get_pts(11, 23, 25)
        if all([a, b, c]):
            angles['left_hip'] = cls.calculate_angle(a, b, c)

        # Right Hip (Shoulder-Hip-Knee) - Extension
        a, b, c = get_pts(12, 24, 26)
        if all([a, b, c]):
            angles['right_hip'] = cls.calculate_angle(a, b, c)
            
        # Shoulders (Elbow-Shoulder-Hip) - Abduction/Flexion proxy
        a, b, c = get_pts(13, 11, 23)
        if all([a, b, c]):
            angles['left_shoulder'] = cls.calculate_angle(a, b, c)
            
        a, b, c = get_pts(14, 12, 24)
        if all([a, b, c]):
            angles['right_shoulder'] = cls.calculate_angle(a, b, c)

        return angles
