"""Tests d'integration de l'application web (FastAPI + Jinja).

Ils verifient que la couche web reutilise bien le modele POO
et que les erreurs levees par les entites sont transformees
en messages affiches a l'utilisateur (aucune trace serveur).
"""

import pytest
from fastapi.testclient import TestClient

import app as application

client = TestClient(application.app)


# --------------------------------------------------------------------- #
#  Pages
# --------------------------------------------------------------------- #

def test_tableau_de_bord():
    reponse = client.get("/")

    assert reponse.status_code == 200
    assert "Rima Harrath" in reponse.text


def test_page_mes_notes():
    reponse = client.get("/mes-notes")

    assert reponse.status_code == 200
    assert "Rima Harrath" in reponse.text


def test_liste_etudiants_et_filtre():
    reponse = client.get("/etudiants", params={"q": "rima"})

    assert reponse.status_code == 200
    assert "Rima Harrath" in reponse.text
    assert "Omar Khelifi" not in reponse.text


def test_liste_professeurs_et_fichier_css():
    assert client.get("/professeurs").status_code == 200
    css = client.get("/static/css/style.css")

    assert css.status_code == 200
    assert len(css.text) > 0


def test_page_ajouter():
    reponse = client.get("/ajouter")

    assert reponse.status_code == 200
    assert "Rima Harrath" in reponse.text


# --------------------------------------------------------------------- #
#  Actions et controle d'erreur
# --------------------------------------------------------------------- #

def test_ajout_etudiant_valide():
    reponse = client.post(
        "/ajouter/etudiant",
        data={"nom": "Etudiant De Test", "age": "20"},
        follow_redirects=False,
    )

    assert reponse.status_code == 303
    assert "succes=" in reponse.headers["location"]
    assert application.ecole.rechercher("Etudiant De Test") is not None


def test_ajout_etudiant_doublon_affiche_une_erreur():
    reponse = client.post(
        "/ajouter/etudiant",
        data={"nom": "Rima Harrath", "age": "21"},
        follow_redirects=False,
    )

    assert reponse.status_code == 303
    assert "erreur=" in reponse.headers["location"]

    page = client.get("/ajouter", params={"erreur": "Erreur : Rima Harrath existe deja."})
    assert "existe deja" in page.text


def test_age_invalide_affiche_une_erreur():
    reponse = client.post(
        "/ajouter/etudiant",
        data={"nom": "Age Invalide", "age": "150"},
        follow_redirects=False,
    )

    assert reponse.status_code == 303
    assert "erreur=" in reponse.headers["location"]
    assert application.ecole.rechercher("Age Invalide") is None


def test_note_hors_bornes_affiche_une_erreur():
    reponse = client.post(
        "/ajouter/note",
        data={"etudiant": "Rima Harrath", "matiere": "Python", "note": "25"},
        follow_redirects=False,
    )

    assert reponse.status_code == 303
    assert "erreur=" in reponse.headers["location"]
    assert "Python" not in application.ecole.rechercher("Rima Harrath").notes


def test_note_valide_est_enregistree():
    reponse = client.post(
        "/ajouter/note",
        data={"etudiant": "Rima Harrath", "matiere": "Python", "note": "18"},
        follow_redirects=False,
    )

    assert reponse.status_code == 303
    assert "succes=" in reponse.headers["location"]
    assert application.ecole.rechercher("Rima Harrath").notes["Python"] == 18


def test_suppression_inconnue_affiche_une_erreur():
    reponse = client.post(
        "/supprimer", data={"nom": "Personne Inconnue"}, follow_redirects=False
    )

    assert reponse.status_code == 303
    assert "erreur=" in reponse.headers["location"]


def test_etudiant_introuvable_pour_une_note():
    reponse = client.post(
        "/ajouter/note",
        data={"etudiant": "Fantome", "matiere": "Python", "note": "10"},
        follow_redirects=False,
    )

    assert reponse.status_code == 303
    assert "erreur=" in reponse.headers["location"]
