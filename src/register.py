"""Register students from photos.

Expects photos in data/students/<Student Name>/*.jpg
Saves one average embedding per student to config.EMBEDDINGS_FILE.

Run: python src/register.py
The app's Register mode does the same with webcam photos.

Owner: Member B
"""

import shutil

import cv2
import numpy as np

import config
from detector import create_detector
from recognizer import FaceRecognizer

PHOTO_TYPES = {".jpg", ".jpeg", ".png"}
POSES = [
    "Look straight ahead",
    "Turn slightly left",
    "Turn slightly right",
    "Lift your chin a little",
    "Lower your chin a little",
    "Smile",
    "Move closer",
    "Move further back",
]


def check_name(name):
    """Return what is wrong with a name, or an empty string."""
    if not name:
        return "Type a name first."
    if name.casefold() == config.UNKNOWN_LABEL.casefold():
        return "This name is used for strangers. Choose another one."
    # The name becomes a folder name
    if any(c in '<>:"/\\|?*' for c in name) or name.endswith("."):
        return 'Leave out these characters: < > : " / \\ | ? * and a full stop at the end.'
    return ""


def save_student(name, photos, embeddings, recognizer):
    """Save webcam photos and add the student to the recognizer."""
    folder = config.STUDENTS_DIR / name
    folder.mkdir(parents=True, exist_ok=True)
    for i, photo in enumerate(photos, start=1):
        write_photo(folder / f"webcam_{i}.jpg", photo)
    recognizer.students[name] = average_embedding(embeddings)
    recognizer.save()


def remove_student(name, recognizer):
    """Delete the student's photos and embedding."""
    folder = config.STUDENTS_DIR / name
    if folder.exists():
        shutil.rmtree(folder)
    del recognizer.students[name]
    recognizer.save()


def average_embedding(embeddings):
    average = np.mean(embeddings, axis=0)
    return average / np.linalg.norm(average)


def write_photo(path, image):
    path.write_bytes(cv2.imencode(".jpg", image)[1].tobytes())


def read_photo(path):
    """Return the image, or None. cv2.imread fails on non-English paths."""
    return cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR)


def embed_photos(folder, detector, recognizer):
    """Return one embedding for each usable photo in the folder."""
    embeddings = []
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() not in PHOTO_TYPES:
            print(f"  skipped {path.name}: not a JPG or PNG")
            continue
        photo = read_photo(path)
        faces = [] if photo is None else detector.detect(photo)
        if len(faces) != 1:
            print(f"  skipped {path.name}: {len(faces)} faces found, need exactly 1")
            continue
        embeddings.append(recognizer.get_embedding(recognizer.crop_face(photo, faces[0])))
    return embeddings


def register_students():
    detector = create_detector()
    recognizer = FaceRecognizer(load_embeddings=False)

    for folder in sorted(p for p in config.STUDENTS_DIR.iterdir() if p.is_dir()):
        embeddings = embed_photos(folder, detector, recognizer)
        print(f"{folder.name}: {len(embeddings)} photos used")
        if embeddings:
            recognizer.students[folder.name] = average_embedding(embeddings)

    if not recognizer.students:
        print(f"No usable photos in {config.STUDENTS_DIR}")
        return
    recognizer.save()
    print(f"Registered {len(recognizer.students)} students")


if __name__ == "__main__":
    register_students()
