"""Record one test video and add it to labels.csv.

Run: python src/record_test.py <condition> <name> [<name> ...]
  python src/record_test.py dim Ali
  python src/record_test.py group Ali Siti
  python src/record_test.py unknown Unknown

Everyone named must stay in view for the whole video.
"""

import csv
import sys
import time

import cv2

import config
from camera import Camera
from recognizer import FaceRecognizer

SECONDS = 10
VIDEO_FPS = 20
LABELS_FILE = config.TEST_SET_DIR / "labels.csv"
LABEL_COLUMNS = ["file", "names"]  # names are separated by ;
CONDITIONS = {
    "good_light": "Good light, frontal",
    "dim": "Dim light",
    "backlight": "Backlight",
    "side_angle": "Side angle",
    "group": "Multiple people",
    "unknown": "Unknown person",
}


def check_arguments(condition, names):
    """Stop with a clear message if the condition or a name is wrong."""
    if condition not in CONDITIONS or not names:
        sys.exit(f"{__doc__}\nConditions: {', '.join(CONDITIONS)}")
    registered = FaceRecognizer().names
    for name in names:
        if name not in registered and name != config.UNKNOWN_LABEL:
            sys.exit(f"{name} is not registered. Use: {', '.join([*registered, config.UNKNOWN_LABEL])}")


def next_file(condition):
    """Return the next free path. Files are numbered, so results contain no names."""
    folder = config.TEST_SET_DIR / condition
    folder.mkdir(parents=True, exist_ok=True)
    number = 1
    while (folder / f"{number:02}.mp4").exists():
        number += 1
    return folder / f"{number:02}.mp4"


def show(frame, text):
    """Show the frame with text on it. Return the key pressed."""
    view = frame.copy()  # the text must not be in the recording
    cv2.putText(view, text, (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 128, 84), 3, cv2.LINE_AA)
    cv2.imshow("Record test video", view)
    return cv2.waitKey(1) & 0xFF


def read(camera):
    frame = camera.read()
    if frame is None:
        sys.exit("The camera stopped. Nothing was added to labels.csv.")
    return frame


def wait_for_space(camera):
    """Return True when space is pressed, False for q."""
    while True:
        key = show(read(camera), "Space: record   Q: quit")
        if key in (ord(" "), ord("q")):
            return key == ord(" ")


def record(camera, path):
    """Record at a steady speed, even if the webcam slows down in dim light."""
    height, width = read(camera).shape[:2]
    video = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), VIDEO_FPS, (width, height))
    if not video.isOpened():
        sys.exit(f"Cannot write {path}")
    start = time.perf_counter()
    written = 0
    while written < SECONDS * VIDEO_FPS:
        frame = read(camera)
        elapsed = time.perf_counter() - start
        while written < min(elapsed, SECONDS) * VIDEO_FPS:
            video.write(frame)
            written += 1
        show(frame, f"Recording: {max(SECONDS - elapsed, 0):.0f} s left")
    video.release()


def add_label(path, names):
    is_new = not LABELS_FILE.exists()
    with LABELS_FILE.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if is_new:
            writer.writerow(LABEL_COLUMNS)
        writer.writerow([path.relative_to(config.TEST_SET_DIR).as_posix(), ";".join(names)])


def main():
    condition, names = "".join(sys.argv[1:2]), sys.argv[2:]
    check_arguments(condition, names)
    camera = Camera()
    if wait_for_space(camera):
        path = next_file(condition)
        record(camera, path)
        add_label(path, names)
        print(f"Saved {path} with: {', '.join(names)}")
    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
