from typing import List, Dict
from ..core.schemas import PoseFrame, AsanaDef
from .interfaces import IComparator
from .geometry_engine import GeometryEngine

class Comparator(IComparator):
    def __init__(self):
        self.geo_engine = GeometryEngine()
        # In a real scenario, we might want to dependency inject ConfigStore, 
        # but importing the singleton is fine for this architecture.

    def compare(self, pose: PoseFrame, asana: AsanaDef) -> List[dict]:
        """
        Calculates errors between current pose and asana definition.
        """
        current_angles = self.geo_engine.analyze_pose(pose)
        errors = []

        # Iterate through ideal angles defined in the Asana
        for joint_name, angle_range in asana.ideal_angles.items():
            if joint_name not in current_angles:
                continue

            current_val = current_angles[joint_name]
            
            # Check if out of bounds
            if current_val < angle_range.min_deg:
                deviation = angle_range.min_deg - current_val
                errors.append({
                    "joint": joint_name,
                    "error_type": "under_extended",
                    "deviation": deviation,
                    "current": current_val,
                    "target": angle_range.min_deg
                })
            elif current_val > angle_range.max_deg:
                deviation = current_val - angle_range.max_deg
                errors.append({
                    "joint": joint_name,
                    "error_type": "over_extended",
                    "deviation": deviation,
                    "current": current_val,
                    "target": angle_range.max_deg
                })
                
        # Sort errors by magnitude (deviation) descending
        errors.sort(key=lambda x: x['deviation'], reverse=True)
        
        return errors
