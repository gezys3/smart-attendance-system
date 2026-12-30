"""Live comparison of Haar and YuNet, saved with one block per student.

While Scan is open, both detectors look at the same frames. After
config.COMPARE_FRAMES frames of a student, that student's block in
config.COMPARISON_FILE is added, or updated if it is already there.
This is separate from attendance: it never touches the attendance files.

A frame counts for a student when at least one method recognises them, so
frames where both methods fail are not included. Use evaluate.py for results
on a labelled test set.
"""

import time
from datetime import datetime
from typing import NamedTuple

import numpy as np

import config
from comparison_report import METHODS, make_rows, update
from detector import HaarDetector, YuNetDetector


class Sighting(NamedTuple):
    """One face found by one method."""

    box: tuple
    name: str
    scores: dict  # {student: similarity}


def overlap(a, b):
    """Return how much two boxes overlap, from 0 to 1."""
    width = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    height = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    if width <= 0 or height <= 0:
        return 0.0
    shared = width * height
    return shared / (a[2] * a[3] + b[2] * b[3] - shared)


class Tally:
    """Counts for one student."""

    def __init__(self):
        self.frames = 0
        self.recognised = dict.fromkeys(METHODS, 0)
        self.scores = {method: [] for method in METHODS}  # one for each frame with the face found
        self.times = {method: [] for method in METHODS}

    def rows(self, name):
        """Return the finished CSV rows."""
        def both(value):
            return tuple(value(method) for method in METHODS)

        values = {
            "Face detected (%)": both(lambda m: 100 * len(self.scores[m]) / self.frames),
            "Name correct (%)": both(lambda m: 100 * self.recognised[m] / self.frames),
            "Similarity (0-1)": both(lambda m: np.mean(self.scores[m]) if self.scores[m] else None),
            "Detection time (ms)": both(lambda m: np.mean(self.times[m])),
        }
        now = datetime.now().strftime(f"{config.DATE_FORMAT} {config.TIME_FORMAT}")
        return make_rows(name, values, self.frames, now)


class ComparisonLogger:
    """Measures each student once per app session and updates their block."""

    def __init__(self, recognizer):
        self.recognizer = recognizer
        self.detectors = {"Haar": HaarDetector(), "YuNet": YuNetDetector()}
        for detector in self.detectors.values():  # the first call is slow, so do not time it
            detector.detect(np.zeros((config.FRAME_HEIGHT, config.FRAME_WIDTH, 3), np.uint8))
        self.tallies = {}
        self.unsaved = {}  # {name: finished rows}
        self.saved = set()
        self.save_failed = False
        self.frame_number = 0

    def on_frame(self, frame):
        """Measure both methods on every few frames, so the video stays smooth."""
        self.save()
        self.frame_number += 1
        done = self.saved | set(self.unsaved)
        if self.frame_number % config.COMPARE_EVERY or done.issuperset(self.recognizer.names):
            return

        sightings, times = {}, {}
        for method, detector in self.detectors.items():
            start = time.perf_counter()
            faces = detector.detect(frame)
            times[method] = 1000 * (time.perf_counter() - start)
            sightings[method] = [self.look(frame, face) for face in faces]

        names = {s.name for found in sightings.values() for s in found}
        for name in names - done - {config.UNKNOWN_LABEL}:
            self.add(name, sightings, times)

    def look(self, frame, face):
        # align=False: Haar has no landmarks, so neither method may use them (README 8.2)
        scores = self.recognizer.scores(self.recognizer.crop_face(frame, face, align=False))
        return Sighting(face.box, self.recognizer.best_match(scores)[0], scores)

    def add(self, name, sightings, times):
        """Count one frame for a student."""
        tally = self.tallies.setdefault(name, Tally())
        tally.frames += 1
        named = [s for found in sightings.values() for s in found if s.name == name]
        place = max(named, key=lambda s: s.scores[name]).box
        for method, found in sightings.items():
            tally.times[method].append(times[method])
            same_face = max(found, key=lambda s: overlap(s.box, place), default=None)
            if same_face and overlap(same_face.box, place) > 0.3:
                tally.scores[method].append(same_face.scores[name])
                tally.recognised[method] += same_face.name == name
        if tally.frames >= config.COMPARE_FRAMES:
            self.unsaved[name] = self.tallies.pop(name).rows(name)

    def save(self):
        """Write finished rows. If the file cannot be used, the next frame tries again."""
        if not self.unsaved:
            return
        try:
            update(config.COMPARISON_FILE, [row for rows in self.unsaved.values() for row in rows])
        except (OSError, ValueError):
            self.save_failed = True
            return
        self.saved |= set(self.unsaved)
        self.unsaved = {}
        self.save_failed = False

    def status(self):
        """Return one line for the screen."""
        if self.save_failed:
            return "Cannot save comparison. Close the comparison files."
        if self.tallies:
            name, tally = max(self.tallies.items(), key=lambda item: item[1].frames)
            return f"Comparing {name}: {100 * tally.frames // config.COMPARE_FRAMES}%"
        return f"Comparison saved: {len(self.saved)}" if self.saved else ""
