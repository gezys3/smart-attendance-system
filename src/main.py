"""Live attendance app.

Run: python src/main.py
Press Q to quit.

Owner: Member C
"""

import config
from attendance_logger import AttendanceLogger
from camera import Camera
from detector import create_detector
from recognizer import FaceRecognizer


def run():
    camera = Camera()
    detector = create_detector()
    recognizer = FaceRecognizer()
    logger = AttendanceLogger()

    # TODO: main loop
    #   1. frame = camera.read()
    #   2. boxes = detector.detect(frame)
    #   3. for each box: crop -> recognizer.identify -> (name, score)
    #   4. draw box (COLOR_KNOWN / COLOR_UNKNOWN) and "name score" label
    #   5. count consecutive frames per name; when it reaches
    #      config.STABLE_FRAMES, call logger.mark(name)
    #   6. draw FPS in the corner, show the window
    #   7. stop when config.QUIT_KEY is pressed
    # TODO: release camera, close windows, print logger.summary()
    raise NotImplementedError


if __name__ == "__main__":
    run()
