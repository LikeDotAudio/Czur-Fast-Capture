import cv2

class CameraManager:
    def __init__(self):
        self.vid = None

    def open(self):
        # Use V4L2 and MJPEG for high resolution
        self.vid = cv2.VideoCapture(0, cv2.CAP_V4L2)
        self.vid.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
        self.vid.set(cv2.CAP_PROP_FRAME_WIDTH, 4160)
        self.vid.set(cv2.CAP_PROP_FRAME_HEIGHT, 3120)
        return self.vid.isOpened()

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
        if self.vid and self.vid.isOpened():
            self.vid.release()
