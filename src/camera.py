"""Webcam access.

Owner: Member A
"""

import sys

import cv2

import config


class Camera:
    """Opens the webcam and returns frames."""

    def __init__(self, index=config.CAMERA_INDEX):
        # DirectShow opens much faster than the default backend on Windows
        use_dshow = sys.platform == "win32" and isinstance(index, int)
        self.capture = cv2.VideoCapture(index, cv2.CAP_DSHOW if use_dshow else cv2.CAP_ANY)
        if not self.capture.isOpened():
            raise RuntimeError(f"Cannot open camera {index}. Is another app using it?")

        # Without MJPG many webcams drop to 10 FPS at 720p
        self.capture.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
        self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)

    def read(self):
        """Return the next frame (BGR image), or None if reading fails."""
        ok, frame = self.capture.read()
        return frame if ok else None

    def release(self):
        """Close the webcam."""
        self.capture.release()
