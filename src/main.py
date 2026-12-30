"""Smart attendance app.

Run: python src/main.py
Use a video instead of the webcam: python src/main.py clip.mp4

Owner: Member C
"""

import sys

import config
from app import App


def run():
    source = sys.argv[1] if len(sys.argv) > 1 else config.CAMERA_INDEX
    App(source).mainloop()


if __name__ == "__main__":
    run()
