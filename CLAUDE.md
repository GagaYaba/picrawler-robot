# picrawler-robot

Code qui tourne sur la Raspberry Pi 4 de PeeWee (Python 3.13) : `src/picrawler_robot/` (audio, marche, clavier).

Vérifier avant de finir :
    python -m unittest discover -s tests

Règles :
- Aucun thread cloud n'agit sur le robot. Les essais se font en local : la candidate lance elle-même tout script de mouvement, robot sous les yeux, batterie relevée avant.
- Les scripts de mouvement se lancent avec `sudo` (calibration dans `/root/.config/.picrawler.config`). L'assistant ne saisit jamais de mot de passe.
- Jamais deux scripts pilotant les servos en même temps.
- Mouvements : uniquement la liste blanche, toujours par `SafeRobot` côté backend.
- Le flux caméra `vilib` n'a pas d'authentification : ne le lancer que le temps d'un test.
- Branches depuis `develop`, commits Conventional Commits en anglais.
- Aucune attribution à un assistant IA dans les commits, les descriptions et les commentaires de PR : pas de Co-Authored-By, Claude-Session, « Requested by » ni « Generated with Claude Code ». Le sujet IA du produit (module IA, assistant embarqué) n'est pas concerné.
