"""Central settings for the Smart Attendance System.

Change values here instead of editing the other modules.
"""

import sys
from pathlib import Path

# --- Paths ---
# In the .exe, data sits next to the file; models and fonts are packed inside
IS_EXE = getattr(sys, "frozen", False)
ROOT_DIR = Path(sys.executable if IS_EXE else __file__).resolve().parent
if not IS_EXE:
    ROOT_DIR = ROOT_DIR.parent
BUNDLE_DIR = Path(getattr(sys, "_MEIPASS", ROOT_DIR))

MODELS_DIR = BUNDLE_DIR / "models"
ASSETS_DIR = BUNDLE_DIR / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
ICON_FILE = ASSETS_DIR / "icon.ico"
STUDENTS_DIR = ROOT_DIR / "data" / "students"
TEST_SET_DIR = ROOT_DIR / "data" / "test_set"
ATTENDANCE_DIR = ROOT_DIR / "attendance"
RESULTS_DIR = ROOT_DIR / "results"

YUNET_MODEL = MODELS_DIR / "face_detection_yunet_2023mar.onnx"
SFACE_MODEL = MODELS_DIR / "face_recognition_sface_2021dec.onnx"
COMPARISON_FILE = RESULTS_DIR / "comparison.csv"
EMBEDDINGS_FILE = ROOT_DIR / "models" / "embeddings.pkl"

# --- Camera ---
CAMERA_INDEX = 0  # or a path to a video file
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720

# --- Detection ---
# "haar" or "yunet"
DETECTOR = "yunet"
DETECT_SIZE = 640  # frames are shrunk to this before detection
YUNET_SCORE_THRESHOLD = 0.7
HAAR_SCALE_FACTOR = 1.1
HAAR_MIN_NEIGHBORS = 5
HAAR_MIN_SIZE = (60, 60)

# --- Recognition ---
FACE_SIZE = (112, 112)  # SFace input size
# Square crop around the box, used when there are no landmarks
CROP_SCALE = 1.15
CROP_SHIFT_UP = 0.05
# Cosine similarity. OpenCV suggests 0.363, but that lets strangers in.
RECOGNITION_THRESHOLD = 0.50
UNKNOWN_LABEL = "Unknown"

# --- Attendance ---
CSV_COLUMNS = ["Student Name", "Date", "Time of Detection"]
DATE_FORMAT = "%Y-%m-%d"
TIME_FORMAT = "%H:%M:%S"
# Recognise the same person in this many frames in a row before logging
STABLE_FRAMES = 5

# --- Live comparison of Haar and YuNet ---
COMPARE_FRAMES = 30  # frames measured for each student
COMPARE_EVERY = 3  # use every 3rd frame, so the video stays smooth

# --- Display ---
WINDOW_TITLE = "Smart Attendance"
# The interface uses only these three colours (RGB)
COLOR_INK = (22, 32, 28)
COLOR_PAPER = (255, 255, 255)
COLOR_MARK = (0, 128, 84)  # recognised
