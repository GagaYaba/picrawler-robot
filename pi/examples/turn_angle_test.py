"""Run CYCLES 'turn left angle' cycles with a given move_list.angle, then sit.

Used to measure the real body rotation of one corrective turn.

    python3 turn_angle_test.py [ANGLE] [CYCLES]

ANGLE defaults to 30 (library default) and CYCLES to 1. Measure the heading
before and after (protractor against a straight edge). Visual estimates on
2026-11-30: angle 30 gives about 20-25 degrees per cycle (+/- 10).
Run with the robot on a flat, clear surface, under supervision.
"""
import sys
from time import sleep

SPEED = 70


def parse_args(argv):
    """Return (angle, cycles) from command line arguments, with defaults."""
    angle = float(argv[1]) if len(argv) > 1 else 30.0
    cycles = int(argv[2]) if len(argv) > 2 else 1
    if angle <= 0 or angle > 90:
        raise ValueError("ANGLE must be in ]0, 90]")
    if cycles < 1 or cycles > 10:
        raise ValueError("CYCLES must be between 1 and 10")
    return angle, cycles


def main():
    from picrawler import Picrawler

    angle, cycles = parse_args(sys.argv)
    crawler = Picrawler()
    crawler.move_list.angle = angle
    try:
        for _ in range(cycles):
            crawler.do_action("turn left angle", 1, SPEED)
            sleep(0.25)
    finally:
        crawler.do_step("sit", 40)
        sleep(1)


if __name__ == "__main__":
    main()
