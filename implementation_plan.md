# Implementation Plan: AI Yoga Coach (Multi-Loop Architecture)

## Goal Description
Build a real-time, privacy-focused AI Yoga Coach that provides instant corrective feedback, learns new poses dynamically, and tracks long-term progress. The system uses a **Multi-Loop Architecture** to separate high-speed deterministic feedback (Loop 1) from slower, intelligent analysis and authoring (Loop 3).

## User Review Required
> [!IMPORTANT]
> **LLM Usage**: LLMs are strictly excluded from the real-time feedback loop. They are only used for asynchronous tasks (unknown asana generation, reporting, feedback template refinement).
> **Privacy**: API keys for LLMs must be configurable via environment variables.
> **Safety**: A "Stabilization Window" (5s) acts as a safety buffer before feedback begins.

## Architecture Overview
The system runs as three independent, communicating loops:

| Loop | Name | Frequency | Responsibility |
| :--- | :--- | :--- | :--- |
| **1** | **Reflex (Real-Time)** | < 50ms | Pose detection, geometry errors, immediate feedback, safety checks. |
| **2** | **State (Monitor)** | 1-5s | Aggregates metrics (stability, fatigue), captures snapshots, manages buffers. |
| **3** | **Authoring (Async)** | On-Demand | Integration with LLMs for unknown poses, session reports, and long-term memory (RAG). |

---

## Proposed Changes

### 1. Data Structures & Shared State
**Location:** `src/core/`

#### [NEW] `schemas.py`
- **`PoseFrame`**: Normalized MediaPipe landmarks + timestamp.
- **`AsanaDef`**: Structure for ideal pose angles and logic (from DB/LLM).
- **`FeedbackEvent`**: Log of a correction given to the user.
- **`SessionMetrics`**: Aggregated stats (stability score, hold durations, fall events).

#### [NEW] `config_store.py`
- Thread-safe singleton to hold the current `AsanaDef` and `FeedbackTemplates`.
- Allows Loop 3 to "hot-swap" instructions without pausing Loop 1.

### 2. Loop 1: Reflex Engine (The "Body")
**Location:** `src/loop1_reflex/`

#### [NEW] `input_stream.py` & `pose_wrapper.py`
- standard OpenCV capture with `mediapipe.solutions.pose`.
- **Optimization**: Run segmentation only when needed likely not needed for pure pose checking, stick to landmarks for speed.

#### [NEW] `geometry_engine.py`
- Pure math functions to calculate angles (e.g., knee flexion, hip extension).
- Comparison logic: `abs(current_angle - ideal_angle) > threshold`.
- **Determinism**: No ML/probabilistic logic here. Simple "if-then" rules.

#### [NEW] `safety_monitor.py`
- **Velocity Check**: If keypoints move faster than `MAX_VELOCITY`, trigger "Sudden Movement" alert.
- **Fall Detection**: If bounding box center matches floor level or rapid y-axis drop.
- Action: Immediately stop feedback, show "Are you okay?".

#### [NEW] `feedback_manager.py`
- Priority Queue for errors (e.g., "Knee Safety" > "Arm Alignment").
- **Cooldowns**: Prevent spamming the same correction (e.g., wait 3s before repeating).

### 3. Loop 2: Behavioral State (The "Conscience")
**Location:** `src/loop2_state/`

#### [NEW] `session_monitor.py`
- **Stabilization Window**: Tracks pose hold time. Only enables Feedback Manager after 5s of stability.
- **Stability Score**: `1.0 - (std_dev(joint_angles) * scaling_factor)`.

#### [NEW] `snapshot_capture.py`
- Buffer the last 30 frames.
- **Triggers**:
    - `MAX_ERROR`: Frame where angle deviation was highest.
    - `PERFECT_POSE`: Frame where valid for > 5s with high stability.
    - `FALL_EVENT`: Frame triggering safety monitor.
- Saves images to `data/sessions/{id}/snapshots/`.

### 4. Loop 3: Authoring & Memory (The "Brain")
**Location:** `src/loop3_author/`

#### [NEW] `asana_provider.py`
- **Strategy**:
    1. Check Local SQLite (`data/asanas.db`).
    2. If missing -> Call LLM (OpenAI/Gemini).
    3. LLM returns `IdealPoseJSON`.
    4. UI prompts user: "Is this Warrior II?" (Show diagram/text).
    5. Save to DB.

#### [NEW] `memory_store.py`
- **RAG Implementation**:
    - Use `ChromaDB` (or simple usage of `numpy` for cosine sim if lightweight).
    - Store: `SessionSummary` embeddings.
    - Retrieve: "User struggled with balance in last 3 sessions".

#### [NEW] `report_generator.py`
- At session end:
    1. Collect `SessionMetrics`, `Snapshots`, and `FeedbackEvents`.
    2. Query Memory for context.
    3. Generate Prompt: "User did X. History says Y. Write encouraging summary."
    4. Output: Markdown report + saved to `data/sessions/{id}/report.md`.

### 5. Application Wiring & UI
**Location:** `src/`

#### [NEW] `main.py`
- `multiprocessing` implementation:
    - **Proc 1**: Loop 1 (Camera, Pose, UI Render) - Priority High.
    - **Proc 2**: Loop 2 & 3 (DB, LLM, File I/O) - Priority Normal.
- Shared Memory: `multiprocessing.Queue` or `Manager` for cross-process communication.

---

## Verification Plan

### Automated Tests
1. **Geometry Tests**: Unit tests for angle calculation vectors (e.g., verify 90-degree knee).
2. **Buffer Logic**: Test circular buffer overwrites and stat aggregation.
3. **Safety Triggers**: Simulate rapid coordinate changes to verify "Fall Detected" acts within 1 frame.
4. **LLM Fallback**: Mock the LLM API to verify the system handles timeouts/errors gracefully (uses default templates).

### Manual Verification
1. **Latency Test**:
    - Wave hand -> Measure delay on screen skeleton.
    - Criteria: Feels instantaneous (< 50ms).
2. **"Unknown Asana" Workflow**:
    - Ask for "Tree Pose" (assume not in DB).
    - Verify LLM call triggers.
    - Verify User Confirmation UI appears.
    - Verify it saves and starts coaching.
3. **Stabilization Test**:
    - Enter pose. Count to 5. Verify NO feedback before 5s.
4. **Report Generation**:
    - Complete a 30s session.
    - Check `data/sessions/latest/report.md` for quality and personalization (referencing past errors if simple RAG mock is used).
