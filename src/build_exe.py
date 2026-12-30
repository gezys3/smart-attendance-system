"""Builds SmartAttendance.exe in the project folder.

Run: pip install pyinstaller, then python src/build_exe.py
"""

import cv2
import PyInstaller.__main__

import config
from model_files import get_model

models = [get_model(config.YUNET_MODEL), get_model(config.SFACE_MODEL)]
haar = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"

PyInstaller.__main__.run([
    str(config.ROOT_DIR / "src" / "main.py"),
    "--name=SmartAttendance",
    "--onefile",
    "--windowed",
    "--noconfirm",
    f"--icon={config.ICON_FILE}",
    f"--add-data={config.ASSETS_DIR}:assets",
    *(f"--add-data={model}:models" for model in models),
    f"--add-data={haar}:cv2/data",
    f"--distpath={config.ROOT_DIR}",
    f"--workpath={config.ROOT_DIR / 'build'}",
    f"--specpath={config.ROOT_DIR / 'build'}",
])
