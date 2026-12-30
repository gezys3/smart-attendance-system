"""Register mode: type a name, take guided photos, done."""

import tkinter as tk
from tkinter import messagebox

import config
from detector import YuNetDetector
from register import POSES, check_name, remove_student, save_student
from ui import INK, MARGIN, MARK, PAPER, SOFT_INK, TEXT, TITLE, Button, Checklist, Text, px


class RegisterPanel(tk.Frame):
    def __init__(self, parent, recognizer):
        super().__init__(parent, bg=PAPER)
        self.recognizer = recognizer
        self.detector = YuNetDetector()  # its landmarks give better embeddings
        self.name = None  # the student being photographed
        self.photos = []
        self.embeddings = []
        self.frame, self.faces = None, []

        self.form = self.build_form()
        self.capture = self.build_capture()
        self.show_form("Type the student's name, then take 8 photos.")

    def build_form(self):
        form = tk.Frame(self, bg=PAPER)
        Text(form, "Add a student", TITLE).pack(fill="x", padx=MARGIN)
        self.message = Text(form, color=SOFT_INK)
        self.message.pack(fill="x", padx=MARGIN, pady=(px(2), px(14)))

        border = tk.Frame(form, bg=PAPER, highlightthickness=px(2), highlightbackground=MARK)
        border.pack(fill="x", padx=MARGIN)
        self.entry = tk.Entry(border, font=TEXT, fg=INK, bg=PAPER, insertbackground=INK, relief="flat")
        self.entry.pack(fill="x", padx=px(10), pady=px(8))
        self.entry.bind("<Return>", lambda _: self.start())
        Button(form, "Start photos", self.start).pack(fill="x", padx=MARGIN, pady=(px(10), px(18)))

        self.students = Checklist(form, on_remove=self.remove)
        self.students.pack(fill="both", expand=True)
        return form

    def build_capture(self):
        capture = tk.Frame(self, bg=PAPER)
        self.heading = Text(capture, font=TITLE)
        self.heading.pack(fill="x", padx=MARGIN)
        self.hint = Text(capture, color=SOFT_INK)
        self.hint.pack(fill="x", padx=MARGIN, pady=(px(2), px(14)))

        cancel = tk.Label(capture, text="Cancel", font=TEXT, fg=SOFT_INK, bg=PAPER, cursor="hand2")
        cancel.bind("<Button-1>", lambda _: self.show_form("No photos were saved."))
        cancel.pack(side="bottom", pady=(px(2), px(10)))
        self.shutter = Button(capture, "Take photo", self.take_photo)
        self.shutter.bind("<space>", lambda _: self.shutter.click())
        self.shutter.pack(side="bottom", fill="x", padx=MARGIN, pady=(px(10), 0))

        self.poses = Checklist(capture)
        self.poses.pack(fill="both", expand=True)
        return capture

    def show_form(self, message):
        self.name = None
        self.capture.pack_forget()
        self.form.pack(fill="both", expand=True)
        self.message.config(text=message)
        self.students.show([(name, True, False) for name in self.recognizer.names])
        self.entry.delete(0, "end")
        self.entry.focus_set()

    def start(self):
        name = " ".join(self.entry.get().split())
        problem = check_name(name)
        if problem:
            self.message.config(text=problem)
            return

        # "ali" and "Ali" are the same student
        known = {student.casefold(): student for student in self.recognizer.names}
        self.name = known.get(name.casefold(), name)
        self.photos, self.embeddings = [], []
        self.heading.config(text=self.name)
        self.show_progress()
        self.form.pack_forget()
        self.capture.pack(fill="both", expand=True)
        self.shutter.focus_set()

    def show_progress(self):
        taken = len(self.photos)
        self.poses.show([(pose, i < taken, i == taken) for i, pose in enumerate(POSES)])

    def on_frame(self, frame):
        """Remember the latest frame. Return (box, label, known) for drawing."""
        self.frame, self.faces = frame, self.detector.detect(frame)
        ready = len(self.faces) == 1
        if self.name:
            self.shutter.set_enabled(ready)
            self.hint.config(
                text="Press space or the button." if ready else "Only one person should be in view."
            )
        return [(face.box, "", ready) for face in self.faces]

    def take_photo(self):
        face_img = self.recognizer.crop_face(self.frame, self.faces[0])
        self.photos.append(self.frame)
        self.embeddings.append(self.recognizer.get_embedding(face_img))
        self.show_progress()
        if len(self.photos) == len(POSES):
            save_student(self.name, self.photos, self.embeddings, self.recognizer)
            self.show_form(f"{self.name} is registered. Choose Scan to try it.")

    def remove(self, name):
        question = f"Remove {name}? Their photos will be deleted."
        if messagebox.askyesno(config.WINDOW_TITLE, question, icon="warning", default="no"):
            remove_student(name, self.recognizer)
            self.show_form(f"{name} was removed.")
