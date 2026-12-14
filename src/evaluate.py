"""Algorithm comparison: Haar vs YuNet on the fixed test set.

Uses the same FaceRecognizer for both detectors and the same
crop-and-resize step, so only the detector changes.

Expects:
  data/test_set/<condition>/<file>.mp4
  data/test_set/labels.csv   (file, true names in frame)

Run: python src/evaluate.py

Owner: Member D
"""

import config
from detector import HaarDetector, YuNetDetector
from recognizer import FaceRecognizer


def evaluate(detector, recognizer, labels):
    """Run one detector over the test set and return its metrics per condition."""
    # TODO: sample 1 frame per second from each video
    # TODO: count detected faces, missed faces (FN), false boxes (FP)
    # TODO: count correct names among detected faces
    # TODO: measure average FPS over the full videos
    raise NotImplementedError


def save_results(results):
    """Save Table 1 and Table 2 as CSV and charts as PNG in config.RESULTS_DIR."""
    # TODO: pandas DataFrame -> CSV
    # TODO: matplotlib grouped bar chart (detection rate per condition), FPS bar chart
    raise NotImplementedError


def main():
    recognizer = FaceRecognizer()
    # TODO: load config.TEST_SET_DIR / "labels.csv"
    labels = None
    results = {}
    for detector in (HaarDetector(), YuNetDetector()):
        results[detector.name] = evaluate(detector, recognizer, labels)
    save_results(results)


if __name__ == "__main__":
    main()
