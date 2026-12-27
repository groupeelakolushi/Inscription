"""Export de la liste des contacts vers un fichier Excel (.xlsx).

Utilise la bibliothèque « openpyxl ». Si elle n'est pas installée,
un message clair est renvoyé pour guider l'utilisateur.
"""

from typing import List

from database import Contact

# Colonnes exportées : (titre dans Excel, attribut du Contact)
_COLONNES = [
    ("Nom", "nom"),
    ("Prénom", "prenom"),
    ("Téléphone", "telephone"),
    ("Email", "email"),
    ("Entreprise", "entreprise"),
    ("Catégorie", "categorie"),
    ("Notes", "notes"),
]


def exporter_vers_excel(contacts: List[Contact], chemin: str) -> None:
    """Écrit les contacts dans un fichier .xlsx mis en forme.

    Lève ImportError si openpyxl est absent, et OSError en cas de
    problème d'écriture du fichier.
    """
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill
        from openpyxl.utils import get_column_letter
    except ImportError as erreur:
        raise ImportError(
            "Le module openpyxl est nécessaire pour l'export Excel.\n"
            "Installez-le avec :  pip install openpyxl"
        ) from erreur

    classeur = Workbook()
    feuille = classeur.active
    feuille.title = "Contacts"

    # En-têtes en gras sur fond coloré.
    entete_fond = PatternFill("solid", fgColor="1F4E78")
    entete_police = Font(bold=True, color="FFFFFF")
    for col_index, (titre, _) in enumerate(_COLONNES, start=1):
        cellule = feuille.cell(row=1, column=col_index, value=titre)
        cellule.font = entete_police
        cellule.fill = entete_fond
        cellule.alignment = Alignment(horizontal="center", vertical="center")

    # Lignes de données.
    for ligne_index, contact in enumerate(contacts, start=2):
        for col_index, (_, attribut) in enumerate(_COLONNES, start=1):
            feuille.cell(row=ligne_index, column=col_index,
                         value=getattr(contact, attribut, ""))

    # Ajustement simple de la largeur des colonnes.
    for col_index, (titre, _) in enumerate(_COLONNES, start=1):
        lettre = get_column_letter(col_index)
        longueur_max = len(titre)
        for ligne_index in range(2, feuille.max_row + 1):
            valeur = feuille.cell(row=ligne_index, column=col_index).value
            if valeur:
                longueur_max = max(longueur_max, len(str(valeur)))
        feuille.column_dimensions[lettre].width = min(longueur_max + 2, 50)

    # Fige la première ligne et active le filtre automatique.
    feuille.freeze_panes = "A2"
    feuille.auto_filter.ref = feuille.dimensions

    classeur.save(chemin)
