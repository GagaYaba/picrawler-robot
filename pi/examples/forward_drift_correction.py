"""Forward walk with a periodic corrective left turn (drift compensation test).

Without correction the PiCrawler drifts to the right while walking forward.
This script walks STEPS forward steps and inserts a 'turn left angle' cycle
every CORRECT_EVERY steps, but never after the last step.

IMPORTANT: the turn amplitude is read from ``crawler.move_list.angle``
(library default: 30). Setting ``crawler.angle`` has no effect.

Measured on 2026-11-30 on a wooden floor (3 runs per setting, 10 steps,
speed 70, about 65-70 cm walked, manual measurements):
  angle 30 -> mean lateral offset 20.2 cm (left)
  angle 6  -> mean lateral offset 3.3 cm
  angle 4  -> mean lateral offset 2.9 cm (4 and 6 are not distinguishable)

Run on the Pi with the robot on a flat, clear surface (about 70 cm free):

    python3 forward_drift_correction.py
"""
from time import sleep

SPEED = 70
STEPS = 10
CORRECT_EVERY = 5   # forward steps between corrective turns
CORRECT_ANGLE = 4   # value of move_list.angle used for the corrective turn
PAUSE = 0.25        # delay after each action, limits current spikes


def build_plan(steps, correct_every):
    """Return the ordered list of actions: forward steps with corrective turns in between."""
    plan = []
    for i in range(1, steps + 1):
        plan.append("forward")
        if correct_every and i % correct_every == 0 and i < steps:
            plan.append("turn left angle")
    return plan


def main():
    from picrawler import Picrawler

    crawler = Picrawler()
    crawler.move_list.angle = CORRECT_ANGLE
    try:
        for action in build_plan(STEPS, CORRECT_EVERY):
            crawler.do_action(action, 1, SPEED)
            sleep(PAUSE)
    finally:
        crawler.do_step("sit", 40)
        sleep(1)


if __name__ == "__main__":
    main()
