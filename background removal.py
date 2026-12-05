import argparse
from contextlib import nullcontext
from pathlib import Path

import cv2
import numpy as np


def red_background_mask(frame):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, (0, 120, 50), (10, 255, 255))
    mask |= cv2.inRange(hsv, (170, 120, 50), (179, 255, 255))
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    return cv2.GaussianBlur(mask, (5, 5), 0).astype(np.float32) / 255


def replace_background(frame, background, segmenter=None):
    background = cv2.resize(background, (frame.shape[1], frame.shape[0]))
    if segmenter is None:
        foreground = 1 - red_background_mask(frame)
    else:
        result = segmenter.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        if result.segmentation_mask is None:
            raise RuntimeError("MediaPipe did not return a person mask")
        # Map uncertain edge pixels to a soft foreground alpha.
        foreground = np.clip((result.segmentation_mask - 0.1) / 0.8, 0, 1)
        foreground = cv2.GaussianBlur(foreground, (5, 5), 0)
    alpha = foreground[:, :, None]
    return np.clip(frame * alpha + background * (1 - alpha), 0, 255).astype(np.uint8)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Replace a webcam background with Mount Everest")
    parser.add_argument("--mode", choices=("person", "red"), default="person")
    parser.add_argument("--camera", type=int, default=0)
    args = parser.parse_args(argv)
    image_path = Path(__file__).resolve().parent / "mount_everest.jpg"
    mountain = cv2.imread(str(image_path))
    if mountain is None:
        raise FileNotFoundError(image_path)
    segmenter_context = nullcontext(None)
    if args.mode == "person":
        import mediapipe as mp

        segmenter_context = mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=1)
    camera = None
    try:
        with segmenter_context as segmenter:
            camera = cv2.VideoCapture(args.camera)
            if not camera.isOpened():
                raise RuntimeError("Could not open webcam; close other camera apps and check camera access")
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            title = f"Background replacement ({args.mode}) - Q to quit"
            while True:
                ok, frame = camera.read()
                if not ok:
                    raise RuntimeError("Could not read a webcam frame")
                output = replace_background(cv2.flip(frame, 1), mountain, segmenter)
                cv2.imshow(title, output)
                if cv2.waitKey(1) & 0xFF in (ord("q"), ord("Q"), 27, 32):
                    break
                if cv2.getWindowProperty(title, cv2.WND_PROP_VISIBLE) < 1:
                    break
    finally:
        if camera is not None:
            camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
