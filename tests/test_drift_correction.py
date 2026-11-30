import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pi", "examples"))
import forward_drift_correction as d  # noqa: E402
import turn_angle_test as t  # noqa: E402


class BuildPlanTests(unittest.TestCase):
    def test_ten_steps_with_one_turn_in_the_middle(self):
        plan = d.build_plan(10, 5)
        self.assertEqual(plan.count("forward"), 10)
        self.assertEqual(plan.count("turn left angle"), 1)
        self.assertEqual(plan[5], "turn left angle")

    def test_no_turn_after_the_last_step(self):
        self.assertEqual(d.build_plan(5, 5)[-1], "forward")
        self.assertEqual(d.build_plan(10, 5)[-1], "forward")

    def test_no_correction_when_disabled(self):
        self.assertEqual(d.build_plan(10, 0), ["forward"] * 10)
        self.assertEqual(d.build_plan(10, 100), ["forward"] * 10)

    def test_default_settings_are_bounded(self):
        self.assertLessEqual(d.STEPS, 20)
        self.assertGreater(d.CORRECT_ANGLE, 0)
        self.assertLess(d.CORRECT_ANGLE, 30)


class TurnArgsTests(unittest.TestCase):
    def test_defaults(self):
        self.assertEqual(t.parse_args(["x"]), (30.0, 1))

    def test_custom_values(self):
        self.assertEqual(t.parse_args(["x", "10", "3"]), (10.0, 3))

    def test_out_of_range_values_are_rejected(self):
        for argv in (["x", "0"], ["x", "120"], ["x", "10", "0"], ["x", "10", "50"]):
            with self.assertRaises(ValueError):
                t.parse_args(argv)


if __name__ == "__main__":
    unittest.main()
