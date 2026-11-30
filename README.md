# picrawler-robot

Programmes liés au robot SunFounder PiCrawler (Raspberry Pi 4) : outils côté PC pour le piloter,
et scripts qui tournent sur le Pi. Ce dépôt est un sous-module de `picrawler-control`.

## Outils WiFi (`tools/wifi/`)

| Fichier | Rôle |
|---|---|
| `wifi_check.py` | Compare le WiFi du PC et celui du robot, en lecture seule. `--tutorial` affiche la procédure d'ajout d'un nouveau réseau. |
| `wifi_widget.py` | Fenêtre (Tkinter) en lecture seule : WiFi du PC, WiFi du robot, réseaux connus du robot, et un écran tutoriel avec les commandes à copier. |
| `wifi_tutorial.py` | Texte de la procédure, partagé par la fenêtre et la ligne de commande. |
| `picrawler_ssh.py` | Lance la connexion SSH et signale d'abord si le robot ne connaît pas le WiFi du PC. |

Prérequis : Python 3 (Tkinter inclus), client SSH avec une clé configurée pour `pi`, NetworkManager sur le Pi.

```
cd tools/wifi
python wifi_widget.py --host picrawler.local
```

Les outils n'écrivent rien sur le robot et ne demandent aucun mot de passe. L'ajout d'un réseau se fait à la main, en suivant le tutoriel : partage de connexion du téléphone, session SSH, enregistrement du profil avec saisie du mot de passe sans affichage, bascule avec retour automatique.

Limites : le PC et le robot doivent être sur le même réseau. Les WiFi avec identifiant personnel (WPA-Enterprise) ou portail de connexion ne sont pas couverts.

## Scripts du Pi (`pi/examples/`)

Scripts à copier dans `~/picrawler/examples/` sur le Pi (bibliothèque `picrawler` de SunFounder installée). Ils déplacent le robot : à lancer robot posé sur une surface plane et dégagée, sous surveillance, main près de l'interrupteur, batterie chargée.

| Fichier | Rôle |
|---|---|
| `keyboard_control_azerty.py` | Pilotage au clavier : Z avancer, Q gauche, S reculer, D droite, `+`/`-` vitesse (50 à 90), Ctrl+C quitte en position assise. Dérivé de `2_keyboard_control.py`. |
| `forward_drift_correction.py` | Marche avant de 10 pas avec un virage correctif à gauche tous les 5 pas (jamais après le dernier), pour compenser la dérive vers la droite. |
| `turn_angle_test.py` | Un ou plusieurs cycles de virage `turn left angle` avec un angle donné, pour mesurer la rotation réelle du corps. |

L'amplitude des virages « angle » se règle par `crawler.move_list.angle` (30 par défaut dans la bibliothèque). Affecter `crawler.angle` n'a aucun effet.

Mesures du 30/11/2026 (parquet, 10 pas, vitesse 70, 3 essais par réglage, ruban et scotch, mesures manuelles approximatives) : angle 30 donne un déport latéral moyen de 20,2 cm ; angle 6, 3,3 cm ; angle 4, 2,9 cm (4 et 6 ne sont pas distinguables avec 3 essais). Le virage seul à angle 30 tourne le robot d'environ 20 à 25° (estimation visuelle).

Son : les exemples SunFounder qui jouent un son avec `pygame` (`robot_hat.Music`) sortent par PipeWire (prise casque) et restent silencieux sur le haut-parleur du Robot HAT. Les lancer avec `SDL_AUDIODRIVER=alsa` envoie le son sur le haut-parleur (carte HifiBerry DAC) ; un volume de 80 a été jugé suffisant.

Caméra : le flux MJPEG de `vilib` (port 9000) n'est protégé par aucune authentification et ne doit pas rester actif sur un réseau partagé.

## Tests

```
python -m unittest discover -s tests
```

Les tests couvrent la lecture des sorties `netsh` et `nmcli`, le verdict de comparaison et le contenu du tutoriel (aucun secret dans les commandes), ainsi que la logique pure des scripts du Pi (correspondance des touches, bornes de vitesse, plan de marche, arguments). Les mouvements, l'interface et la lecture sur le robot réel ont été vérifiés à la main.
