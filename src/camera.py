"""Webcam access.

Owner: Member A
"""

import config


class Camera:
    """Opens the webcam and returns frames."""

    def __init__(self, index=config.CAMERA_INDEX):
        # TODO: open cv2.VideoCapture(index), set width/height from config,
        #       raise a clear error if the camera cannot be opened
        raise NotImplementedError

    def read(self):
        """Return the next frame (BGR image), or None if reading fails."""
        # TODO
        raise NotImplementedError

    def release(self):
        """Close the webcam."""
        # TODO
        raise NotImplementedError
