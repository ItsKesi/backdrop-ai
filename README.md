# BackdropAI

Based on WhiteHat Jr project C144.

Replaces the background behind a person in live webcam footage with the supplied mountain image. The default uses MediaPipe Selfie Segmentation, so no coloured backdrop is needed. Good lighting and a clearly visible person improve results; hair edges and fast movement may be imperfect.

Original WhiteHat Jr coursework; subsequently revised with AI-assisted bug fixes.

## Run (Python 3.11)

From this project folder, use the existing shared environment:

```powershell
& ..\.venv\Scripts\python.exe "background removal.py"
```

To preserve the original red-backdrop activity:

```powershell
& ..\.venv\Scripts\python.exe "background removal.py" --mode red
```

Red mode replaces red pixels, including red clothing, and requires an evenly lit red backdrop. Use `--camera 1` to select a different camera. Press Q, Esc or Space, or close the preview window to exit. Camera frames are processed locally and are not saved or uploaded.

For a new environment, install `requirements.txt`. OpenCV contrib supplies `cv2` and is also required by MediaPipe; a separate `opencv-python` install is unnecessary.
