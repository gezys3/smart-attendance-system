"""Face detection: Haar Cascade (traditional) and YuNet (CNN).

Both detectors have the same interface so main.py and evaluate.py
can switch between them with one setting in config.py.

Owner: Member A
"""

from typing import NamedTuple

import cv2
import numpy as np

import config
from model_files import get_model


class Face(NamedTuple):
    """One detected face."""

    box: tuple  # (x, y, w, h) in pixels
    landmarks: np.ndarray | None = None  # raw YuNet row, None for Haar


def shrink(frame):
    """Return a copy that fits config.DETECT_SIZE, and the scale used."""
    scale = min(1.0, config.DETECT_SIZE / max(frame.shape[:2]))
    if scale == 1.0:
        return frame, scale
    return cv2.resize(frame, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA), scale


class HaarDetector:
    """Method 1: OpenCV Haar Cascade (Viola-Jones)."""

    name = "haar"

    def __init__(self):
        self.model = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )

    def detect(self, frame):
        """Return a list of Face, box only."""
        small, scale = shrink(frame)
        boxes = self.model.detectMultiScale(
            cv2.cvtColor(small, cv2.COLOR_BGR2GRAY),
            scaleFactor=config.HAAR_SCALE_FACTOR,
            minNeighbors=config.HAAR_MIN_NEIGHBORS,
            minSize=config.HAAR_MIN_SIZE,
        )
        return [Face(tuple(int(v / scale) for v in box)) for box in boxes]


class YuNetDetector:
    """Method 2: OpenCV YuNet CNN detector (cv2.FaceDetectorYN)."""

    name = "yunet"

    def __init__(self):
        self.model = cv2.FaceDetectorYN.create(
            get_model(config.YUNET_MODEL), "", (0, 0), config.YUNET_SCORE_THRESHOLD
        )

    def detect(self, frame):
        """Return a list of Face, box and landmarks."""
        small, scale = shrink(frame)
        height, width = small.shape[:2]
        self.model.setInputSize((width, height))
        _, rows = self.model.detect(small)
        if rows is None:
            return []

        rows[:, :14] /= scale  # box and landmarks back to full-size pixels
        return [Face(tuple(int(v) for v in row[:4]), row) for row in rows]


def create_detector(name=config.DETECTOR):
    """Return the detector named in config ("haar" or "yunet")."""
    if name == "haar":
        return HaarDetector()
    if name == "yunet":
        return YuNetDetector()
    raise ValueError(f"Unknown detector: {name}")
