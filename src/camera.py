import glob
import json
import os

import cv2

BY_ID = "/dev/v4l/by-id"
SYSFS = "/sys/class/video4linux"
CONFIG_DIR = os.path.expanduser("~/.config/czur-fast-capture")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")


def _sysfs(node, field):
    """Read /sys/class/video4linux/<videoN>/<field>, or '' if it is not there."""
    try:
        with open(os.path.join(SYSFS, node, field)) as f:
            return f.read().strip()
    except OSError:
        return ""


def list_cameras():
    """Cameras plugged in, as [(label, path)].

    The path is the stable /dev/v4l/by-id/*-video-index0 name where there is
    one (it survives a reboot and a re-plug into another USB port), else
    /dev/videoN. Metadata-only nodes (index1 and up) are skipped.
    """
    cameras, seen = [], set()
    for link in sorted(glob.glob(os.path.join(BY_ID, "*-video-index0"))):
        node = os.path.basename(os.path.realpath(link))
        seen.add(node)
        label = _sysfs(node, "name") or os.path.basename(link)
        cameras.append((f"{label} ({node})", link))
    # Cameras with no by-id entry (built-in webcams on some laptops)
    devs = [d for d in glob.glob("/dev/video*") if d[len("/dev/video"):].isdigit()]
    for dev in sorted(devs, key=lambda d: int(d[len("/dev/video"):])):
        node = os.path.basename(dev)
        if node in seen:
            continue
        if _sysfs(node, "index") not in ("", "0"):
            continue
        label = _sysfs(node, "name") or node
        cameras.append((f"{label} ({node})", dev))
    return cameras


def load_saved_camera():
    try:
        with open(CONFIG_FILE) as f:
            return json.load(f).get("camera")
    except (OSError, ValueError):
        return None


def save_camera(path):
    try:
        data = {}
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE) as f:
                data = json.load(f)
        data["camera"] = path
        os.makedirs(CONFIG_DIR, exist_ok=True)
        with open(CONFIG_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except (OSError, ValueError) as e:
        print(f"Could not save camera choice: {e}")


def _same_device(a, b):
    return os.path.realpath(str(a)) == os.path.realpath(str(b))


def pick_default(cameras, requested=None, saved=None):
    """Which camera to open: --camera/CZUR_CAMERA, then the saved one if it is
    present, then the first CZUR, then index 0."""
    if requested not in (None, ""):
        return requested
    if saved and any(_same_device(saved, p) for _, p in cameras):
        return saved
    for label, path in cameras:
        if "czur" in (label + path).lower():
            return path
    return cameras[0][1] if cameras else 0


class CameraManager:
    def __init__(self):
        self.vid = None
        self.device = None
        self.resolution = (0, 0)

    def open(self, device=None):
        """Open a camera by path (/dev/video2, /dev/v4l/by-id/...) or index (2)."""
        self.release()
        if device is None:
            device = 0
        if isinstance(device, str) and device.isdigit():
            device = int(device)
        # Use V4L2 and MJPEG for high resolution
        vid = cv2.VideoCapture(device, cv2.CAP_V4L2)
        if not vid.isOpened():
            vid.release()
            return False
        vid.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
        vid.set(cv2.CAP_PROP_FRAME_WIDTH, 4160)
        vid.set(cv2.CAP_PROP_FRAME_HEIGHT, 3120)
        self.resolution = (int(vid.get(cv2.CAP_PROP_FRAME_WIDTH)),
                           int(vid.get(cv2.CAP_PROP_FRAME_HEIGHT)))
        print(f"Camera {device}: {self.resolution[0]}x{self.resolution[1]}"
              + ("" if self.resolution == (4160, 3120) else " (not the 4160x3120 CZUR stream)"))
        self.vid, self.device = vid, device
        return True

    def get_frame(self):
        if self.vid and self.vid.isOpened():
            return self.vid.read()
        return False, None

    def apply_settings(self, brightness, contrast, sharpness, auto_focus, focus_val):
        if not self.vid:
            return

        self.vid.set(cv2.CAP_PROP_BRIGHTNESS, brightness)
        self.vid.set(cv2.CAP_PROP_CONTRAST, contrast)
        self.vid.set(cv2.CAP_PROP_SHARPNESS, sharpness)

        if auto_focus:
            self.vid.set(cv2.CAP_PROP_AUTOFOCUS, 1)
        else:
            self.vid.set(cv2.CAP_PROP_AUTOFOCUS, 0)
            self.vid.set(cv2.CAP_PROP_FOCUS, focus_val)

    def release(self):
        vid, self.vid = self.vid, None
        if vid is not None and vid.isOpened():
            vid.release()
