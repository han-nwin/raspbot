# scheduler + main loop
import sys
import time
import cv2

sys.path.append("raspbot")
sys.path.append("lib")

from startup import StartupAction, TimerCheck
from vision import ColorCounter, ColorLocator
from actions import GreenAction, BlueAction, RedAction, IdleAction
from McLumk_Wheel_Sports import stop_robot

# after a red turn, ignore red for this many seconds to avoid repeated spins
RED_COOLDOWN = 3.0
last_red_time = 0

# open camera
cap = cv2.VideoCapture(0)
cap.set(3, 320)
cap.set(4, 240)
cap.set(5, 30)

if not cap.isOpened():
    print("ERROR: Could not open camera!")
    sys.exit(1)

# run startup task once
print("Running StartupAction...")
StartupAction()
print("Startup complete. Entering round-robin loop.\n")

# round-robin scheduler
try:
    while True:
        # task 1: safety timer
        TimerCheck()

        # task 2: read camera frame
        ret, frame = cap.read()
        if not ret:
            continue

        # task 3: count color pixels
        color_counts = ColorCounter(frame)

        # task 4: locate dominant color
        color, pos = ColorLocator(color_counts, frame)

        # task 5: execute action based on detected color
        if color is None:
            # print("idle")
            IdleAction()
        elif color == "green":
            print(f"green at ({pos[0]}, {pos[1]})")
            GreenAction(pos)
        elif color == "blue":
            print(f"blue  at ({pos[0]}, {pos[1]})")
            BlueAction(pos)
        elif color == "red":
            if time.time() - last_red_time >= RED_COOLDOWN:
                print(f"red   -> rotating 180")
                RedAction()
                last_red_time = time.time()
            else:
                print("red   -> cooldown, ignoring")
                IdleAction()

except KeyboardInterrupt:
    print("\nStopped by user.")
finally:
    stop_robot()
    cap.release()
    print("Shutdown complete.")
