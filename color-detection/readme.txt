CS 4397 - Project 1: Rudimentary RTOS for the RASPBOT
======================================================

Overview
--------
This project implements a simple round-robin RTOS for the Yahboom RASPBOT v2.
The robot uses its camera to detect large colored cards (red, green, blue)
held in front of it, and performs a different behavior for each command color.
Motion is produced with the RASPBOT's mecanum wheels so the robot can spin
in place and strafe sideways without turning its body.


File Layout
-----------
main.py         - Entry point. Opens the camera, runs StartupAction once,
                  then drives the round-robin scheduler loop.
startup.py      - StartupAction()  : 360-degree spin on boot.
                  TimerCheck()     : safety timeout that kills the program
                                     after ~20 seconds of runtime.
vision.py       - ColorCounter(image)       : counts red/green/blue pixels
                                              using HSV thresholding.
                  ColorLocator(counts,image): returns the dominant color and
                                              the centroid (cx, cy) of its
                                              pixels, or (None, None) if no
                                              color passes the detection
                                              threshold (idle).
actions.py      - IdleAction()              : stop all motors.
                  GreenAction(p_vector)     : rotate body in place until
                                              object is horizontally centered.
                  BlueAction(p_vector)      : strafe sideways until object is
                                              horizontally centered.
                  RedAction()               : rotate ~180 degrees in place.
requirements.txt- Python package versions used on the Pi.
lib/            - McLumk_Wheel_Sports.py : mecanum wheel helper functions
                                           (rotate_left/right, move_left/right,
                                           stop_robot, etc.) provided by
                                           Yahboom.
raspbot/        - Yahboom RASPBOT library (Raspbot_Lib, HSV_Config, etc.).


RTOS / Scheduler Design
-----------------------
StartupAction() runs exactly once at boot to confirm that motors and power
are working (the robot spins 360 degrees in place).

After that, main.py enters a round-robin loop that cycles through these
tasks on every iteration, in this fixed order:

    1. TimerCheck()                    - safety watchdog
    2. cap.read()                      - grab a camera frame
    3. ColorCounter(frame)             - count r/g/b pixels
    4. ColorLocator(counts, frame)     - find dominant color centroid
    5. Dispatch action:
         color is None   -> IdleAction()
         color == green  -> GreenAction(pos)
         color == blue   -> BlueAction(pos)
         color == red    -> RedAction()   (with a 3 second cooldown so the
                                           robot does not repeatedly spin if
                                           the card is still visible after
                                           the 180 turn)

Communication between tasks is done only through arguments and return values
(no globals beyond simple timing state), as required by the assignment.


Color Detection Notes
---------------------
All thresholds live in vision.py (COLOR_HSV dictionary). OpenCV HSV uses
H=0-180, S=0-255, V=0-255. The current ranges are calibrated for the
plastic red/green/blue cards used in lab. If lighting changes, re-run
`python3 vision.py` standalone: it prints the center-pixel HSV and the
detected region's HSV min/max every 0.3 s for 10 s, which is enough to
pick new ranges.

MIN_PIXEL_THRESHOLD in vision.py is the "idle" cutoff - if no color has
at least this many matching pixels, ColorLocator returns (None, None) and
the scheduler calls IdleAction().


How to Run
----------
1. Copy the project onto the Raspberry Pi on the RASPBOT:

       scp -r <path to cs4397-project> pi@192.168.1.11:~

2. SSH into the Pi:

       ssh pi@192.168.1.11

3. Install dependencies (only needed once):

       cd cs4397-project
       pip install -r requirements.txt

4. Make sure no other program is using the camera or motors. If the Yahboom
   auto-start service is running, stop it first:

       sudo bash raspbot/killprocess.sh

5. Run the main program:

       python main.py

   The robot will spin 360 degrees, then begin scanning for colored cards.
   Hold a green, blue, or red card in front of the camera to trigger the
   corresponding behavior. With no card visible, the robot sits idle.

6. To stop early, press Ctrl+C. The program will stop the motors, release
   the camera, and exit cleanly. Otherwise it will automatically shut down
   after the 20-second safety timeout in TimerCheck().


Testing Individual Tasks
------------------------
Each module has a standalone test harness under `if __name__ == "__main__"`:

    python startup.py   # tests StartupAction then TimerCheck with 3s timeout
    python vision.py    # prints detected colors and HSV values for 10s
    python actions.py   # runs IdleAction / GreenAction / BlueAction /
                         # RedAction in sequence with short pauses


Tunable Parameters
------------------
startup.py : spin_time           (~360 degree spin duration)
             timeout             (safety shutdown, default 20s)
actions.py : IMAGE_CENTER_X      (160 for a 320-wide frame)
             DEADZONE            (how close to center counts as centered)
             SPEED               (motor speed for all actions)
             RedAction spin_time (~180 degree spin duration)
vision.py  : COLOR_HSV ranges
             MIN_PIXEL_THRESHOLD (idle cutoff)
main.py    : RED_COOLDOWN        (ignore red for N seconds after a red spin)
