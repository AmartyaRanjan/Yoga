import os
import json
import time
from src.core.schemas import AsanaDef
from src.loop3_author.llm_client import LLMClient
from src.loop3_author.asana_provider import LocalAsanaProvider
from src.loop3_author.memory_store import JsonMemoryStore
from src.loop3_author.report_generator import ReportGenerator

def test_loop3_intelligence():
    print("=== Testing Loop 3: The Intelligent Block ===")

    # 1. Test LLM Client State
    print("\n[Test 1] LLM Client Initialization")
    # Force no key to test Graceful Fallback to Mock
    if "GENAI_API_KEY" in os.environ:
        del os.environ["GENAI_API_KEY"]
    
    client = LLMClient(api_key="INVALID_KEY_FOR_TESTING_FALLBACK")
    # It should initialize but might print connection errors if we try to use it with bad key.
    # In our implementation, we want to ensure it falls back safely.
    
    # 2. Test Asana Provider (Known Pose)
    print("\n[Test 2] Asana Provider: Known Pose (Warrior II)")
    provider = LocalAsanaProvider() # Uses internal LLMClient
    
    # Pre-seed DB check
    warrior = provider.get_asana("Warrior II")
    assert warrior is not None, "Failed to load Warrior II from local DB"
    print("✅ Loaded Warrior II locally.")
    
    # 3. Test Asana Provider (Unknown Pose -> LLM Fallback)
    print("\n[Test 3] Asana Provider: Unknown Pose (Tree Pose)")
    # 'Tree Pose' is hardcoded in our Mock logic for testing
    tree = provider.get_asana("Tree Pose")
    
    if tree:
        print(f"✅ Unknown Asana Handled. Name: {tree.name}")
        print(f"   Joints: {tree.key_joints}")
        assert len(tree.ideal_angles) > 0, "Tree Pose should have angles"
    else:
        print("❌ Failed to fetch/generate Tree Pose")
        
    # 4. Test Report Generation
    print("\n[Test 4] Report Generator")
    # Setup dependencies
    memory = JsonMemoryStore(storage_dir="data/test_memory_loop3")
    reporter = ReportGenerator(memory)
    
    # Create valid dummy metrics
    from src.core.schemas import SessionMetrics
    metrics = SessionMetrics(
        session_id="test_session_123",
        start_time=time.time(),
        asana_name="Warrior II",
        stability_scores=[0.9, 0.95, 0.92],
        hold_duration_seconds=15.0
    )
    
    report = reporter.generate_report(metrics)
    print(f"✅ Report Generated ({len(report)} chars):")
    print(f"   Sample: {report[:50]}...")
    
    # 5. Robustness Check (Bad Inputs)
    print("\n[Test 5] Error Handling (Bad Asana Name)")
    # This should NOT crash the app, but return None or handle gracefully
    garbage = provider.get_asana("SuperCalifrajalistic Pose")
    if garbage is None:
        print("✅ Correctly handled garbage input (returned None via Mock).")
    else:
        # If real LLM was connected, it might hallucinate a pose! 
        # But for mock, it returns None.
        print(f"⚠️ Warning: System returned a definition for garbage input: {garbage.name}")

    print("\n=== Loop 3 Verification Complete ===")

if __name__ == "__main__":
    test_loop3_intelligence()
