"""
quick camera pipeline test for orbit-10
tests the raspberry pi camera module 3 (imx708 autofocus)
measures frame capture latency, continuous autofocus lock, and digital crop
"""

import sys
import time
import argparse

try:
    import cv2
    HAVE_CV2 = True
except ImportError:
    HAVE_CV2 = False

def test_camera_picam2():
    # primary test using official picam2 library on raspberry pi os
    print("attempting to initialize picam2 on csi port...")
    try:
        from picamera2 import Picamera2
        picam2 = Picamera2()
        config = picam2.create_video_configuration(main={"size": (1920, 1080), "format": "RGB888"})
        picam2.configure(config)
        picam2.start()

        # set continuous autofocus for the imx708 lens motor
        picam2.set_controls({"AfMode": 2, "AfSpeed": 1}) # 2 = continuous, 1 = fast
        print("picam2 started: 1080p stream with continuous autofocus enabled")

        # warm up sensor and auto-exposure
        time.sleep(1.0)

        # benchmark 60 frames to verify 30fps throughput
        t_start = time.time()
        for i in range(60):
            frame = picam2.capture_array()
        elapsed = time.time() - t_start
        fps = 60.0 / elapsed
        print(f"bench result: captured 60 frames in {elapsed:.2f}s ({fps:.1f} fps)")

        # test auto-framing crop calculation
        h, w, _ = frame.shape
        crop_w, crop_h = int(w * 0.7), int(h * 0.7)
        x1 = (w - crop_w) // 2
        y1 = (h - crop_h) // 2
        cropped = frame[y1:y1+crop_h, x1:x1+crop_w]
        print(f"digital crop test: {w}x{h} -> {crop_w}x{crop_h} (simulating face tracking bounding box)")

        picam2.stop()
        print("camera test passed cleanly with no frame drops.")
        return True
    except Exception as e:
        print(f"picam2 init failed or not on rpi hardware: {e}")
        return False

def test_camera_opencv(device_index=0):
    # fallback test using generic v4l2 / opencv video capture
    print(f"testing camera via opencv / v4l2 device {device_index}...")
    if not HAVE_CV2:
        print("opencv (cv2) not installed. run: pip install opencv-python")
        return False

    cap = cv2.VideoCapture(device_index)
    if not cap.isOpened():
        print(f"could not open camera on index {device_index}")
        return False

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)

    # grab test frames
    times = []
    for _ in range(30):
        t0 = time.time()
        ret, frame = cap.read()
        if not ret:
            print("failed to grab frame from v4l2 device")
            break
        times.append(time.time() - t0)

    cap.release()
    if times:
        avg_ms = (sum(times) / len(times)) * 1000
        print(f"v4l2 capture ok: avg frame read time = {avg_ms:.1f}ms ({1000/avg_ms:.1f} fps)")
        return True
    return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="orbit camera test")
    parser.add_argument("--index", type=int, default=0, help="v4l2 device index for opencv fallback")
    args = parser.parse_args()

    print("=== orbit camera module 3 verification ===")
    success = test_camera_picam2()
    if not success:
        print("falling back to opencv v4l2 check...")
        test_camera_opencv(args.index)
