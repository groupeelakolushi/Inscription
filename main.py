"""Point d'entrée du gestionnaire de contacts.

Lance le logiciel : initialise la base SQLite puis ouvre l'interface graphique.
Sous Windows, ce script est empaqueté en .exe (voir README.md).
"""

import sys

import database
import interface


def main() -> None:
    """Initialise la base puis démarre l'interface graphique."""
    try:
        database.initialiser()
    except Exception as erreur:  # noqa: BLE001 - message clair à l'utilisateur
        # Affiche un message même si l'interface n'est pas encore prête.
        from tkinter import messagebox
        messagebox.showerror(
            "Erreur de base de données",
            f"Impossible d'initialiser la base de données :\n{erreur}",
        )
        sys.exit(1)

    application = interface.ApplicationContacts()
    application.mainloop()


if __name__ == "__main__":
    main()
