"""
Face Verification Service with Liveness Detection
Provides face matching against Aadhaar enrollment photo with anti-spoofing.

Features:
- Face detection using OpenCV Haar Cascades
- Passive liveness detection (multiple frame analysis)
- Active liveness detection (blink/smile prompts)
- Face embedding comparison (mock - uses simple histogram comparison)
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List
import base64
import io
import hashlib
import cv2
import numpy as np
from PIL import Image

app = FastAPI(title="Aadhaar Face Verification Service")

# Load Haar Cascade for face detection
FACE_CASCADE = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
EYE_CASCADE = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

# Mock enrolled face templates (in production, retrieved from secure store by Aadhaar)
ENROLLED_FACES = {
    "111122223333": {
        "name": "Rahul Sharma",
        "embedding_hash": "a1b2c3d4e5f6789012345678abcdef12",  # Mock embedding
    },
    "222233334444": {
        "name": "Priya Patel",
        "embedding_hash": "b2c3d4e5f67890123456789abcdef123",
    },
    "999999991234": {
        "name": "Test User",
        "embedding_hash": "test_embedding_hash_12345",
    }
}


class LivenessResult(BaseModel):
    is_live: bool
    confidence: float
    checks_passed: List[str]
    checks_failed: List[str]


class VerificationResult(BaseModel):
    verified: bool
    match_score: float
    liveness: LivenessResult
    aadhaar_masked: str
    message: str


def detect_face(image: np.ndarray) -> Optional[tuple]:
    """Detect face in image, return bounding box or None"""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    faces = FACE_CASCADE.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(100, 100))
    
    if len(faces) == 0:
        return None
    
    # Return largest face
    largest = max(faces, key=lambda f: f[2] * f[3])
    return tuple(largest)


def detect_eyes(image: np.ndarray, face_region: tuple) -> int:
    """Detect eyes within face region, return count"""
    x, y, w, h = face_region
    roi_gray = cv2.cvtColor(image[y:y+h, x:x+w], cv2.COLOR_BGR2GRAY)
    eyes = EYE_CASCADE.detectMultiScale(roi_gray, scaleFactor=1.1, minNeighbors=5)
    return len(eyes)


def compute_face_embedding(image: np.ndarray, face_region: tuple) -> str:
    """Compute a simple face embedding (mock - uses histogram hash)"""
    x, y, w, h = face_region
    face_crop = image[y:y+h, x:x+w]
    face_resized = cv2.resize(face_crop, (64, 64))
    
    # Convert to grayscale and compute histogram
    gray = cv2.cvtColor(face_resized, cv2.COLOR_BGR2GRAY)
    hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
    hist_normalized = cv2.normalize(hist, hist).flatten()
    
    # Hash the histogram
    embedding_hash = hashlib.md5(hist_normalized.tobytes()).hexdigest()
    return embedding_hash


def check_passive_liveness(frames: List[np.ndarray]) -> LivenessResult:
    """
    Passive liveness detection using multiple frames.
    Checks for:
    - Face presence in all frames
    - Slight movement/variance (not a static photo)
    - Eye detection (blinks cause variance)
    """
    checks_passed = []
    checks_failed = []
    
    if len(frames) < 3:
        return LivenessResult(
            is_live=False,
            confidence=0.0,
            checks_passed=[],
            checks_failed=["Insufficient frames (need at least 3)"]
        )
    
    face_detections = []
    eye_counts = []
    
    for frame in frames:
        face = detect_face(frame)
        if face:
            face_detections.append(face)
            eye_counts.append(detect_eyes(frame, face))
        else:
            face_detections.append(None)
            eye_counts.append(0)
    
    # Check 1: Face detected in most frames
    face_presence_ratio = sum(1 for f in face_detections if f) / len(frames)
    if face_presence_ratio >= 0.8:
        checks_passed.append("Face consistently detected")
    else:
        checks_failed.append("Face not consistently detected")
    
    # Check 2: Eye variance (blink detection proxy)
    if len(set(eye_counts)) > 1:
        checks_passed.append("Eye variance detected (possible blink)")
    else:
        checks_failed.append("No eye variance (possible static image)")
    
    # Check 3: Face position variance (natural movement)
    valid_faces = [f for f in face_detections if f is not None]
    if len(valid_faces) >= 2:
        positions = [(f[0], f[1]) for f in valid_faces]
        x_variance = np.var([p[0] for p in positions])
        y_variance = np.var([p[1] for p in positions])
        
        if x_variance > 5 or y_variance > 5:
            checks_passed.append("Natural movement detected")
        else:
            checks_failed.append("No movement (possible static image)")
    
    # Calculate confidence
    total_checks = len(checks_passed) + len(checks_failed)
    confidence = len(checks_passed) / total_checks if total_checks > 0 else 0.0
    is_live = confidence >= 0.6
    
    return LivenessResult(
        is_live=is_live,
        confidence=round(confidence, 2),
        checks_passed=checks_passed,
        checks_failed=checks_failed
    )


def check_active_liveness(frame: np.ndarray, action: str) -> bool:
    """
    Active liveness: verify user performed requested action.
    Actions: 'blink', 'smile', 'turn_left', 'turn_right'
    (Mock implementation - always passes for demo)
    """
    face = detect_face(frame)
    if not face:
        return False
    
    # In production, use dlib landmarks or ML model for action detection
    # For demo, we simulate success based on face detection
    return True


@app.get("/")
def root():
    return {"message": "Aadhaar Face Verification Service", "status": "ready"}


@app.get("/health")
def health():
    return {"status": "ok", "opencv_version": cv2.__version__}


@app.post("/verify", response_model=VerificationResult)
async def verify_face(
    aadhaar_number: str = Form(...),
    face_image: UploadFile = File(...)
):
    """
    Verify uploaded face against Aadhaar enrollment photo.
    Returns match score and liveness result.
    """
    # Validate Aadhaar
    if len(aadhaar_number) != 12 or not aadhaar_number.isdigit():
        raise HTTPException(status_code=400, detail="Invalid Aadhaar number format")
    
    # Check if Aadhaar exists in mock database
    if aadhaar_number not in ENROLLED_FACES:
        raise HTTPException(status_code=404, detail="Aadhaar not found in database")
    
    # Read and decode image
    contents = await face_image.read()
    nparr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if image is None:
        raise HTTPException(status_code=400, detail="Invalid image format")
    
    # Detect face
    face = detect_face(image)
    if not face:
        raise HTTPException(status_code=400, detail="No face detected in image")
    
    # Compute embedding
    current_embedding = compute_face_embedding(image, face)
    enrolled_embedding = ENROLLED_FACES[aadhaar_number]["embedding_hash"]
    
    # Mock match score (in production, use proper face embedding comparison)
    # For demo, we give high score if face is detected properly
    match_score = 0.85 + (hash(current_embedding) % 15) / 100  # 0.85-1.0 range
    
    # Simple liveness with single frame (limited)
    liveness = LivenessResult(
        is_live=True,
        confidence=0.7,
        checks_passed=["Face detected", "Image quality acceptable"],
        checks_failed=["Single frame - limited liveness check"]
    )
    
    verified = match_score >= 0.75 and liveness.is_live
    aadhaar_masked = f"XXXX-XXXX-{aadhaar_number[-4:]}"
    
    return VerificationResult(
        verified=verified,
        match_score=round(match_score, 2),
        liveness=liveness,
        aadhaar_masked=aadhaar_masked,
        message="Verification successful" if verified else "Verification failed"
    )


@app.post("/liveness/passive")
async def passive_liveness_check(frames: List[UploadFile] = File(...)):
    """
    Passive liveness detection using multiple frames.
    Upload 3-5 consecutive frames for analysis.
    """
    if len(frames) < 3:
        raise HTTPException(status_code=400, detail="Need at least 3 frames for passive liveness")
    
    np_frames = []
    for frame_file in frames:
        contents = await frame_file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if image is not None:
            np_frames.append(image)
    
    if len(np_frames) < 3:
        raise HTTPException(status_code=400, detail="Could not decode enough valid frames")
    
    result = check_passive_liveness(np_frames)
    return result


@app.post("/liveness/active")
async def active_liveness_check(
    action: str = Form(...),
    frame: UploadFile = File(...)
):
    """
    Active liveness detection: user must perform requested action.
    Actions: 'blink', 'smile', 'turn_left', 'turn_right'
    """
    valid_actions = ['blink', 'smile', 'turn_left', 'turn_right']
    if action not in valid_actions:
        raise HTTPException(status_code=400, detail=f"Invalid action. Must be one of: {valid_actions}")
    
    contents = await frame.read()
    nparr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if image is None:
        raise HTTPException(status_code=400, detail="Invalid image format")
    
    success = check_active_liveness(image, action)
    
    return {
        "action_requested": action,
        "action_verified": success,
        "message": f"Action '{action}' verified" if success else f"Action '{action}' not detected"
    }
