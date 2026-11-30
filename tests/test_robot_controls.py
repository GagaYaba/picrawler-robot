import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from picrawler_robot import audio, walk
from picrawler_robot import keyboard_control as kc


class FakeMoveList:
    angle = 30


class FakeCrawler:
    def __init__(self):
        self.move_list = FakeMoveList()
        self.calls = []

    def do_action(self, action, step, speed):
        self.calls.append((action, step, speed, self.move_list.angle))

    def do_step(self, name, speed):
        self.calls.append((name, speed))


class AudioTests(unittest.TestCase):
    def test_volume_is_clamped(self):
        self.assertEqual(audio.clamp_volume(150), 100)
        self.assertEqual(audio.clamp_volume(-5), 0)
        self.assertEqual(audio.clamp_volume(80), 80)

    def test_alsa_driver_is_forced_without_overriding(self):
        for name in ("SDL_AUDIODRIVER", "AUDIODEV"):
            os.environ.pop(name, None)
        audio.configure_audio_driver()
        self.assertEqual(os.environ["SDL_AUDIODRIVER"], "alsa")
        os.environ["SDL_AUDIODRIVER"] = "pulse"
        audio.configure_audio_driver()
        self.assertEqual(os.environ["SDL_AUDIODRIVER"], "pulse")
        for name in ("SDL_AUDIODRIVER", "AUDIODEV"):
            os.environ.pop(name, None)


class WalkPlanTests(unittest.TestCase):
    def test_ten_steps_turn_once_after_fifth(self):
        plan = walk.build_plan(10, 5, 4)
        self.assertEqual(len(plan), 11)
        self.assertEqual(plan[5], (walk.TURN_LEFT, 4))
        self.assertEqual([a for a, _ in plan].count(walk.TURN_LEFT), 1)

    def test_no_turn_after_last_step(self):
        plan = walk.build_plan(5, 5, 4)
        self.assertEqual(plan, [(walk.FORWARD, None)] * 5)

    def test_correction_can_be_disabled(self):
        plan = walk.build_plan(10, 0, 4)
        self.assertTrue(all(a == walk.FORWARD for a, _ in plan))

    def test_angle_is_bounded(self):
        self.assertEqual(walk.build_plan(10, 5, 99)[5][1], walk.MAX_ANGLE)
        self.assertEqual(walk.build_plan(10, 5, 0)[5][1], walk.MIN_ANGLE)

    def test_invalid_steps(self):
        with self.assertRaises(ValueError):
            walk.build_plan(0)


class WalkRunTests(unittest.TestCase):
    def test_run_restores_angle_and_sits(self):
        crawler = FakeCrawler()
        walk.run_plan(
            crawler, walk.build_plan(10, 5, 4), speed=70, sleep=lambda s: None
        )
        turns = [c for c in crawler.calls if c[0] == walk.TURN_LEFT]
        self.assertEqual(turns, [(walk.TURN_LEFT, 1, 70, 4)])
        self.assertEqual(crawler.move_list.angle, 30)
        self.assertEqual(crawler.calls[-1], ("sit", 40))

    def test_run_sits_after_error(self):
        crawler = FakeCrawler()

        def boom(action, step, speed):
            raise RuntimeError("servo")

        crawler.do_action = boom
        with self.assertRaises(RuntimeError):
            walk.run_plan(crawler, walk.build_plan(2), sleep=lambda s: None)
        self.assertEqual(crawler.calls[-1], ("sit", 40))

    def test_speed_is_bounded(self):
        crawler = FakeCrawler()
        walk.run_plan(crawler, walk.build_plan(1), speed=500, sleep=lambda s: None)
        self.assertEqual(crawler.calls[0][2], walk.MAX_SPEED)


class KeyboardTests(unittest.TestCase):
    def test_zqsd_mapping_and_uppercase(self):
        self.assertEqual(kc.handle_key("z", 70).action, "forward")
        self.assertEqual(kc.handle_key("S", 70).action, "backward")
        self.assertEqual(kc.handle_key("q", 70).action, "turn left")
        self.assertEqual(kc.handle_key("D", 70).action, "turn right")

    def test_qwerty_keys_are_ignored(self):
        self.assertIsNone(kc.handle_key("w", 70).action)
        self.assertIsNone(kc.handle_key("a", 70).action)

    def test_speed_bounds(self):
        self.assertEqual(kc.handle_key("+", 90).speed, 90)
        self.assertEqual(kc.handle_key("-", 50).speed, 50)
        self.assertEqual(kc.handle_key("]", 70).speed, 75)
        self.assertEqual(kc.handle_key("[", 70).speed, 65)

    def test_ctrl_c_quits(self):
        self.assertTrue(kc.handle_key(kc.CTRL_C, 70).quit)

    def test_turn_angle_variant(self):
        self.assertEqual(kc.action_for("turn left", 10), "turn left angle")
        self.assertEqual(kc.action_for("turn left", None), "turn left")
        self.assertEqual(kc.action_for("forward", 10), "forward")

    def test_run_loop_moves_then_sits(self):
        crawler = FakeCrawler()
        keys = iter(["z", "+", "q", kc.CTRL_C])
        kc.run(crawler, lambda: next(keys), sleep=lambda s: None, out=lambda m: None)
        self.assertEqual(crawler.calls[0][:3], ("forward", 1, 70))
        self.assertEqual(crawler.calls[1][:3], ("turn left", 1, 75))
        self.assertEqual(crawler.calls[-1], ("sit", 40))

    def test_run_loop_sets_and_restores_turn_angle(self):
        crawler = FakeCrawler()
        keys = iter(["q", kc.CTRL_C])
        kc.run(
            crawler,
            lambda: next(keys),
            turn_angle=10,
            sleep=lambda s: None,
            out=lambda m: None,
        )
        self.assertEqual(crawler.calls[0], ("turn left angle", 1, 70, 10))
        self.assertEqual(crawler.move_list.angle, 30)


if __name__ == "__main__":
    unittest.main()
