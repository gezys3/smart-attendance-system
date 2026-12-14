"""Central settings for the Smart Attendance System.

Change values here instead of editing the other modules.
"""

from pathlib import Path

# --- Paths ---
ROOT_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = ROOT_DIR / "models"
STUDENTS_DIR = ROOT_DIR / "data" / "students"
TEST_SET_DIR = ROOT_DIR / "data" / "test_set"
ATTENDANCE_DIR = ROOT_DIR / "attendance"
RESULTS_DIR = ROOT_DIR / "results"

YUNET_MODEL = MODELS_DIR / "face_detection_yunet_2023mar.onnx"
SFACE_MODEL = MODELS_DIR / "face_recognition_sface_2021dec.onnx"
EMBEDDINGS_FILE = MODELS_DIR / "embeddings.pkl"

# --- Camera ---
CAMERA_INDEX = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480

# --- Detection ---
# "haar" or "yunet"
DETECTOR = "yunet"
YUNET_SCORE_THRESHOLD = 0.9
HAAR_SCALE_FACTOR = 1.1
HAAR_MIN_NEIGHBORS = 5
HAAR_MIN_SIZE = (60, 60)

# --- Recognition ---
FACE_SIZE = (112, 112)  # SFace input size
# Cosine similarity; OpenCV suggests 0.363 for SFace. Tune on our own data.
RECOGNITION_THRESHOLD = 0.363
UNKNOWN_LABEL = "Unknown"

# --- Attendance ---
CSV_COLUMNS = ["Student Name", "Date", "Time of Detection"]
DATE_FORMAT = "%Y-%m-%d"
TIME_FORMAT = "%H:%M:%S"
# Recognise the same person in this many frames in a row before logging
STABLE_FRAMES = 5

# --- Display ---
COLOR_KNOWN = (0, 255, 0)  # green (BGR)
COLOR_UNKNOWN = (0, 0, 255)  # red (BGR)
QUIT_KEY = "q"
