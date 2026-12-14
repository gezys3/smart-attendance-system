"""Register students from photos.

Expects photos in data/students/<Student Name>/*.jpg
Saves one average embedding per student to config.EMBEDDINGS_FILE.

Run: python src/register.py

Owner: Member B
"""

import config
from detector import create_detector
from recognizer import FaceRecognizer


def register_students():
    detector = create_detector()
    recognizer = FaceRecognizer(load_embeddings=False)

    # TODO: for each folder in config.STUDENTS_DIR:
    #   - read each photo
    #   - detect the face (skip photos with zero or several faces, print a warning)
    #   - crop, get embedding
    #   - average the embeddings for that student
    # TODO: save {name: embedding} to config.EMBEDDINGS_FILE with pickle
    # TODO: print how many photos were used per student
    raise NotImplementedError


if __name__ == "__main__":
    register_students()
