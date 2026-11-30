"""Keyboard control for the PiCrawler with ZQSD keys (AZERTY layout).

Derived from the SunFounder example 2_keyboard_control.py (W/A/S/D -> Z/Q/S/D).
Run on the Pi, in a terminal, with the robot on a flat and clear surface:

    python3 keyboard_control_azerty.py

Keys: Z forward, Q turn left, S backward, D turn right,
+ / ] faster, - / [ slower, space does nothing, Ctrl+C quits and sits down.
"""
from time import sleep

SPEED_MIN = 50
SPEED_MAX = 90
SPEED_START = 70
SPEED_STEP = 5
STEP = 1            # action steps per key press
ACTION_GAP = 0.25   # delay after each action, limits current spikes

KEY_ACTIONS = {
    "z": "forward",
    "s": "backward",
    "q": "turn left",
    "d": "turn right",
}

MANUAL = """
Keyboard Control - PiCrawler (AZERTY)

Movement:
  Z: Forward
  Q: Turn left
  S: Backward
  D: Turn right

Speed Control:
  + / ] : Increase speed
  - / [ : Decrease speed

Other:
  Space  : Stop (no action)
  Ctrl+C : Quit (auto sit)
"""


def clamp(value, min_value, max_value):
    """Limit value within a specified range."""
    return max(min_value, min(max_value, value))


def next_speed(speed, key):
    """Return the speed after a speed key press, bounded to the allowed range."""
    if key in ("+", "]"):
        return clamp(speed + SPEED_STEP, SPEED_MIN, SPEED_MAX)
    if key in ("-", "["):
        return clamp(speed - SPEED_STEP, SPEED_MIN, SPEED_MAX)
    return speed


def show_info(speed):
    """Clear the terminal and display the controls."""
    print("\033[H\033[J", end="")
    print(MANUAL)
    print(f"Current speed: {speed}  (range {SPEED_MIN}-{SPEED_MAX})")
    print(f"Action gap: {ACTION_GAP:.2f}s")


def main():
    import readchar
    from picrawler import Picrawler

    crawler = Picrawler()
    speed = SPEED_START
    show_info(speed)
    try:
        while True:
            key = readchar.readkey()
            k = key.lower()
            if key == readchar.key.CTRL_C:
                print("\nQuit.")
                break
            if k in KEY_ACTIONS:
                crawler.do_action(KEY_ACTIONS[k], STEP, speed)
                sleep(ACTION_GAP)
            else:
                speed = next_speed(speed, k)
            show_info(speed)
            sleep(0.02)
    except KeyboardInterrupt:
        print("\nQuit (KeyboardInterrupt).")
    finally:
        try:
            crawler.do_step("sit", clamp(speed, 20, 40))
            sleep(1.0)
        except Exception:
            pass


if __name__ == "__main__":
    main()
