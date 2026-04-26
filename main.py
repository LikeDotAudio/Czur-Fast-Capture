import cv2
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import os
from datetime import datetime

# Import modular components
from src.camera import CameraManager
from src.saving import StorageManager
from src.crop import CropManager
from src.pdf import assemble
from src.control import ControlPanel

class CzurFastCapture:
    def __init__(self, window):
        self.window = window
        self.window.title("CZUR Fast Capture")
        self.window.geometry("1200x850")

        # Initialize Managers
        self.storage = StorageManager("~/Pictures/czur")
        self.camera = CameraManager()
        self.crop = CropManager()
        
        # State
        self.rotation = 0  # 0, 90, 180, 270
        self.current_frame = None
        self.preview_info = {"w": 1, "h": 1, "x_off": 0, "y_off": 0}

        # UI Setup
        self.setup_ui()

        # Start Hardware
        if not self.camera.open():
            messagebox.showerror("Error", "Could not open CZUR Scanner. Is it connected?")
        
        self.update_camera_settings()

        # Start Loop
        self.update_loop()

    def setup_ui(self):
        # Top Bar
        self.top_frame = tk.Frame(self.window, pady=10)
        self.top_frame.pack(side=tk.TOP, fill=tk.X)

        tk.Button(self.top_frame, text="Set Base Directory", command=self.set_base_dir).pack(side=tk.LEFT, padx=10)
        tk.Button(self.top_frame, text="Open Session Folder", command=self.storage.open_session_folder).pack(side=tk.LEFT, padx=5)
        tk.Button(self.top_frame, text="ASSEMBLE PDF", command=lambda: assemble(self.storage.session_dir), bg="#4CAF50", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(self.top_frame, text="ASSEMBLE SMALL PDF (<10MB)", command=lambda: assemble(self.storage.session_dir, True), bg="#2196F3", fg="white").pack(side=tk.LEFT, padx=5)

        self.lbl_session = tk.Label(self.top_frame, text=f"Session: {self.storage.session_dir}", fg="blue")
        self.lbl_session.pack(side=tk.LEFT, padx=10)

        tk.Button(self.top_frame, text="Rotate 90°", command=self.rotate).pack(side=tk.RIGHT, padx=10)

        # Main Layout
        self.container = tk.Frame(self.window)
        self.container.pack(expand=True, fill=tk.BOTH)

        # Canvas (Preview)
        self.canvas = tk.Canvas(self.container, width=800, height=600, bg="black")
        self.canvas.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
        
        self.canvas.bind("<Button-1>", lambda e: self.crop.start_dragging(e.x, e.y, self.preview_info))
        self.canvas.bind("<B1-Motion>", lambda e: self.crop.handle_drag(e.x, e.y, self.preview_info))
        self.canvas.bind("<ButtonRelease-1>", lambda e: self.crop.stop_dragging())

        # Sidebar (Controls)
        self.controls = ControlPanel(self.container, self.update_camera_settings)
        self.controls.pack(side=tk.RIGHT, fill=tk.Y, padx=5)

        # Bottom Bar
        self.bottom_frame = tk.Frame(self.window, pady=20)
        self.bottom_frame.pack(side=tk.BOTTOM, fill=tk.X)

        self.btn_capture = tk.Button(self.bottom_frame, text="CAPTURE", command=self.capture, 
                                     bg="red", fg="white", font=("Arial", 20, "bold"), padx=40, pady=10)
        self.btn_capture.pack()

        self.window.bind("<space>", lambda e: self.capture())

    def set_base_dir(self):
        directory = filedialog.askdirectory()
        if self.storage.set_base_dir(directory):
            self.lbl_session.config(text=f"Session: {self.storage.session_dir}")

    def rotate(self):
        self.rotation = (self.rotation + 90) % 360

    def update_camera_settings(self):
        vals = self.controls.get_values()
        self.camera.apply_settings(vals["brightness"], vals["contrast"], 
                                   vals["sharpness"], vals["auto_focus"], vals["focus"])

    def capture(self):
        ret, frame = self.camera.get_frame()
        if ret:
            # Apply Rotation
            if self.rotation == 90: frame = cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)
            elif self.rotation == 180: frame = cv2.rotate(frame, cv2.ROTATE_180)
            elif self.rotation == 270: frame = cv2.rotate(frame, cv2.ROTATE_90_COUNTERCLOCKWISE)

            # Apply Crop
            cropped = self.crop.apply(frame)
            
            # Save
            path = self.storage.save_image(cropped)
            print(f"Captured: {path}")

            # Visual feedback
            self.canvas.config(bg="white")
            self.window.after(100, lambda: self.canvas.config(bg="black"))

    def update_loop(self):
        ret, frame = self.camera.get_frame()
        if ret:
            # 1. Process for preview (RGB + Rotation)
            preview = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            if self.rotation == 90: preview = cv2.rotate(preview, cv2.ROTATE_90_CLOCKWISE)
            elif self.rotation == 180: preview = cv2.rotate(preview, cv2.ROTATE_180)
            elif self.rotation == 270: preview = cv2.rotate(preview, cv2.ROTATE_90_COUNTERCLOCKWISE)

            # 2. Resize to Canvas
            h, w = preview.shape[:2]
            cw, ch = self.canvas.winfo_width(), self.canvas.winfo_height()
            
            if cw > 1 and ch > 1:
                scale = min(cw/w, ch/h)
                nw, nh = int(w*scale), int(h*scale)
                preview = cv2.resize(preview, (nw, nh))
                xo, yo = (cw - nw) // 2, (ch - nh) // 2
                self.preview_info.update({"w": nw, "h": nh, "x_off": xo, "y_off": yo})

                self.photo = ImageTk.PhotoImage(image=Image.fromarray(preview))
                self.canvas.delete("all")
                self.canvas.create_image(cw//2, ch//2, image=self.photo, anchor=tk.CENTER)

                # 3. Draw Overlay
                handles = self.crop.get_handle_positions(self.preview_info)
                self.canvas.create_rectangle(handles[0][0], handles[0][1], handles[3][0], handles[3][1], 
                                             outline="green", width=2, dash=(5, 5))
                for hx, hy in handles:
                    self.canvas.create_rectangle(hx-5, hy-5, hx+5, hy+5, fill="yellow", outline="black")
                
                # Crosshair
                self.canvas.create_line(cw//2-20, ch//2, cw//2+20, ch//2, fill="red")
                self.canvas.create_line(cw//2, ch//2-20, cw//2, ch//2+20, fill="red")

        self.window.after(10, self.update_loop)

if __name__ == "__main__":
    root = tk.Tk()
    app = CzurFastCapture(root)
    root.mainloop()
