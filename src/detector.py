"""Face detection: Haar Cascade (traditional) and YuNet (CNN).

Both detectors have the same interface so main.py and evaluate.py
can switch between them with one setting in config.py.

Owner: Member A
"""

import config


class HaarDetector:
    """Method 1: OpenCV Haar Cascade (Viola-Jones)."""

    name = "haar"

    def __init__(self):
        # TODO: load cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        raise NotImplementedError

    def detect(self, frame):
        """Return a list of face boxes as (x, y, w, h)."""
        # TODO: convert to grayscale, call detectMultiScale with config values
        raise NotImplementedError


class YuNetDetector:
    """Method 2: OpenCV YuNet CNN detector (cv2.FaceDetectorYN)."""

    name = "yunet"

    def __init__(self):
        # TODO: cv2.FaceDetectorYN.create(str(config.YUNET_MODEL), "", (w, h),
        #       config.YUNET_SCORE_THRESHOLD)
        raise NotImplementedError

    def detect(self, frame):
        """Return a list of face boxes as (x, y, w, h)."""
        # TODO: setInputSize to the frame size, run detect, keep first 4 values
        raise NotImplementedError


def create_detector(name=config.DETECTOR):
    """Return the detector named in config ("haar" or "yunet")."""
    if name == "haar":
        return HaarDetector()
    if name == "yunet":
        return YuNetDetector()
    raise ValueError(f"Unknown detector: {name}")
