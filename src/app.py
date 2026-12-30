"""The app window: video on the left, Scan or Register on the right."""

import tkinter as tk
from tkinter import messagebox

from PIL import ImageTk

import config
from camera import Camera
from recognizer import FaceRecognizer
from register_panel import RegisterPanel
from scan_panel import ScanPanel
from ui import BOLD, INK, MARGIN, PAPER, TEXT, Button, Choice, draw_faces, mirror, px


class App(tk.Tk):
    def __init__(self, source=config.CAMERA_INDEX):
        super().__init__()
        self.source = source
        self.camera = None
        self.flipped = False
        self.recognizer = FaceRecognizer()

        self.title(config.WINDOW_TITLE)
        self.icon = ImageTk.PhotoImage(file=config.ICON_FILE)
        self.iconphoto(True, self.icon)
        self.configure(bg=PAPER)
        self.set_size()
        self.build_side()
        self.video = tk.Label(self, bg=INK, fg=PAPER, font=BOLD, text="Starting the camera...")
        self.video.pack(fill="both", expand=True)
        flip = Button(self.video, "Flip", self.flip)
        flip.config(font=TEXT, padx=px(12), pady=px(3))
        flip.place(relx=0.5, y=px(12), anchor="n")
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.after(100, self.tick)

    def set_size(self):
        width = min(px(1387), self.winfo_screenwidth() - px(40))
        height = min(px(600), self.winfo_screenheight() - px(100))
        left = (self.winfo_screenwidth() - width) // 2
        top = (self.winfo_screenheight() - height) // 3
        self.geometry(f"{width}x{height}+{left}+{top}")
        self.minsize(px(900), px(560))

    def build_side(self):
        side = tk.Frame(self, bg=PAPER, width=px(320))
        side.pack(side="right", fill="y")
        side.pack_propagate(False)
        modes = Choice(side, ("Scan", "Register"), self.set_mode, BOLD)
        modes.pack(fill="x", padx=MARGIN, pady=(px(22), px(18)))

        self.panels = {
            "Scan": ScanPanel(side, self.recognizer),
            "Register": RegisterPanel(side, self.recognizer),
        }
        modes.select("Scan" if self.recognizer.names else "Register")

    def set_mode(self, mode):
        for panel in self.panels.values():
            panel.pack_forget()
        self.panel = self.panels[mode]
        self.panel.pack(fill="both", expand=True)

    def flip(self):
        self.flipped = not self.flipped

    def tick(self):
        """Handle one frame, then schedule the next."""
        frame = self.next_frame()
        if frame is None:
            self.after(1000, self.tick)
            return

        faces = self.panel.on_frame(frame)
        if self.flipped:  # only the display: recognition and photos use the real frame
            frame, faces = mirror(frame, faces)
        area = (self.video.winfo_width(), self.video.winfo_height())
        self.picture = ImageTk.PhotoImage(draw_faces(frame, faces, area))
        self.video.config(image=self.picture)
        self.after(1, self.tick)

    def next_frame(self):
        """Return a frame, or None while the camera is not available."""
        try:
            self.camera = self.camera or Camera(self.source)
        except RuntimeError:
            self.video.config(image="", text="No camera found. Plug it in, or close the app that is using it.")
            return None
        frame = self.camera.read()
        if frame is None:
            self.camera.release()
            self.camera = None
        return frame

    def report_callback_exception(self, kind, error, trace):
        messagebox.showerror(config.WINDOW_TITLE, f"{kind.__name__}: {error}")

    def close(self):
        if self.camera:
            self.camera.release()
        self.destroy()
