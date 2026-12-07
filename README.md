# picrawler-robot

Programmes liés au robot SunFounder PiCrawler (Raspberry Pi 4) : outils côté PC pour le piloter,
et plus tard le code qui tourne sur le Pi. Ce dépôt est un sous-module de [picrawler-control](https://github.com/GagaYaba/picrawler-control). L'API de pilotage est dans [picrawler-backend](https://github.com/GagaYaba/picrawler-backend).

## Outils WiFi (`tools/wifi/`)

| Fichier | Rôle |
|---|---|
| `wifi_check.py` | Compare le WiFi du PC et celui du robot, en lecture seule. `--tutorial` affiche la procédure d'ajout d'un nouveau réseau. |
| `wifi_tutorial.py` | Texte de la procédure, affiché par `wifi_check.py --tutorial`. |

Prérequis : Python 3, client SSH avec une clé configurée pour `pi`, NetworkManager sur le Pi.

```
cd tools/wifi
python wifi_check.py --host picrawler.local
```

Les outils n'écrivent rien sur le robot et ne demandent aucun mot de passe. L'ajout d'un réseau se fait à la main, en suivant le tutoriel : partage de connexion du téléphone, session SSH, enregistrement du profil avec saisie du mot de passe sans affichage, bascule avec retour automatique.

Limites : le PC et le robot doivent être sur le même réseau. Les WiFi avec identifiant personnel (WPA-Enterprise) ou portail de connexion ne sont pas couverts.

## Programme du robot (`src/picrawler_robot/`)

À exécuter sur le Raspberry Pi avec `sudo` (la calibration est lue dans `/root/.config/`).

| Module | Rôle |
|---|---|
| `audio.py` | Force le pilote ALSA pour pygame (sortie sur le haut-parleur du HAT et non sur la prise casque) et fixe le volume à 80 par défaut (anomalie A-11). |
| `walk.py` | Marche avec correction de dérive : virage gauche de 4 tous les 5 pas, jamais après le dernier pas (anomalie A-22). L'angle de virage est écrit sur `crawler.move_list.angle` puis restauré. |
| `keyboard_control.py` | Pilotage clavier : Z avant, S arrière, Q gauche, D droite, `+` et `-` pour la vitesse (50 à 90), Ctrl+C quitte en position assise. `--turn-angle N` réduit l'amplitude des virages. |

```
sudo python3 -m picrawler_robot.walk --steps 10
sudo python3 -m picrawler_robot.keyboard_control
```

Le dossier `src` doit être dans `PYTHONPATH` (`cd src` avant de lancer).

Ces scripts sont des outils d'essai : ils pilotent le robot directement, sans passer par `SafeRobot` du backend, et leurs plages de vitesse (jusqu'à 90) dépassent celles de `SafeRobot` (20 à 70). Ils se lancent robot sous les yeux, batterie relevée avant. L'intégration au backend est `[À DÉCIDER]`.

Limites : réglage de la correction établi sur 3 essais, mesures manuelles approximatives (scotch et mètre), sur parquet ; la rotation réelle d'un virage n'est mesurée que visuellement (30 donne environ 20 à 30°). Les modules sont testés avec un faux robot, sans matériel ; l'essai réel de ces modules sur le Pi est `[À RÉALISER]`.

## Tests

```
python -m unittest discover -s tests
```

Les tests (26) utilisent un faux robot et ne demandent aucun matériel. Ils couvrent le volume audio, le plan de marche, les commandes clavier, la lecture des sorties `netsh` et `nmcli`, le verdict de comparaison WiFi et le contenu du tutoriel (aucun secret dans les commandes). La lecture WiFi sur le robot réel a été vérifiée à la main.

## Branches

La branche par défaut affichée par GitHub est `main` ; le développement se fait sur `develop`. Les branches de travail (`feat/`, `fix/`, `docs/`…) partent de `develop` et sont fusionnées par pull request.
