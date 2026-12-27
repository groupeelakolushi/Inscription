#!/bin/sh
# Atelier CNDCI : lancement du projet. Dans un terminal ouvert dans ce dossier : sh lancer.sh
cd "$(dirname "$0")" || exit 1
command -v python3 >/dev/null 2>&1 || { echo "Python 3 est introuvable. Installez-le : https://www.python.org/downloads/"; exit 1; }
python3 "main.py"
