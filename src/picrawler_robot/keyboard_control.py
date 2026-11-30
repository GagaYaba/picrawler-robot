"""Pilotage clavier du robot : commandes principales Z, Q, S, D (disposition AZERTY).

Z avant, S arrière, Q gauche, D droite, + ou ] vitesse plus haute, - ou [ vitesse
plus basse, Ctrl+C quitte avec la position assise. Un pas par touche, 0,25 s de pause.
Programme à lancer avec sudo : la calibration est lue dans /root/.config/.
"""

import argparse
import time
from collections import namedtuple

DEFAULT_SPEED = 70
MIN_SPEED = 50
MAX_SPEED = 90
SPEED_STEP = 5
PAUSE_SECONDS = 0.25
CTRL_C = "\x03"

Command = namedtuple("Command", ["action", "speed", "quit"])

MOVES = {
    "z": "forward",
    "s": "backward",
    "q": "turn left",
    "d": "turn right",
}
FASTER = {"+", "]"}
SLOWER = {"-", "["}


def handle_key(key, speed):
    """Traduit une touche en commande ; la vitesse reste dans l'intervalle 50 à 90."""
    if key == CTRL_C:
        return Command(None, speed, True)
    key = key.lower() if len(key) == 1 else key
    if key in MOVES:
        return Command(MOVES[key], speed, False)
    if key in FASTER:
        return Command(None, min(MAX_SPEED, speed + SPEED_STEP), False)
    if key in SLOWER:
        return Command(None, max(MIN_SPEED, speed - SPEED_STEP), False)
    return Command(None, speed, False)


def action_for(action, turn_angle):
    """Avec un angle réglé, les virages utilisent la variante à amplitude réglable."""
    if turn_angle is not None and action in ("turn left", "turn right"):
        return action + " angle"
    return action


def run(crawler, read_key, turn_angle=None, sleep=time.sleep, out=print):
    """Boucle de pilotage ; assoit toujours le robot à la sortie."""
    speed = DEFAULT_SPEED
    previous_angle = crawler.move_list.angle
    if turn_angle is not None:
        crawler.move_list.angle = turn_angle
    out("Z avant, S arrière, Q gauche, D droite, +/- vitesse, Ctrl+C quitter")
    try:
        while True:
            command = handle_key(read_key(), speed)
            if command.quit:
                break
            if command.speed != speed:
                speed = command.speed
                out(f"vitesse {speed}")
            if command.action:
                crawler.do_action(action_for(command.action, turn_angle), 1, speed)
                sleep(PAUSE_SECONDS)
    except KeyboardInterrupt:
        pass
    finally:
        crawler.move_list.angle = previous_angle
        crawler.do_step("sit", 40)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Pilotage clavier ZQSD.")
    parser.add_argument(
        "--turn-angle",
        type=int,
        default=None,
        help="amplitude des virages (30 par défaut dans la bibliothèque)",
    )
    args = parser.parse_args(argv)

    import readchar
    from picrawler import Picrawler

    run(Picrawler(), readchar.readkey, turn_angle=args.turn_angle)


if __name__ == "__main__":
    main()
