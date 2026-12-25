"""Tests unitaires du modele metier (couche POO : entities/).

Chaque test verifie un mecanisme precis du cours :
encapsulation, heritage, polymorphisme et controle d'erreur.
"""

import pytest

from entities.ecole import Ecole
from entities.etudiant import Etudiant
from entities.personne import Personne
from entities.professeur import Professeur


# --------------------------------------------------------------------- #
#  Classe et objet
# --------------------------------------------------------------------- #

def test_creation_objet_personne():
    """Un objet Personne possede un etat (nom, age) et un comportement (afficher)."""
    personne = Personne("  Rima Harrath  ", 21)

    assert personne.nom == "Rima Harrath"   # nom nettoye par le constructeur
    assert personne.age == 21
    assert str(personne) == "Rima Harrath (21 ans)"
    assert isinstance(personne, Personne)


# --------------------------------------------------------------------- #
#  Encapsulation
# --------------------------------------------------------------------- #

def test_attributs_proteges_non_modifiables_directement():
    """L'attribut `_nom` est protege : on n'y accede que via la propriete `nom`."""
    personne = Personne("Rima Harrath", 21)

    assert personne.nom == "Rima Harrath"
    assert personne._nom == "Rima Harrath"
    with pytest.raises(AttributeError):
        personne.nom = "Autre nom"                # propriete en lecture seule


def test_property_age_avec_setter_valide():
    personne = Personne("Rima Harrath", 21)
    personne.age = 22

    assert personne.age == 22


def test_property_age_refuse_valeur_invalide():
    with pytest.raises(ValueError, match="L'age doit etre un entier entre 3 et 100"):
        Personne("Rima Harrath", 150)

    personne = Personne("Rima Harrath", 21)
    with pytest.raises(ValueError):
        personne.age = "vingt et un"


def test_listes_exposees_en_lecture_seule():
    """Les accesseurs renvoient des copies : impossible de contourner la validation."""
    etudiant = Etudiant("Rima Harrath", 21)
    etudiant.ajouter_note("Python", 17)

    notes = etudiant.notes
    notes["Python"] = 0                     # modification d'une copie
    notes["Triche"] = 20

    assert etudiant.notes == {"Python": 17}
    assert etudiant.moyenne() == 17

    ecole = Ecole("des Ingenieurs")
    ecole.ajouter_personne(etudiant)
    liste = ecole.liste_personnes
    liste.clear()

    assert len(ecole.liste_personnes) == 1


# --------------------------------------------------------------------- #
#  Heritage
# --------------------------------------------------------------------- #

def test_etudiant_et_professeur_heritent_de_personne():
    etudiant = Etudiant("Rima Harrath", 21)
    professeur = Professeur("Fatma Ben Salah", 45, ["Mathematiques"])

    assert isinstance(etudiant, Personne)
    assert isinstance(professeur, Personne)
    assert issubclass(Etudiant, Personne)
    assert issubclass(Professeur, Personne)

    # les attributs et methodes de la classe mere sont reutilises
    assert etudiant.nom == "Rima Harrath"
    assert professeur.age == 45


def test_constructeur_du_parent_est_appele():
    """super().__init__() valide le nom et l'age pour toutes les sous-classes."""
    with pytest.raises(ValueError):
        Etudiant("   ", 21)

    with pytest.raises(ValueError):
        Professeur("Karim Ayari", 2, ["Algorithmique"])


def test_professeur_filtre_et_deduplique_ses_matieres():
    professeur = Professeur(
        "Karim Ayari",
        34,
        [" algorithmique ", "Base de donnees", "Algorithmique"],
    )

    assert professeur.matieres == ["Algorithmique", "Base de donnees"]
    assert professeur.enseigne() == "Algorithmique, Base de donnees"


# --------------------------------------------------------------------- #
#  Polymorphisme
# --------------------------------------------------------------------- #

def test_str_est_redefini_dans_chaque_classe():
    """Le meme appel str() produit un affichage different selon l'objet."""
    etudiant = Etudiant("Rima Harrath", 21)
    etudiant.ajouter_note("Mathematiques", 17)
    etudiant.ajouter_note("Physique", 14)
    professeur = Professeur("Salma Laroui", 29, ["Anglais"])

    assert str(etudiant) == "Etudiant : Rima Harrath (21 ans) - moyenne 15.50/20"
    assert str(professeur) == "Professeur : Salma Laroui (29 ans) - enseigne Anglais"


def test_polymorphisme_sur_une_collection_heterogene():
    """Une boucle unique traite les deux types via l'interface commune Personne."""
    personnes = [
        Etudiant("Rima Harrath", 21),
        Professeur("Salma Laroui", 29, ["Anglais"]),
    ]

    descriptions = [str(personne) for personne in personnes]

    assert descriptions[0].startswith("Etudiant :")
    assert descriptions[1].startswith("Professeur :")

    etudiants = [p for p in personnes if isinstance(p, Etudiant)]
    professeurs = [p for p in personnes if isinstance(p, Professeur)]
    assert len(etudiants) == 1 and len(professeurs) == 1


def test_moyenne_et_meilleur_etudiant():
    sarah = Etudiant("Sarah Ben Ahmed", 22)
    sarah.ajouter_note("Mathematiques", 18)
    rima = Etudiant("Rima Harrath", 21)
    rima.ajouter_note("Mathematiques", 12)
    sans_note = Etudiant("Omar Khelifi", 20)

    ecole = Ecole("des Ingenieurs")
    for personne in (sarah, rima, sans_note):
        ecole.ajouter_personne(personne)

    assert sans_note.moyenne() is None
    assert ecole.moyenne_generale() == 15.0
    assert ecole.meilleur_etudiant().nom == "Sarah Ben Ahmed"


# --------------------------------------------------------------------- #
#  Controle d'erreur
# --------------------------------------------------------------------- #

@pytest.mark.parametrize(
    "nom, age, message",
    [
        ("", 21, "Le nom ne peut pas etre vide."),
        ("   ", 21, "Le nom ne peut pas etre vide."),
        ("Rima Harrath", 2, "L'age doit etre un entier entre 3 et 100."),
        ("Rima Harrath", 101, "L'age doit etre un entier entre 3 et 100."),
        ("Rima Harrath", "21", "L'age doit etre un entier entre 3 et 100."),
    ],
)
def test_personne_leve_value_error(nom, age, message):
    with pytest.raises(ValueError, match=message):
        Personne(nom, age)


@pytest.mark.parametrize("matiere", ["", "   "])
def test_matiere_vide_leve_value_error(matiere):
    etudiant = Etudiant("Rima Harrath", 21)

    with pytest.raises(ValueError, match="La matiere ne peut pas etre vide."):
        etudiant.ajouter_note(matiere, 12)


@pytest.mark.parametrize("note", [-1, 20.5, 99])
def test_note_hors_bornes_leve_value_error(note):
    etudiant = Etudiant("Rima Harrath", 21)

    with pytest.raises(ValueError, match="La note doit etre comprise entre 0 et 20."):
        etudiant.ajouter_note("Mathematiques", note)


def test_professeur_sans_matiere_leve_value_error():
    with pytest.raises(ValueError, match="Un professeur doit avoir au moins une matiere."):
        Professeur("Mehdi Jlassi", 41, ["", "  "])


def test_ecole_refuse_un_type_invalide():
    ecole = Ecole("des Ingenieurs")

    with pytest.raises(TypeError, match="Seules des personnes peuvent etre ajoutees."):
        ecole.ajouter_personne("Rima Harrath")


def test_ecole_refuse_un_doublon_et_une_suppression_inconnue():
    ecole = Ecole("des Ingenieurs")
    ecole.ajouter_personne(Etudiant("Rima Harrath", 21))

    assert ecole.rechercher("  rima harrath ") is not None   # recherche sans casse

    with pytest.raises(ValueError, match="Rima Harrath existe deja."):
        ecole.ajouter_personne(Etudiant("Rima Harrath", 22))

    with pytest.raises(ValueError, match="Inconnu est introuvable."):
        ecole.supprimer_personne("Inconnu")
