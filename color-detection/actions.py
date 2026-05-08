# GreenAction, BlueAction, RedAction, IdleAction
import time
import sys
sys.path.append('raspbot')
sys.path.append('lib')
from McLumk_Wheel_Sports import rotate_left, rotate_right, move_left, move_right, stop_robot

# image is 320x240, center x = 160
IMAGE_CENTER_X = 160
# deadzone: if object is within this many pixels of center, consider it centered
DEADZONE = 30
SPEED = 30

def IdleAction():
    """Stop all motors when no command color is detected."""
    stop_robot()

def GreenAction(p_vector):
    """Rotate body in place to center the object horizontally.

    Args:
        p_vector: (cx, cy) position of the dominant color object.
    """
    cx, cy = p_vector
    error = cx - IMAGE_CENTER_X
    if error > DEADZONE:
        rotate_right(SPEED)
    elif error < -DEADZONE:
        rotate_left(SPEED)
    else:
        stop_robot()

def BlueAction(p_vector):
    """Strafe sideways to center the object horizontally.

    Args:
        p_vector: (cx, cy) position of the dominant color object.
    """
    cx, cy = p_vector
    error = cx - IMAGE_CENTER_X
    if error > DEADZONE:
        move_right(SPEED)
    elif error < -DEADZONE:
        move_left(SPEED)
    else:
        stop_robot()

def RedAction():
    """Rotate 180 degrees away from the object."""
    spin_time = 1.5  # tune on real robot for ~180 degrees
    rotate_left(SPEED)
    time.sleep(spin_time)
    stop_robot()

if __name__ == "__main__":
    print("=== Actions Test ===")
    print("1. IdleAction (stop motors)...")
    IdleAction()
    print("   done")
    time.sleep(1)

    print("2. GreenAction (rotate to center, faking object on the right)...")
    GreenAction((250, 120))  # object at x=250, right of center
    time.sleep(1)
    stop_robot()
    print("   done")
    time.sleep(1)

    print("3. BlueAction (strafe to center, faking object on the left)...")
    BlueAction((50, 120))  # object at x=50, left of center
    time.sleep(1)
    stop_robot()
    print("   done")
    time.sleep(1)

    print("4. RedAction (rotate 180)...")
    RedAction()
    print("   done")
    print("\nAll actions tested.")
