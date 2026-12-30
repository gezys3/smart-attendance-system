"""Downloads the model files the first time they are needed."""

from urllib.request import urlretrieve

import config

ZOO = "https://github.com/opencv/opencv_zoo/raw/main/models"
URLS = {
    config.YUNET_MODEL: f"{ZOO}/face_detection_yunet/{config.YUNET_MODEL.name}",
    config.SFACE_MODEL: f"{ZOO}/face_recognition_sface/{config.SFACE_MODEL.name}",
}


def get_model(path):
    """Return the model path as text, downloading the file if it is missing."""
    if not path.exists():
        print(f"Downloading {path.name} ...")
        partial = path.with_name(f"partial_{path.name}")
        urlretrieve(URLS[path], partial)
        partial.rename(path)
    return str(path)
