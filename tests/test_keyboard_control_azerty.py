import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pi", "examples"))
import keyboard_control_azerty as k  # noqa: E402


class KeyMappingTests(unittest.TestCase):
    def test_azerty_keys_map_to_movements(self):
        self.assertEqual(k.KEY_ACTIONS["z"], "forward")
        self.assertEqual(k.KEY_ACTIONS["q"], "turn left")
        self.assertEqual(k.KEY_ACTIONS["s"], "backward")
        self.assertEqual(k.KEY_ACTIONS["d"], "turn right")

    def test_qwerty_keys_are_not_mapped(self):
        self.assertNotIn("w", k.KEY_ACTIONS)
        self.assertNotIn("a", k.KEY_ACTIONS)


class SpeedTests(unittest.TestCase):
    def test_speed_increases_and_decreases_by_one_step(self):
        self.assertEqual(k.next_speed(70, "+"), 75)
        self.assertEqual(k.next_speed(70, "]"), 75)
        self.assertEqual(k.next_speed(70, "-"), 65)
        self.assertEqual(k.next_speed(70, "["), 65)

    def test_speed_is_bounded(self):
        self.assertEqual(k.next_speed(k.SPEED_MAX, "+"), k.SPEED_MAX)
        self.assertEqual(k.next_speed(k.SPEED_MIN, "-"), k.SPEED_MIN)

    def test_other_keys_keep_speed(self):
        self.assertEqual(k.next_speed(70, " "), 70)


if __name__ == "__main__":
    unittest.main()
