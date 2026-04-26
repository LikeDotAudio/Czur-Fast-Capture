import os
import cv2
import img2pdf
from datetime import datetime
from tkinter import messagebox
import subprocess

def assemble(session_dir, small=False):
    files = [os.path.join(session_dir, f) for f in os.listdir(session_dir) if f.endswith(".jpg")]
    files.sort()

    if not files:
        messagebox.showwarning("No Files", "No JPEG images found in this session folder.")
        return

    prefix = "small_assembled_" if small else "assembled_"
    pdf_path = os.path.join(session_dir, f"{prefix}{datetime.now().strftime('%H%M%S')}.pdf")
    
    try:
        if small:
            data = _prepare_small_data(files)
        else:
            data = files

        with open(pdf_path, "wb") as f:
            f.write(img2pdf.convert(data))
        
        final_size_mb = os.path.getsize(pdf_path) / (1024 * 1024)
        messagebox.showinfo("Success", f"PDF assembled ({final_size_mb:.2f} MB):\n{pdf_path}")
        subprocess.run(["xdg-open", pdf_path])
    except Exception as e:
        messagebox.showerror("Error", f"Could not assemble PDF: {str(e)}")

def _prepare_small_data(files):
    target_total_bytes = 9.5 * 1024 * 1024
    target_per_page = target_total_bytes / len(files)
    processed_data = []

    for f in files:
        img = cv2.imread(f)
        if img is None: continue
        
        quality = 70
        scale = 1.0
        if target_per_page < 200000: scale = 0.5
        
        while True:
            tmp_img = cv2.resize(img, (0,0), fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale != 1.0 else img
            ret, buf = cv2.imencode(".jpg", tmp_img, [cv2.IMWRITE_JPEG_QUALITY, quality])
            data = buf.tobytes()
            
            if len(data) <= target_per_page or (scale <= 0.2 and quality <= 30):
                processed_data.append(data)
                break
            
            if quality > 40: quality -= 10
            else:
                scale *= 0.7
                quality = 60
    return processed_data
