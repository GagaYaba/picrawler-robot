"""Marche en ligne droite avec correction de la dérive.

La marche native dérive vers la droite (mesure du 7 novembre 2026 : 5,8° sur 5 pas).
La correction insère un virage gauche de faible amplitude tous les N pas.

L'amplitude d'un virage dépend de ``crawler.move_list.angle`` (30 par défaut, soit
environ 20 à 30° de rotation, mesure visuelle du 30 novembre 2026). Écrire
``crawler.angle`` n'a aucun effet : l'attribut est lu sur ``move_list``.

Réglage retenu : un virage de 4 tous les 5 pas (déport moyen d'environ 3 cm sur
65 cm, 3 essais, mesures manuelles approximatives).
"""

import argparse
import time

DEFAULT_SPEED = 70
PAUSE_SECONDS = 0.25
DEFAULT_STEPS = 10
DEFAULT_CORRECT_EVERY = 5
DEFAULT_CORRECT_ANGLE = 4
MIN_ANGLE = 1
MAX_ANGLE = 30
MIN_SPEED = 20
MAX_SPEED = 90

FORWARD = "forward"
TURN_LEFT = "turn left angle"


def clamp(value, low, high):
    return max(low, min(high, value))


def build_plan(
    steps, correct_every=DEFAULT_CORRECT_EVERY, correct_angle=DEFAULT_CORRECT_ANGLE
):
    """Liste ordonnée de (action, angle) : un virage suit chaque série complète de pas,
    sauf après le dernier pas (un virage final fausserait le cap d'arrivée)."""
    if steps < 1:
        raise ValueError("steps must be at least 1")
    angle = clamp(int(correct_angle), MIN_ANGLE, MAX_ANGLE)
    plan = []
    for index in range(1, steps + 1):
        plan.append((FORWARD, None))
        if correct_every > 0 and index % correct_every == 0 and index < steps:
            plan.append((TURN_LEFT, angle))
    return plan


def run_plan(crawler, plan, speed=DEFAULT_SPEED, pause=PAUSE_SECONDS, sleep=time.sleep):
    """Exécute le plan, restaure l'angle de virage d'origine et assoit le robot."""
    speed = clamp(int(speed), MIN_SPEED, MAX_SPEED)
    previous_angle = crawler.move_list.angle
    try:
        for action, angle in plan:
            if angle is not None:
                crawler.move_list.angle = angle
            crawler.do_action(action, 1, speed)
            sleep(pause)
    finally:
        crawler.move_list.angle = previous_angle
        crawler.do_step("sit", 40)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Marche avec correction de dérive.")
    parser.add_argument("--steps", type=int, default=DEFAULT_STEPS)
    parser.add_argument(
        "--correct-every",
        type=int,
        default=DEFAULT_CORRECT_EVERY,
        help="0 désactive la correction",
    )
    parser.add_argument("--correct-angle", type=int, default=DEFAULT_CORRECT_ANGLE)
    parser.add_argument("--speed", type=int, default=DEFAULT_SPEED)
    args = parser.parse_args(argv)

    from picrawler import Picrawler

    plan = build_plan(args.steps, args.correct_every, args.correct_angle)
    run_plan(Picrawler(), plan, speed=args.speed)


if __name__ == "__main__":
    main()
