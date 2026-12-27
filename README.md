# Gestionnaire de contacts

Logiciel de bureau (Windows natif) pour gérer une liste de contacts : ajouter,
modifier, supprimer, rechercher et exporter vers Excel. Les données sont
stockées dans une base SQLite locale.

## Objectif

Fournir un outil simple et moderne de gestion de contacts (CRUD) à utiliser
directement sous Windows, sans installation de serveur, avec une sauvegarde
locale dans un fichier `.db` et un export Excel (`.xlsx`).

## Consignes

- Logiciel CRUD pour gérer des contacts.
- Fonctionne sous Windows en natif (exécutable `.exe`).
- Interface graphique moderne.
- Base de données SQLite embarquée.
- Possibilité d'exporter la liste des contacts en Excel.

## Architecture

| Fichier | Rôle |
| --- | --- |
| `main.py` | Point d'entrée : initialise la base puis lance l'interface. |
| `database.py` | Couche SQLite : schéma, accès paramétré (CRUD + recherche + comptage), données d'exemple. |
| `interface.py` | Interface graphique Tkinter/ttk (tableau, recherche, actions, formulaire modal). |
| `export_excel.py` | Export des contacts vers un fichier `.xlsx` (openpyxl, mis en forme). |
| `requirements.txt` | Dépendances (openpyxl, Pillow). |
| `logo/logo_cndci.png` | Logo de l'application (icône de fenêtre + en-tête). |
| `contacts.db` | Base SQLite créée automatiquement au premier lancement (voir « Emplacement de la base »). |

### Données

Base SQLite `contacts.db`, une table `contacts` :

| Colonne | Type | Rôle |
| --- | --- | --- |
| `id` | INTEGER PK | Identifiant auto-incrémenté |
| `nom` | TEXT | Nom (obligatoire) |
| `prenom` | TEXT | Prénom |
| `telephone` | TEXT | Téléphone |
| `email` | TEXT | Email |
| `entreprise` | TEXT | Entreprise |
| `categorie` | TEXT | Catégorie (Client, Fournisseur, etc.) |
| `notes` | TEXT | Notes libres |
| `cree_le` | TEXT | Date de création (horodatage local automatique) |

Au premier lancement, 5 contacts d'exemple sont insérés si la table est vide.

## Lancer le projet

En Python (développement) :

```
pip install -r requirements.txt
python main.py
```

Fabrication de l'application Windows (.exe) et de l'installateur : via l'atelier
(menu ⋮ › « Publier sur GitHub » › « Fabriquer… »), cible `win` / `setup`.

## Décisions

- **Tkinter/ttk** : fourni avec Python, permet un `.exe` léger et autonome sans
  dépendances lourdes ; thème `clam` + styles personnalisés pour un rendu moderne.
- **SQLite** : base fichier unique embarquée, aucune installation ; requêtes
  toujours paramétrées pour éviter les injections SQL.
- **openpyxl** : bibliothèque standard pour générer de vrais fichiers `.xlsx`
  (contrairement à un CSV, ouvre avec Excel sans problème d'encodage).
- **Emplacement de la base** :
  - en `.exe` Windows : `%APPDATA%\GestionnaireContacts\contacts.db` (dossier
    inscriptible ; le dossier d'installation Program Files ne l'est pas) ;
  - en Python : à côté du script source ;
  - repli sur le dossier courant si `__file__` est absent.
- **Logo** : chargé depuis `logo/logo_cndci.png` (embarqué dans l'`.exe` via
  `sys._MEIPASS`), redimensionné avec Pillow, icône de fenêtre + en-tête.
- **Export** : exporte les contacts actuellement filtrés/affichés.

## Historique

- 27/12/2026 — Demande : logiciel CRUD de contacts sous Windows, interface
  moderne, SQLite, export Excel. Réalisé : `database.py`, `interface.py`,
  `export_excel.py`, `main.py`, `requirements.txt`, `README.md`. Vérifié en
  mode Python headless (base + export OK).
- 27/12/2026 — Correction : l'installateur échouait (erreur d'initialisation de
  la base) car la base était créée à côté de l'exécutable dans Program Files
  (non inscriptible). Base déplacée vers `%APPDATA%\GestionnaireContacts`. Ajout
  du logo (`logo/logo_cndci.png`) dans l'interface et comme icône. Pillow ajouté
  aux dépendances. Fabrication Windows relancée.

## Reprendre la main

État : l'application est complète et fonctionnelle.

- Ce qui marche : CRUD complet, recherche, donnée d'exemple, export Excel
  (testés via un script headless ; l'interface Tkinter ne peut pas être
  affichée dans l'atelier navigateur mais s'exécute sous Windows).
- Piège connu : `tkinter` n'existe pas dans l'atelier Pyodide (navigateur) ;
  lancer le projet sur un poste Windows avec Python 3 + `openpyxl` + `Pillow`.
- Piège corrigé : ne jamais écrire la base dans le dossier d'installation ;
  utiliser un dossier utilisateur inscriptible (fait via `%APPDATA%`).
- Reste à faire : retélécharger et réinstaller le nouvel installateur.
