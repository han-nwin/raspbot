# ColorCounter, ColorLocator
import cv2
import numpy as np

# HSV ranges for each command color
# OpenCV HSV ranges differ from standard HSV:
#   H: 0-180 (not 0-360°, so divide normal hue by 2)
#   S: 0-255 (not 0-100%)
#   V: 0-255 (not 0-100%)
# Format: (H_low, S_low, V_low), (H_high, S_high, V_high)
COLOR_HSV = {
    "red": ((0, 170, 230), (4, 210, 255)),
    "green": ((48, 90, 60), (82, 255, 255)),
    "blue": ((100, 60, 140), (120, 150, 255)),
}

# minimum pixel count to consider a color "detected"
MIN_PIXEL_THRESHOLD = 800


def ColorCounter(image):
    """Count pixels matching each command color.

    Args:
        image: BGR frame from the camera.

    Returns:
        dict with keys 'red', 'green', 'blue' and values as pixel counts.
    """
    hsv_img = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    counts = {}
    for color, (lower, upper) in COLOR_HSV.items():
        mask = cv2.inRange(hsv_img, np.array(lower), np.array(upper))
        counts[color] = int(cv2.countNonZero(mask))
    return counts


def ColorLocator(color_counts, image):
    """Find the 2D position of the dominant command color.

    Args:
        color_counts: dict from ColorCounter.
        image: the same BGR frame passed to ColorCounter.

    Returns:
        (color, (cx, cy)) tuple with the dominant color name and its centroid,
        or (None, None) if no color exceeds the detection threshold.
    """
    dominant = max(color_counts, key=color_counts.get)
    if color_counts[dominant] < MIN_PIXEL_THRESHOLD:
        return (None, None)

    hsv_img = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    lower, upper = COLOR_HSV[dominant]
    mask = cv2.inRange(hsv_img, np.array(lower), np.array(upper))
    ys, xs = np.nonzero(mask)
    cx = int(np.mean(xs))
    cy = int(np.mean(ys))
    return (dominant, (cx, cy))


if __name__ == "__main__":
    import time

    print("=== Vision Test ===")
    print("Opening camera... hold a colored card (red/green/blue) in front.")
    cap = cv2.VideoCapture(0)
    cap.set(3, 320)
    cap.set(4, 240)
    cap.set(5, 30)
    if not cap.isOpened():
        print("ERROR: Could not open camera!")
        exit(1)
    time.sleep(1)

    start = time.time()
    while time.time() - start < 10:
        ret, frame = cap.read()
        if not ret:
            print("Failed to read frame")
            continue
        counts = ColorCounter(frame)
        color, pos = ColorLocator(counts, frame)
        hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        ch, cw = frame.shape[0] // 2, frame.shape[1] // 2
        center_hsv = hsv_frame[ch, cw]
        print(
            f"  center HSV: H={center_hsv[0]:3d} S={center_hsv[1]:3d} V={center_hsv[2]:3d}"
        )
        if color:
            lower, upper = COLOR_HSV[color]
            mask = cv2.inRange(hsv_frame, np.array(lower), np.array(upper))
            ys, xs = np.nonzero(mask)
            region = hsv_frame[ys, xs]
            print(
                f"  {color:5s} at ({pos[0]:3d}, {pos[1]:3d}) | pixels: r:{counts['red']:5d} g:{counts['green']:5d} b:{counts['blue']:5d}"
            )
            print(
                f"  {color} region HSV: H=[{region[:,0].min()}-{region[:,0].max()}] S=[{region[:,1].min()}-{region[:,1].max()}] V=[{region[:,2].min()}-{region[:,2].max()}]"
            )
        else:
            print(
                f"  nothing | pixels: r:{counts['red']:5d} g:{counts['green']:5d} b:{counts['blue']:5d}"
            )
        time.sleep(0.3)

    cap.release()
    print("Done.")
