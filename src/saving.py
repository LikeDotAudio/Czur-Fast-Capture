import os
import cv2
import subprocess
from datetime import datetime

class StorageManager:
    def __init__(self, base_dir):
        self.base_dir = os.path.expanduser(base_dir)
        self.session_dir = ""
        self.refresh_session()

    def refresh_session(self):
        self.session_dir = os.path.join(self.base_dir, datetime.now().strftime("%Y-%m-%d"))
        if not os.path.exists(self.session_dir):
            os.makedirs(self.session_dir)

    def set_base_dir(self, new_dir):
        if new_dir:
            self.base_dir = new_dir
            self.refresh_session()
            return True
        return False

    def save_image(self, img):
        timestamp = datetime.now().strftime("%H%M%S")
        filename = os.path.join(self.session_dir, f"scan_{timestamp}.jpg")
        cv2.imwrite(filename, img, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
        return filename

    def open_session_folder(self):
        subprocess.run(["xdg-open", self.session_dir])
