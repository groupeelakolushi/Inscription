"""Interface graphique (Tkinter/ttk) du gestionnaire de contacts.

Interface moderne à deux volets : une barre latérale de recherche/actions
et un tableau des contacts, avec un formulaire d'édition dans une fenêtre
modale pour l'ajout et la modification.
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import List, Optional

import database
import export_excel
from database import Contact

# Palette de couleurs (thème clair et lisible).
COULEUR_FOND = "#f4f6f9"
COULEUR_PRIMAIRE = "#1f4e78"
COULEUR_PRIMAIRE_CLAIR = "#2c6ea8"
COULEUR_DANGER = "#c0392b"
COULEUR_SUCCES = "#27ae60"
COULEUR_TEXTE = "#2c3e50"

# Colonnes affichées dans le tableau : (clé, en-tête, largeur)
_COLONNES_AFFICHAGE = [
    ("nom", "Nom", 130),
    ("prenom", "Prénom", 120),
    ("telephone", "Téléphone", 130),
    ("email", "Email", 210),
    ("entreprise", "Entreprise", 160),
    ("categorie", "Catégorie", 120),
]


class FenetreContact(tk.Toplevel):
    """Fenêtre modale d'ajout / modification d'un contact."""

    def __init__(self, parent: tk.Misc, contact: Optional[Contact] = None):
        super().__init__(parent)
        self.contact = contact or Contact()
        self.resultat: Optional[Contact] = None

        self.title("Modifier un contact" if contact else "Nouveau contact")
        self.configure(bg=COULEUR_FOND)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self._construire_formulaire()
        self.protocol("WM_DELETE_WINDOW", self._annuler)
        self.bind("<Escape>", lambda _e: self._annuler())
        self.bind("<Return>", lambda _e: self._valider())
        self._centrer(parent)

    def _construire_formulaire(self) -> None:
        """Construit le formulaire de saisie."""
        cadre = tk.Frame(self, bg=COULEUR_FOND, padx=24, pady=20)
        cadre.pack(fill="both", expand=True)

        self.champs: dict[str, tk.Entry] = {}
        libelles = [
            ("nom", "Nom *"),
            ("prenom", "Prénom"),
            ("telephone", "Téléphone"),
            ("email", "Email"),
            ("entreprise", "Entreprise"),
            ("categorie", "Catégorie"),
            ("notes", "Notes"),
        ]
        for ligne, (cle, libelle) in enumerate(libelles):
            tk.Label(cadre, text=libelle, bg=COULEUR_FOND, fg=COULEUR_TEXTE,
                     font=("Segoe UI", 10), anchor="w").grid(
                row=ligne, column=0, sticky="w", pady=(0, 6))
            entree = tk.Entry(cadre, font=("Segoe UI", 10), width=34,
                              relief="solid", bd=1)
            entree.insert(0, getattr(self.contact, cle, ""))
            entree.grid(row=ligne, column=1, sticky="ew", pady=(0, 10), padx=(12, 0))
            self.champs[cle] = entree

        cadre.columnconfigure(1, weight=1)

        # Boutons
        barre = tk.Frame(cadre, bg=COULEUR_FOND)
        barre.grid(row=len(libelles), column=0, columnspan=2, sticky="e", pady=(10, 0))
        ttk.Button(barre, text="Annuler", style="Secondaire.TButton",
                   command=self._annuler).pack(side="left", padx=(0, 8))
        ttk.Button(barre, text="Enregistrer", style="Primaire.TButton",
                   command=self._valider).pack(side="left")

    def _centrer(self, parent: tk.Misc) -> None:
        """Centre la fenêtre par rapport à la fenêtre parente."""
        self.update_idletasks()
        largeur, hauteur = self.winfo_width(), self.winfo_height()
        x = parent.winfo_rootx() + (parent.winfo_width() - largeur) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - hauteur) // 2
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")

    def _valider(self) -> None:
        """Valide le formulaire et ferme la fenêtre si tout est correct."""
        valeurs = {cle: entree.get().strip() for cle, entree in self.champs.items()}
        if not valeurs["nom"]:
            messagebox.showwarning("Champ obligatoire",
                                   "Le nom est obligatoire.", parent=self)
            self.champs["nom"].focus_set()
            return
        email = valeurs["email"]
        if email and "@" not in email:
            messagebox.showwarning("Email invalide",
                                   "L'adresse email ne semble pas valide.", parent=self)
            self.champs["email"].focus_set()
            return

        resultat = Contact(id=self.contact.id, **valeurs)
        self.resultat = resultat
        self.destroy()

    def _annuler(self) -> None:
        self.resultat = None
        self.destroy()


class ApplicationContacts(tk.Tk):
    """Fenêtre principale du gestionnaire de contacts."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Gestionnaire de contacts")
        self.geometry("1000x600")
        self.minsize(820, 480)
        self.configure(bg=COULEUR_FOND)

        # Identifiant du contact actuellement sélectionné dans le tableau.
        self._id_selection: Optional[int] = None

        # Logo de l'application (image PNG embarquée) : icône de fenêtre + en-tête.
        self._image_logo = self._charger_logo(48)
        if self._image_logo is not None:
            try:
                self.iconphoto(True, self._image_logo)
            except tk.TclError:
                pass  # icône non supportée par le système : on continue

        self._configurer_styles()
        self._construire_interface()
        self._rafraichir()

    def _charger_logo(self, taille: int) -> Optional["tk.PhotoImage"]:
        """Charge et redimensionne le logo de l'application.

        Renvoie None si le logo ou le module Pillow est indisponible :
        l'application reste utilisable sans le logo.
        """
        if not os.path.isfile(database.LOGO_PATH):
            return None
        try:
            from PIL import Image, ImageTk  # Pillow (redimensionnement propre)
            image = Image.open(database.LOGO_PATH).convert("RGBA")
            image.thumbnail((taille, taille))
            return ImageTk.PhotoImage(image, master=self)
        except Exception:
            # Repli : Tkinter peut afficher un PNG sans redimensionnement.
            try:
                return tk.PhotoImage(file=database.LOGO_PATH, master=self)
            except Exception:
                return None

    def _configurer_styles(self) -> None:
        """Applique un thème ttk moderne et des styles personnalisés."""
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Primaire.TButton", font=("Segoe UI", 10, "bold"),
                        foreground="white", background=COULEUR_PRIMAIRE,
                        padding=(14, 8), borderwidth=0)
        style.map("Primaire.TButton",
                  background=[("active", COULEUR_PRIMAIRE_CLAIR)])

        style.configure("Secondaire.TButton", font=("Segoe UI", 10),
                        padding=(12, 8))
        style.configure("Danger.TButton", font=("Segoe UI", 10),
                        foreground="white", background=COULEUR_DANGER,
                        padding=(12, 8), borderwidth=0)
        style.map("Danger.TButton", background=[("active", "#e74c3c")])

        style.configure("Treeview", font=("Segoe UI", 10), rowheight=28,
                        background="white", fieldbackground="white",
                        foreground=COULEUR_TEXTE)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                        background=COULEUR_PRIMAIRE, foreground="white")
        style.map("Treeview.Heading", background=[("active", COULEUR_PRIMAIRE_CLAIR)])
        style.map("Treeview", background=[("selected", COULEUR_PRIMAIRE_CLAIR)],
                  foreground=[("selected", "white")])

    def _construire_interface(self) -> None:
        """Assemble les deux volets de l'application."""
        # --- Barre supérieure de titre ---
        entete = tk.Frame(self, bg=COULEUR_PRIMAIRE, height=64)
        entete.pack(fill="x")
        entete.pack_propagate(False)
        if self._image_logo is not None:
            tk.Label(entete, image=self._image_logo, bg=COULEUR_PRIMAIRE).pack(
                side="left", padx=(24, 12), pady=8)
        tk.Label(entete, text="Gestion des contacts", bg=COULEUR_PRIMAIRE,
                 fg="white", font=("Segoe UI", 16, "bold")).pack(
            side="left", padx=(24 if self._image_logo is None else 0, 4), pady=16)
        tk.Label(entete, text="Gérez, recherchez et exportez vos contacts",
                 bg=COULEUR_PRIMAIRE, fg="#cfe0f0",
                 font=("Segoe UI", 10)).pack(side="left", padx=4)

        # --- Corps ---
        corps = tk.Frame(self, bg=COULEUR_FOND)
        corps.pack(fill="both", expand=True, padx=20, pady=16)

        # Volet gauche : recherche + actions
        gauche = tk.Frame(corps, bg=COULEUR_FOND, width=240)
        gauche.pack(side="left", fill="y", padx=(0, 16))
        gauche.pack_propagate(False)

        tk.Label(gauche, text="Rechercher", bg=COULEUR_FOND, fg=COULEUR_TEXTE,
                 font=("Segoe UI", 10, "bold"), anchor="w").pack(fill="x")
        self.var_recherche = tk.StringVar()
        self.var_recherche.trace_add("write", lambda *_a: self._rafraichir())
        entree_recherche = tk.Entry(gauche, textvariable=self.var_recherche,
                                    font=("Segoe UI", 10), relief="solid", bd=1)
        entree_recherche.pack(fill="x", pady=(4, 16))

        ttk.Button(gauche, text="+ Nouveau contact", style="Primaire.TButton",
                   command=self._ajouter).pack(fill="x", pady=4)
        ttk.Button(gauche, text="Modifier", style="Secondaire.TButton",
                   command=self._modifier).pack(fill="x", pady=4)
        ttk.Button(gauche, text="Supprimer", style="Danger.TButton",
                   command=self._supprimer).pack(fill="x", pady=4)
        ttk.Separator(gauche, orient="horizontal").pack(fill="x", pady=12)
        ttk.Button(gauche, text="Exporter en Excel", style="Secondaire.TButton",
                   command=self._exporter).pack(fill="x", pady=4)

        self.label_compteur = tk.Label(gauche, text="", bg=COULEUR_FOND,
                                       fg="#7f8c8d", font=("Segoe UI", 9),
                                       anchor="w")
        self.label_compteur.pack(fill="x", side="bottom")

        # Volet droit : tableau
        droite = tk.Frame(corps, bg="white", highlightbackground="#dcdcdc",
                           highlightthickness=1)
        droite.pack(side="left", fill="both", expand=True)

        self.tableau = ttk.Treeview(droite, columns=[c[0] for c in _COLONNES_AFFICHAGE],
                                    show="headings", selectmode="browse")
        for cle, titre, largeur in _COLONNES_AFFICHAGE:
            self.tableau.heading(cle, text=titre)
            self.tableau.column(cle, width=largeur, anchor="w")

        scrollbar = ttk.Scrollbar(droite, orient="vertical",
                                  command=self.tableau.yview)
        self.tableau.configure(yscrollcommand=scrollbar.set)
        self.tableau.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tableau.bind("<<TreeviewSelect>>", self._sur_selection)
        self.tableau.bind("<Double-1>", lambda _e: self._modifier())

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def _rafraichir(self) -> None:
        """Recharge le tableau à partir de la base selon la recherche."""
        recherche = self.var_recherche.get()
        contacts = database.lister_contacts(recherche)

        self.tableau.delete(*self.tableau.get_children())
        for contact in contacts:
            self.tableau.insert("", "end", iid=str(contact.id),
                                 values=(contact.nom, contact.prenom,
                                         contact.telephone, contact.email,
                                         contact.entreprise, contact.categorie))
        self._id_selection = None

        total = database.compter_contacts()
        if recherche.strip():
            self.label_compteur.config(
                text=f"{len(contacts)} résultat(s) sur {total} contact(s)")
        else:
            self.label_compteur.config(text=f"{total} contact(s) enregistré(s)")

    def _sur_selection(self, _event: object) -> None:
        """Mémorise l'identifiant du contact sélectionné."""
        selection = self.tableau.selection()
        self._id_selection = int(selection[0]) if selection else None

    def _ajouter(self) -> None:
        """Ouvre la fenêtre d'ajout et enregistre le nouveau contact."""
        fenetre = FenetreContact(self)
        self.wait_window(fenetre)
        if fenetre.resultat:
            try:
                database.ajouter_contact(fenetre.resultat)
            except Exception as erreur:  # noqa: BLE001 - message & log
                messagebox.showerror("Erreur", f"Enregistrement impossible :\n{erreur}",
                                     parent=self)
                return
            self._rafraichir()

    def _modifier(self) -> None:
        """Ouvre la fenêtre de modification du contact sélectionné."""
        if self._id_selection is None:
            messagebox.showinfo("Sélection",
                                "Sélectionnez d'abord un contact à modifier.",
                                parent=self)
            return
        contacts = {c.id: c for c in database.lister_contacts()}
        contact = contacts.get(self._id_selection)
        if contact is None:
            messagebox.showwarning("Introuvable", "Ce contact n'existe plus.",
                                   parent=self)
            self._rafraichir()
            return

        fenetre = FenetreContact(self, contact)
        self.wait_window(fenetre)
        if fenetre.resultat:
            try:
                database.modifier_contact(fenetre.resultat)
            except Exception as erreur:  # noqa: BLE001
                messagebox.showerror("Erreur", f"Modification impossible :\n{erreur}",
                                     parent=self)
                return
            self._rafraichir()

    def _supprimer(self) -> None:
        """Supprime le contact sélectionné après confirmation."""
        if self._id_selection is None:
            messagebox.showinfo("Sélection",
                                "Sélectionnez d'abord un contact à supprimer.",
                                parent=self)
            return
        if not messagebox.askyesno("Confirmation",
                                   "Supprimer définitivement ce contact ?",
                                   parent=self):
            return
        try:
            database.supprimer_contact(self._id_selection)
        except Exception as erreur:  # noqa: BLE001
            messagebox.showerror("Erreur", f"Suppression impossible :\n{erreur}",
                                 parent=self)
            return
        self._rafraichir()

    def _exporter(self) -> None:
        """Exporte la liste des contacts affichés vers un fichier Excel."""
        contacts = database.lister_contacts(self.var_recherche.get())
        if not contacts:
            messagebox.showinfo("Export",
                                "Aucun contact à exporter.", parent=self)
            return
        chemin = filedialog.asksaveasfilename(
            parent=self,
            title="Enregistrer l'export Excel",
            defaultextension=".xlsx",
            initialfile="contacts.xlsx",
            filetypes=[("Classeur Excel", "*.xlsx"), ("Tous les fichiers", "*.*")],
        )
        if not chemin:
            return
        try:
            export_excel.exporter_vers_excel(contacts, chemin)
        except ImportError as erreur:
            messagebox.showerror("Module manquant", str(erreur), parent=self)
            return
        except OSError as erreur:
            messagebox.showerror("Erreur d'écriture",
                                 f"Impossible d'écrire le fichier :\n{erreur}",
                                 parent=self)
            return
        messagebox.showinfo("Export réussi",
                            f"{len(contacts)} contact(s) exporté(s) dans :\n{chemin}",
                            parent=self)
