"""Couche d'accès à la base de données SQLite des contacts.

Un fichier unique « contacts.db » est créé à côté de l'application.
Toutes les requêtes sont paramétrées (jamais de concaténation SQL).
"""

import os
import sqlite3
import sys
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Iterator, List, Optional

def _dossier_base() -> str:
    r"""Détermine un dossier INSCRIPTIBLE pour stocker la base.

    - Application gelée (.exe PyInstaller) : dossier de données utilisateur
      (`%APPDATA%\GestionnaireContacts` sous Windows), car le dossier
      d'installation (Program Files) n'est pas inscriptible sans droits admin.
    - Script Python classique : dossier du fichier source.
    - Exécution sans __file__ (environnements embarqués) : dossier courant.
    """
    if getattr(sys, "frozen", False):
        if os.name == "nt":
            dossier = os.path.join(
                os.environ.get("APPDATA", os.path.expanduser("~")),
                "GestionnaireContacts",
            )
        else:
            dossier = os.path.join(os.path.expanduser("~"),
                                   ".gestionnaire_contacts")
        os.makedirs(dossier, exist_ok=True)
        return dossier
    if "__file__" in globals():
        return os.path.dirname(os.path.abspath(__file__))
    return os.getcwd()


def _dossier_ressources() -> str:
    """Dossier contenant les ressources embarquées (logo...).

    En .exe PyInstaller, les ressources sont décompressées dans `sys._MEIPASS`.
    En Python classique, elles sont à côté du fichier source.
    """
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    if "__file__" in globals():
        return os.path.dirname(os.path.abspath(__file__))
    return os.getcwd()


BASE_DIR = _dossier_base()
DB_PATH = os.path.join(BASE_DIR, "contacts.db")
RESSOURCE_DIR = _dossier_ressources()
LOGO_PATH = os.path.join(RESSOURCE_DIR, "logo", "logo_cndci.png")


@dataclass
class Contact:
    """Un contact tel qu'il est stocké et affiché dans l'application."""

    id: Optional[int] = None
    nom: str = ""
    prenom: str = ""
    telephone: str = ""
    email: str = ""
    entreprise: str = ""
    categorie: str = ""
    notes: str = ""

    @property
    def nom_complet(self) -> str:
        return f"{self.prenom} {self.nom}".strip()


# Schéma de la base : une seule table « contacts ».
_SCHEMA = """
CREATE TABLE IF NOT EXISTS contacts (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nom         TEXT NOT NULL,
    prenom      TEXT NOT NULL DEFAULT '',
    telephone   TEXT NOT NULL DEFAULT '',
    email       TEXT NOT NULL DEFAULT '',
    entreprise  TEXT NOT NULL DEFAULT '',
    categorie   TEXT NOT NULL DEFAULT '',
    notes       TEXT NOT NULL DEFAULT '',
    cree_le     TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);
"""


@contextmanager
def _connexion() -> Iterator[sqlite3.Connection]:
    """Ouvre une connexion, la valide puis la ferme systématiquement."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def initialiser() -> None:
    """Crée la table si besoin et insère des contacts d'exemple au premier lancement."""
    # S'assure que le dossier de la base existe avant d'ouvrir la connexion.
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with _connexion() as conn:
        conn.executescript(_SCHEMA)

        # Des données d'exemple ne sont ajoutées que si la table est vide.
        total = conn.execute("SELECT COUNT(*) FROM contacts").fetchone()[0]
        if total == 0:
            exemples = [
                ("Dupont", "Marie", "06 12 34 56 78", "marie.dupont@exemple.fr",
                 "ACME SARL", "Client", "Contact principal du compte ACME."),
                ("Martin", "Paul", "07 98 76 54 32", "paul.martin@exemple.fr",
                 "Fournisseur Pro", "Fournisseur", "Factures mensuelles en fin de mois."),
                ("Bernard", "Sophie", "05 55 00 11 22", "sophie.bernard@exemple.fr",
                 "CNDCI", "Collègue", "Service formation."),
                ("Petit", "Lucas", "06 44 55 66 77", "lucas.petit@exemple.fr",
                 "Freelance Design", "Prestataire", "Graphiste, disponible le lundi."),
                ("Moreau", "Camille", "06 00 11 22 33", "camille.moreau@exemple.fr",
                 "Assurance Plus", "Client", "Renouvellement en mars."),
            ]
            conn.executemany(
                """INSERT INTO contacts
                   (nom, prenom, telephone, email, entreprise, categorie, notes)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                exemples,
            )


def _ligne_vers_contact(row: sqlite3.Row) -> Contact:
    """Convertit une ligne SQLite en objet Contact."""
    return Contact(
        id=row["id"],
        nom=row["nom"],
        prenom=row["prenom"],
        telephone=row["telephone"],
        email=row["email"],
        entreprise=row["entreprise"],
        categorie=row["categorie"],
        notes=row["notes"],
    )


def lister_contacts(recherche: str = "") -> List[Contact]:
    """Renvoie les contacts, filtrés par un texte libre si fourni.

    La recherche porte sur le nom, le prénom, le téléphone, l'email,
    l'entreprise et la catégorie. Insensible à la casse.
    """
    requete = "SELECT * FROM contacts"
    params: List[str] = []
    if recherche and recherche.strip():
        motif = f"%{recherche.strip()}%"
        requete += """ WHERE nom LIKE ? OR prenom LIKE ? OR telephone LIKE ?
                           OR email LIKE ? OR entreprise LIKE ? OR categorie LIKE ?"""
        params = [motif] * 6
    requete += " ORDER BY nom COLLATE NOCASE, prenom COLLATE NOCASE"

    with _connexion() as conn:
        return [_ligne_vers_contact(r) for r in conn.execute(requete, params)]


def ajouter_contact(contact: Contact) -> int:
    """Insère un nouveau contact et renvoie son identifiant."""
    with _connexion() as conn:
        curseur = conn.execute(
            """INSERT INTO contacts
               (nom, prenom, telephone, email, entreprise, categorie, notes)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (contact.nom, contact.prenom, contact.telephone, contact.email,
             contact.entreprise, contact.categorie, contact.notes),
        )
        return curseur.lastrowid


def modifier_contact(contact: Contact) -> None:
    """Met à jour un contact existant (son id doit être renseigné)."""
    if contact.id is None:
        raise ValueError("Impossible de modifier un contact sans identifiant.")
    with _connexion() as conn:
        conn.execute(
            """UPDATE contacts SET nom = ?, prenom = ?, telephone = ?, email = ?,
                      entreprise = ?, categorie = ?, notes = ?
               WHERE id = ?""",
            (contact.nom, contact.prenom, contact.telephone, contact.email,
             contact.entreprise, contact.categorie, contact.notes, contact.id),
        )


def supprimer_contact(identifiant: int) -> None:
    """Supprime définitivement un contact."""
    with _connexion() as conn:
        conn.execute("DELETE FROM contacts WHERE id = ?", (identifiant,))


def compter_contacts() -> int:
    """Renvoie le nombre total de contacts."""
    with _connexion() as conn:
        return conn.execute("SELECT COUNT(*) FROM contacts").fetchone()[0]
