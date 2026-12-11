# CZUR Fast Capture

A lightweight, high-performance Linux application designed specifically for the **CZUR Shine 1300A3 Pro** and other CZUR document scanners. This tool bridges the gap between CZUR hardware and Linux by handling high-resolution MJPEG streams and providing interactive alignment tools.

## Features

- **13MP High-Resolution Capture:** Specifically tuned to request the `4160x3120` stream from CZUR hardware.
- **Interactive Crop UI:** Drag-and-drop handles allow you to define the capture area in real-time.
- **Dynamic Controls:** On-the-fly adjustment of Brightness, Contrast, Sharpness, and Focus (Manual or Auto).
- **Session-Based Management:** Automatically groups scans into folders named by date (e.g., `~/Pictures/czur/2026-04-26/`).
- **One-Click PDF Assembly:**
  - **Full Quality:** Lossless assembly of all session images.
  - **Small PDF (<10MB):** Smart compression that automatically resizes and re-encodes images to stay under a 10MB limit (ideal for emails).
- **Keyboard Shortcut:** Press **Space Bar** for instant capture.
- **Live Preview:** Real-time feedback with rotation support.

## Prerequisites

The application uses the system Python 3 environment. Install the necessary dependencies via `apt`:

```bash
sudo apt update
sudo apt install python3-opencv python3-pil python3-pil.imagetk python3-img2pdf v4l-utils
```

## Installation & Usage

### 1. The GUI Application
Navigate to the project folder and run the main script:
```bash
python3 main.py
```

### Choosing the camera
With more than one camera plugged in (a laptop webcam and the CZUR), the app opens, in order:
1. the camera given with `--camera` (or the `CZUR_CAMERA` environment variable),
2. the camera chosen last time, if it is plugged in,
3. the first camera whose name contains `CZUR`,
4. camera 0.

Switch cameras live with the **Camera** drop-down in the top bar; **Rescan** looks again after plugging one in. The choice is saved as its stable `/dev/v4l/by-id/...` name in `~/.config/czur-fast-capture/config.json`, so it survives a restart and a re-plug into another USB port. The window title shows the camera and the resolution it actually delivers (a camera that is not the CZUR will not give 4160x3120).

```bash
python3 main.py --list-cameras          # what is plugged in
python3 main.py --camera /dev/video2    # or --camera 2, or a /dev/v4l/by-id/... path
CZUR_CAMERA=/dev/video2 python3 main.py
v4l2-ctl --list-devices                 # the same, from v4l-utils
```

### 2. The Command Line Script (Alternative)
For ultra-fast, non-GUI captures, a shell script is provided in your home directory:
```bash
./czur_scan.sh
```

## Workflow for Book Scanning

1. **Alignment:** Place your book under the scanner and adjust the **Interactive Crop Lines** in the GUI to frame the page.
2. **Settings:** Adjust the **Brightness** and **Sharpness** sliders until the text is crisp and the background is clear.
3. **Scan:** Press the **Space Bar** to capture the page. Flip the page and repeat.
4. **Assemble:** Once the chapter or book is finished, click **ASSEMBLE PDF** (or **ASSEMBLE SMALL PDF** if you need to email it).
5. **Post-Processing (Optional):** For advanced professional features like laser-guided curve flattening, use **ScanTailor Advanced** (installed via Flatpak) on the images saved in your session folder.

## Troubleshooting

- **Black Image?** The app automatically attempts to reset hardware brightness on startup. If the image is still black, ensure the physical LEDs on the scanner arm are turned on.
- **Wrong camera / "Could not open camera"?** The error lists the cameras found. Pick the CZUR in the **Camera** drop-down or start with `--camera`. Some CZUR models show two video nodes; only the `-video-index0` one carries video, the other is metadata.
- **Device Busy?** Ensure no other camera applications (Guvcview, Cheese, Zoom, or Web Browser) are using the scanner.
- **Permissions:** Ensure your user is part of the `video` group: `sudo usermod -aG video $USER` (requires logout/login).

---
*Created for the CZUR Linux Community.*
