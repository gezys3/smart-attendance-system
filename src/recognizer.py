"""Face recognition with OpenCV SFace.

The same recognizer is used for both detectors so the comparison is fair.

Owner: Member B
"""

import config


class FaceRecognizer:
    """Turns a face into an embedding and finds the closest registered student."""

    def __init__(self, load_embeddings=True):
        # TODO: cv2.FaceRecognizerSF.create(str(config.SFACE_MODEL), "")
        # TODO: if load_embeddings, load {name: embedding} from config.EMBEDDINGS_FILE
        raise NotImplementedError

    def crop_face(self, frame, box):
        """Crop the box from the frame and resize to config.FACE_SIZE."""
        # TODO: keep the box inside the frame before cropping
        raise NotImplementedError

    def get_embedding(self, face_img):
        """Return the SFace embedding for a 112x112 face image."""
        # TODO: self.model.feature(face_img)
        raise NotImplementedError

    def identify(self, face_img):
        """Return (name, score) for the best match, or (UNKNOWN_LABEL, score)."""
        # TODO: compare with every registered embedding using
        #       self.model.match(..., cv2.FaceRecognizerSF_FR_COSINE)
        #       and apply config.RECOGNITION_THRESHOLD
        raise NotImplementedError
