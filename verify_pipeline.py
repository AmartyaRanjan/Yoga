import cv2
import numpy as np
import os
import shutil
from src.core.config_store import config_store
from src.loop1_reflex.pose_wrapper import MediaPipePoseEstimator
from src.loop1_reflex.geometry_engine import GeometryEngine
from src.loop2_state.session_monitor import SessionMonitor
from src.loop2_state.snapshot_capture import SnapshotCapture
from src.loop3_author.asana_provider import LocalAsanaProvider
from src.loop3_author.memory_store import JsonMemoryStore
from src.loop3_author.report_generator import ReportGenerator

class MockPoseEstimator:
    def process_frame(self, image_array):
        # Return none to let the loop simulate its own pose logic or 
        # return a dummy pose. In test_end_to_end below, we construct
        # the pose manually inside the loop, so this can just return None
        # or we can move the mock pose creation here.
        
        # However, the originally written test loop calls session_monitor.update(mock_pose)
        # directly, bypassing pose_estimator.process_frame().
        # So we just need this class to exist and not crash.
        return None

def test_end_to_end():
    print("--- Starting End-to-End Verification (Headless) ---")
    
    # 1. Setup
    asana_provider = LocalAsanaProvider()
    warrior = asana_provider.get_asana("Warrior II")
    assert warrior is not None, "Failed to load Warrior II"
    config_store.set_asana(warrior)
    
    session_monitor = SessionMonitor("Warrior II")
    # Redirect snapshots to a test dir
    if os.path.exists("data/test_snapshots"):
        shutil.rmtree("data/test_snapshots")
    snapshot = SnapshotCapture(output_dir="data/test_snapshots")
    
    memory = JsonMemoryStore(storage_dir="data/test_memory")
    reporter = ReportGenerator(memory)
    
    # USE MOCK
    pose_estimator = MockPoseEstimator()
    
    # 2. Simulate Frames
    # Create valid dummy image (black)
    dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    from src.core.schemas import PoseFrame, Landmark
    import time
    
    print("Simulating 100 frames...")
    for i in range(100):
        # Mock a pose
        mock_pose = PoseFrame(
            timestamp=time.time(),
            landmarks=[Landmark(id=j, x=0.5, y=0.5, z=0.0, visibility=1.0) for j in range(33)]
        )
        # Tweak mock pose to simulate movement/stability
        # Stable pose
        mock_pose.landmarks[23].x = 0.5 + (0.001 * (i % 2)) 
        
        session_monitor.update(mock_pose, None)
        
        # Trigger snapshot logic (fake error)
        snapshot.process(dummy_frame, mock_pose, 20.0, False, False)
        
        time.sleep(0.01)
        
    # 3. Verify Session Metrics
    metrics = session_monitor.get_metrics()
    print(f"Session Duration: {metrics.end_time - metrics.start_time:.2f}s")
    print(f"Hold Duration: {metrics.hold_duration_seconds:.2f}s")
    
    assert metrics.asana_name == "Warrior II"
    assert len(metrics.stability_scores) == 100
    
    # 4. Verify Snapshot
    snapshots = os.listdir("data/test_snapshots")
    print(f"Snapshots captured: {len(snapshots)}")
    # We forced a high error (20.0), so should have MAX_ERROR snapshots
    
    # 5. Verify Report
    print("Generating Report...")
    report = reporter.generate_report(metrics)
    assert "Warrior II" in report
    
    # Verify memory storage
    memory_files = os.listdir("data/test_memory")
    assert "index.json" in memory_files
    print("Report saved and indexed.")
    
    print("--- Verification PASSED ---")

if __name__ == "__main__":
    test_end_to_end()
