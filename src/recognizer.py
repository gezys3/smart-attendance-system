"""Face recognition with OpenCV SFace.

The same recognizer is used for both detectors so the comparison is fair.

Owner: Member B
"""

import pickle

import cv2
import numpy as np

import config
from model_files import get_model


class FaceRecognizer:
    """Turns a face into an embedding and finds the closest registered student."""

    def __init__(self, load_embeddings=True):
        self.model = cv2.FaceRecognizerSF.create(get_model(config.SFACE_MODEL), "")
        self.students = {}  # {name: embedding}
        if load_embeddings and config.EMBEDDINGS_FILE.exists():
            self.students = pickle.loads(config.EMBEDDINGS_FILE.read_bytes())

    @property
    def names(self):
        return sorted(self.students)

    def save(self):
        config.EMBEDDINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
        config.EMBEDDINGS_FILE.write_bytes(pickle.dumps(self.students))

    def crop_face(self, frame, face, align=True):
        """Return the face as a 112x112 image, straightened if landmarks exist."""
        if align and face.landmarks is not None:
            return self.model.alignCrop(frame, face.landmarks)

        x, y, w, h = face.box
        side = round(config.CROP_SCALE * max(w, h))
        center = (x + w / 2, y + h / 2 - config.CROP_SHIFT_UP * h)
        square = cv2.getRectSubPix(frame, (side, side), center)
        return cv2.resize(square, config.FACE_SIZE, interpolation=cv2.INTER_AREA)

    def get_embedding(self, face_img):
        """Return the SFace embedding (128 numbers, length 1)."""
        embedding = self.model.feature(face_img).flatten()
        return embedding / np.linalg.norm(embedding)

    def identify(self, face_img):
        """Return (name, score) for the best match, or (UNKNOWN_LABEL, score)."""
        return self.best_match(self.scores(face_img))

    def scores(self, face_img):
        """Return {name: similarity} for every registered student."""
        if not self.students:
            return {}
        # Both sides have length 1, so the dot product is the cosine similarity
        face = self.get_embedding(face_img)
        return {name: float(face @ known) for name, known in self.students.items()}

    def best_match(self, scores):
        """Return (name, score) for the highest score, or (UNKNOWN_LABEL, score)."""
        if not scores:
            return config.UNKNOWN_LABEL, 0.0
        best = max(scores, key=scores.get)
        if scores[best] < config.RECOGNITION_THRESHOLD:
            return config.UNKNOWN_LABEL, scores[best]
        return best, scores[best]
