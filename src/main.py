import cv2
import time
from src.core.config_store import config_store
from src.core.schemas import FeedbackEvent
from src.loop1_reflex.input_stream import WebcamStream
from src.loop1_reflex.pose_wrapper import MediaPipePoseEstimator
from src.loop1_reflex.geometry_engine import GeometryEngine
from src.loop1_reflex.comparator import Comparator
from src.loop1_reflex.safety_monitor import SafetyMonitor
from src.loop1_reflex.renderer import FeedbackRenderer
from src.loop1_reflex.gesture import GestureDetector

from src.loop2_state.session_monitor import SessionMonitor
from src.loop2_state.snapshot_capture import SnapshotCapture

from src.loop3_author.asana_provider import LocalAsanaProvider
from src.loop3_author.memory_store import JsonMemoryStore
from src.loop3_author.report_generator import ReportGenerator

def main():
    print("[System] Initializing AI Yoga Coach...")
    
    # --- Init Loop 3 (Authoring) ---
    asana_provider = LocalAsanaProvider()
    memory_store = JsonMemoryStore()
    report_generator = ReportGenerator(memory_store)
    
    # Load Asana (Hardcoded for demo, normally UI selected)
    target_asana_name = "Warrior II"
    asana_def = asana_provider.get_asana(target_asana_name)
    if not asana_def:
        print(f"Could not load {target_asana_name}")
        return
        
    config_store.set_asana(asana_def)
    print(f"[System] Loaded Asana: {asana_def.name}")

    # --- Init Loop 2 (State) ---
    session_monitor = SessionMonitor(asana_def.name)
    snapshot_capture = SnapshotCapture()

    # --- Init Loop 1 (Reflex) ---
    pose_estimator = MediaPipePoseEstimator()
    comparator = Comparator()
    safety_monitor = SafetyMonitor()
    renderer = FeedbackRenderer()
    gesture_detector = GestureDetector()
    
    stream = WebcamStream().start()
    time.sleep(1.0) # Warmup

    print("[System] Starting Real-Time Loop. Press 'q' to quit.")
    
    prev_pose = None
    frame_count = 0
    start_time = time.time()
    
    try:
        while True:
            grabbed, frame = stream.read()
            if not grabbed or frame is None:
                continue
                
            # 1. Pose Detection
            pose = pose_estimator.process_frame(frame)
            
            feedback_event = None
            errors = []
            
            if pose:
                # 2. Safety Check
                is_safe, safety_msg = safety_monitor.check_safety(pose, prev_pose)
                
                # 3. Gesture Check
                gesture = gesture_detector.detect(pose)
                if gesture == "START":
                    print("[Gesture] Start Detected!")
                    # In a real app, this might reset the session
                
                if not is_safe:
                    feedback_event = FeedbackEvent(
                        correction_id="safety_violation",
                        message=safety_msg,
                        tone="urgent"
                    )
                else:
                    # 4. Logic: Compare if Stabilized
                    session_monitor.update(pose, None) # Update buffer first
                    
                    if session_monitor.is_stabilized():
                        # Run Comparator
                        errors = comparator.compare(pose, asana_def)
                        
                        # simple logic: Pick top error
                        if errors:
                            top_err = errors[0]
                            feedback_event = FeedbackEvent(
                                correction_id=f"{top_err['joint']}_err",
                                message=f"Fix {top_err['joint']}: {top_err['deviation']:.0f} deg",
                                tone="neutral"
                            )
                            # Log feedback to session
                            session_monitor.update(pose, feedback_event)
                        
                # 5. Snapshot Trigger
                # Calculate max error magnitude for snapshot
                max_dev = errors[0]['deviation'] if errors else 0.0
                is_perfect = (len(errors) == 0) and session_monitor.is_stabilized()
                
                snapshot_capture.process(
                    frame, pose, max_dev, is_perfect, (not is_safe)
                )

                prev_pose = pose

            # 6. Render
            output_frame = renderer.render(frame, pose, errors, feedback_event)
            
            # FPS Calculation
            frame_count += 1
            elapsed = time.time() - start_time
            if elapsed > 1.0:
                fps = frame_count / elapsed
                cv2.putText(output_frame, f"FPS: {fps:.1f}", (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                frame_count = 0
                start_time = time.time()

            cv2.imshow("AI Yoga Coach", output_frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
    except KeyboardInterrupt:
        pass
    finally:
        print("[System] Stopping...")
        stream.stop()
        pose_estimator.close()
        cv2.destroyAllWindows()
        
        # --- End Session Report ---
        metrics = session_monitor.get_metrics()
        print("[System] Generatng Session Report...")
        report = report_generator.generate_report(metrics)
        print("\n" + report + "\n")
        print(f"[System] Report saved to {memory_store.storage_dir}")

if __name__ == "__main__":
    main()
