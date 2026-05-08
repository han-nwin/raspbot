# StartupAction, TimerCheck
import time
import sys
sys.path.append('raspbot')
sys.path.append('lib')
from McLumk_Wheel_Sports import rotate_left, stop_robot

def StartupAction():
    """Spin 360 degrees in place to indicate successful initialization."""
    speed = 40
    spin_time = 2.0  # seconds to complete ~360 degrees, tune on real robot
    rotate_left(speed)
    time.sleep(spin_time)
    stop_robot()

# record program start time
_start_time = time.time()

def TimerCheck(timeout=20):
    """Check if execution time exceeds timeout. If so, stop motors and exit."""
    elapsed = time.time() - _start_time
    if elapsed > timeout:
        stop_robot()
        print(f"Safety timeout reached ({elapsed:.1f}s). Shutting down.")
        sys.exit(0)

if __name__ == "__main__":
    print("=== Startup Test ===")
    print("Testing StartupAction: robot should spin 360 degrees...")
    StartupAction()
    print("Spin complete.")
    print()
    print("Testing TimerCheck with 3s timeout...")
    _start_time = time.time()
    while True:
        TimerCheck(timeout=3)
        elapsed = time.time() - _start_time
        print(f"  running... {elapsed:.1f}s")
        time.sleep(0.5)
