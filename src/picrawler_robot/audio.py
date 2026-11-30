"""Sortie audio du haut-parleur du Robot HAT.

Par défaut, pygame/SDL envoie le son vers PipeWire (prise casque) et non vers la
carte HifiBerry du haut-parleur du HAT. Forcer le pilote ALSA corrige ce cas
(anomalie A-11, essais du 30 novembre 2026). Aucune configuration système n'est
modifiée : seules des variables d'environnement du processus sont définies.
"""

import os

DEFAULT_VOLUME = 80
MIN_VOLUME = 0
MAX_VOLUME = 100


def configure_audio_driver():
    """Force le pilote ALSA pour le processus courant, avant l'import de robot_hat."""
    os.environ.setdefault("SDL_AUDIODRIVER", "alsa")
    os.environ.setdefault("AUDIODEV", "default")


def clamp_volume(volume):
    """Ramène le volume dans l'intervalle 0 à 100."""
    return max(MIN_VOLUME, min(MAX_VOLUME, int(volume)))


def play_sound(path, volume=DEFAULT_VOLUME):
    """Joue un fichier son sur le haut-parleur du HAT (bloquant)."""
    configure_audio_driver()
    from robot_hat import Music

    level = clamp_volume(volume)
    music = Music()
    music.music_set_volume(level)
    music.sound_play(path, volume=level)
