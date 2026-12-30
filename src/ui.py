"""Look of the app: colours, fonts, face tags and custom widgets.

Styled like an OMR sheet: a filled bubble means done or selected.
"""

import ctypes
import sys
import textwrap
import tkinter as tk

import cv2
from PIL import Image, ImageDraw, ImageFont, ImageTk

import config


def set_up_display():
    """Load our font, turn on sharp text, and return the screen scale."""
    if sys.platform != "win32":
        return 1.0
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
    for path in config.FONTS_DIR.glob("*.ttf"):
        ctypes.windll.gdi32.AddFontResourceExW(str(path), 0x10, 0)  # 0x10: this app only
    return ctypes.windll.user32.GetDpiForSystem() / 96


SCALE = set_up_display()


def px(size):
    return round(size * SCALE)


def shorten(text, length):
    """Cut long names at a word: "Muhammad Hakim bin..."."""
    return textwrap.shorten(text, length, placeholder="...")


def tint(color, strength):
    """Mix a colour with the paper colour."""
    return tuple(round(c * strength + p * (1 - strength)) for c, p in zip(color, config.COLOR_PAPER))


def to_hex(color):
    return "#%02x%02x%02x" % color


INK = to_hex(config.COLOR_INK)
SOFT_INK = to_hex(tint(config.COLOR_INK, 0.7))
PAPER = to_hex(config.COLOR_PAPER)
MARK = to_hex(config.COLOR_MARK)
SOFT_MARK = to_hex(tint(config.COLOR_MARK, 0.14))
OFF_MARK = to_hex(tint(config.COLOR_MARK, 0.45))

TITLE = ("Barlow Semi Condensed SemiBold", -px(34))
BOLD = ("Barlow Semi Condensed SemiBold", -px(21))
TEXT = ("Barlow Semi Condensed Medium", -px(19))

TAG_FONT = ImageFont.truetype(str(config.FONTS_DIR / "BarlowSemiCondensed-SemiBold.ttf"), px(21))
TAG_HEIGHT = px(32)
ROW_HEIGHT = px(40)
MARGIN = px(28)


def draw_face(draw, box, label, known, image_width):
    """Draw a face box, with a name tag on top if there is a label."""
    color, text_color = config.COLOR_PAPER, config.COLOR_INK
    if known:
        color, text_color = config.COLOR_MARK, config.COLOR_PAPER

    x, y, w, h = box
    draw.rectangle((x, y, x + w, y + h), outline=color, width=px(3))
    if not label:
        return
    tag_width = TAG_FONT.getlength(label) + px(20)
    left = max(min(x, image_width - tag_width), 0)
    top = max(y - TAG_HEIGHT, 0)
    draw.rectangle((left, top, left + tag_width, top + TAG_HEIGHT), fill=color)
    draw.text((left + px(10), top + TAG_HEIGHT / 2), label, text_color, TAG_FONT, anchor="lm")


def mirror(frame, faces):
    """Flip the frame and its face boxes left to right. Labels stay readable."""
    width = frame.shape[1]
    faces = [((width - x - w, y, w, h), label, known) for (x, y, w, h), label, known in faces]
    return cv2.flip(frame, 1), faces


def draw_faces(frame, faces, area):
    """Return the frame scaled to fit the area. faces: (box, label, known)."""
    height, width = frame.shape[:2]
    scale = min(area[0] / width, area[1] / height)
    size = (max(round(width * scale), 1), max(round(height * scale), 1))
    video = cv2.resize(frame, size, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)

    image = Image.fromarray(cv2.cvtColor(video, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(image)
    for box, label, known in faces:
        draw_face(draw, [round(v * scale) for v in box], label, known, image.width)
    return image


def make_bubble(filled, background=PAPER):
    """Draw the bubble 4x larger, then shrink it for smooth edges."""
    width, height = px(32), px(18)
    image = Image.new("RGB", (width * 4, height * 4), background)
    ImageDraw.Draw(image).ellipse(
        (2, 2, width * 4 - 3, height * 4 - 3),
        fill=MARK if filled else PAPER,
        outline=MARK,
        width=px(7),
    )
    return ImageTk.PhotoImage(image.resize((width, height), Image.Resampling.LANCZOS))


class Text(tk.Label):
    """Left-aligned text on paper."""

    def __init__(self, parent, text="", font=TEXT, color=INK):
        super().__init__(parent, text=text, font=font, fg=color, bg=PAPER, anchor="w", justify="left")
        self.bind("<Configure>", lambda event: self.config(wraplength=event.width))


class Button(tk.Label):
    """Flat button. tk.Button cannot change colour on macOS."""

    def __init__(self, parent, text, on_click):
        super().__init__(parent, text=text, font=BOLD, fg=PAPER, pady=px(9), takefocus=True)
        self.on_click = on_click
        self.set_enabled(True)
        for event in ("<Button-1>", "<Return>"):
            self.bind(event, lambda _: self.click())
        self.bind("<FocusIn>", lambda _: self.config(relief="solid"))
        self.bind("<FocusOut>", lambda _: self.config(relief="flat"))

    def set_enabled(self, enabled):
        self.enabled = enabled
        self.config(bg=MARK if enabled else OFF_MARK, cursor="hand2" if enabled else "arrow")

    def click(self):
        if self.enabled:
            self.on_click()


class Choice(tk.Frame):
    """A row of options. The selected one has a filled bubble."""

    def __init__(self, parent, options, on_change, font=TEXT):
        super().__init__(parent, bg=PAPER)
        self.on_change = on_change
        self.bubbles = {filled: make_bubble(filled) for filled in (True, False)}
        self.labels = {}
        for option in options:
            label = tk.Label(
                self, text=f" {option}", font=font, fg=INK, bg=PAPER,
                compound="left", cursor="hand2", takefocus=True,
            )
            label.pack(side="left", padx=(0, px(22)))
            for event in ("<Button-1>", "<Return>"):
                label.bind(event, lambda _, option=option: self.select(option))
            self.labels[option] = label

    def select(self, option):
        for name, label in self.labels.items():
            label.config(image=self.bubbles[name == option])
        self.on_change(option)


class Checklist(tk.Canvas):
    """Scrollable rows of bubble and text. rows: (text, filled, active)."""

    def __init__(self, parent, on_remove=None):
        super().__init__(parent, bg=PAPER, highlightthickness=0, yscrollincrement=ROW_HEIGHT)
        self.on_remove = on_remove
        self.rows = []
        self.bubbles = {
            (filled, active): make_bubble(filled, SOFT_MARK if active else PAPER)
            for filled in (True, False)
            for active in (True, False)
        }
        self.bind("<Configure>", lambda _: self.redraw())
        self.bind("<MouseWheel>", lambda e: self.yview_scroll(-1 if e.delta > 0 else 1, "units"))

    def show(self, rows):
        if rows != self.rows:
            self.rows = rows
            self.redraw()

    def redraw(self):
        self.delete("all")
        width = self.winfo_width()
        for i, (text, filled, active) in enumerate(self.rows):
            top = i * ROW_HEIGHT
            middle = top + ROW_HEIGHT // 2
            if active:
                self.create_rectangle(0, top, width, top + ROW_HEIGHT, fill=SOFT_MARK, width=0)
            self.create_image(MARGIN, middle, image=self.bubbles[filled, active], anchor="w")
            font = BOLD if filled or active else TEXT
            label = shorten(text, 16 if self.on_remove else 25)
            self.create_text(MARGIN + px(46), middle, text=label, font=font, fill=INK, anchor="w")
            if self.on_remove:
                self.draw_remove(text, width, middle)
        height = max(len(self.rows) * ROW_HEIGHT, self.winfo_height())
        self.config(scrollregion=(0, 0, width, height))

    def draw_remove(self, text, width, middle):
        item = self.create_text(
            width - MARGIN, middle, text="Remove", font=TEXT, fill=SOFT_INK, anchor="e"
        )
        self.tag_bind(item, "<Button-1>", lambda _: self.on_remove(text))
        self.tag_bind(item, "<Enter>", lambda _: self.itemconfig(item, fill=INK))
        self.tag_bind(item, "<Leave>", lambda _: self.itemconfig(item, fill=SOFT_INK))
