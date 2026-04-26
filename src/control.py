import tkinter as tk

class ControlPanel(tk.LabelFrame):
    def __init__(self, parent, update_callback):
        super().__init__(parent, text="Camera Controls", padx=10, pady=10)
        self.update_callback = update_callback

        # Variables
        self.brightness = tk.IntVar(value=36)
        self.contrast = tk.IntVar(value=36)
        self.sharpness = tk.IntVar(value=28)
        self.focus = tk.IntVar(value=44)
        self.auto_focus = tk.BooleanVar(value=True)

        self.setup_ui()

    def setup_ui(self):
        self.create_slider("Brightness", self.brightness, 1, 64)
        self.create_slider("Contrast", self.contrast, 1, 64)
        self.create_slider("Sharpness", self.sharpness, 1, 64)
        
        tk.Label(self, text="--- Focus ---").pack(pady=(10, 0))
        tk.Checkbutton(self, text="Auto Focus", variable=self.auto_focus, 
                       command=self.on_setting_changed).pack()
        self.focus_slider = self.create_slider("Manual Focus", self.focus, 0, 127)

    def create_slider(self, label, var, min_val, max_val):
        frame = tk.Frame(self, pady=5)
        frame.pack(fill=tk.X)
        
        tk.Label(frame, text=label).pack(side=tk.TOP, anchor=tk.W)
        
        sub_frame = tk.Frame(frame)
        sub_frame.pack(fill=tk.X)
        
        slider = tk.Scale(sub_frame, from_=min_val, to=max_val, variable=var, 
                          orient=tk.HORIZONTAL, showvalue=False, command=lambda _: self.on_setting_changed())
        slider.pack(side=tk.LEFT, expand=True, fill=tk.X)
        
        spin = tk.Spinbox(sub_frame, from_=min_val, to=max_val, width=5, textvariable=var,
                          command=self.on_setting_changed)
        spin.pack(side=tk.RIGHT, padx=2)
        
        var.trace_add("write", lambda *args: self.on_setting_changed())
        return slider

    def on_setting_changed(self):
        # Update slider enabled state
        if self.auto_focus.get():
            self.focus_slider.configure(state="disabled")
        else:
            self.focus_slider.configure(state="normal")
        
        # Notify main app
        self.update_callback()

    def get_values(self):
        return {
            "brightness": self.brightness.get(),
            "contrast": self.contrast.get(),
            "sharpness": self.sharpness.get(),
            "auto_focus": self.auto_focus.get(),
            "focus": self.focus.get()
        }
