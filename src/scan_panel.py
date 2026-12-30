"""Scan mode: recognises faces and fills in the class list."""

import time
import tkinter as tk
from datetime import datetime

import config
from detector import create_detector
from ui import MARGIN, PAPER, SOFT_INK, TEXT, TITLE, Checklist, Choice, Text, px, shorten

DETECTORS = {"YuNet": "yunet", "Haar": "haar"}


class ScanPanel(tk.Frame):
    def __init__(self, parent, recognizer):
        super().__init__(parent, bg=PAPER)
        self.recognizer = recognizer
        self.present = set()  # TODO: replace with AttendanceLogger().logged

        self.count = Text(self, font=TITLE)
        self.count.pack(fill="x", padx=MARGIN)
        self.date = Text(self, color=SOFT_INK)
        self.date.pack(fill="x", padx=MARGIN, pady=(px(2), px(18)))

        self.fps = 0.0
        self.last_time = time.perf_counter()
        footer = tk.Frame(self, bg=PAPER)
        footer.pack(side="bottom", fill="x", padx=MARGIN, pady=px(20))
        detectors = Choice(footer, DETECTORS, self.set_detector)
        detectors.pack(side="left")
        detectors.select("Haar" if config.DETECTOR == "haar" else "YuNet")
        self.speed = tk.Label(footer, font=TEXT, fg=SOFT_INK, bg=PAPER)
        self.speed.pack(side="right")

        self.list = Checklist(self)
        self.list.pack(fill="both", expand=True)

    def set_detector(self, label):
        self.detector = create_detector(DETECTORS[label])

    def on_frame(self, frame):
        """Recognise every face. Return (box, label, known) for drawing."""
        results = []
        for face in self.detector.detect(frame):
            name, score = self.recognizer.identify(self.recognizer.crop_face(frame, face))
            results.append((face.box, f"{shorten(name, 20)}  {score:.2f}", name))

        in_view = {name for _, _, name in results} - {config.UNKNOWN_LABEL}
        self.mark_present(in_view)
        self.refresh(in_view)
        return [(box, label, name in in_view) for box, label, name in results]

    def mark_present(self, names):
        # TODO: count frames in a row per name; when it reaches
        #       config.STABLE_FRAMES, call logger.mark(name)
        self.present.update(names)

    def refresh(self, in_view):
        now = time.perf_counter()
        self.fps = 0.9 * self.fps + 0.1 / (now - self.last_time)
        self.last_time = now
        self.speed.config(text=f"{self.fps:.0f} FPS")

        names = self.recognizer.names
        self.list.show([(name, name in self.present, name in in_view) for name in names])
        self.date.config(text=f"{datetime.now():%a %d %b %Y, %H:%M}")
        if names:
            self.count.config(text=f"{len(self.present & set(names))} of {len(names)} present")
        else:
            self.count.config(text="No students yet")
            self.date.config(text="Choose Register to add the first student.")
