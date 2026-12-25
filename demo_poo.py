"""Demonstration POO du projet Gestion Ecole (sortie console).

Lancement :
    python demo_poo.py

Le script illustre, sans interface graphique, les quatre notions du module :
classe/objet, heritage, encapsulation, polymorphisme et controle d'erreur.
"""

from entities.ecole import Ecole
from entities.etudiant import Etudiant
from entities.personne import Personne
from entities.professeur import Professeur


def titre(texte):
    print()
    print("=" * 62)
    print(texte)
    print("=" * 62)


titre("1. CLASSE ET OBJET")
personne = Personne("  Rima Harrath  ", 21)
print("Objet cree      :", personne)
print("Type de l'objet :", type(personne).__name__)
print("Etat (__dict__) :", personne.__dict__)

etudiants = {
    "Rima Harrath": {"Mathematiques": 17, "Algorithmique": 15, "Physique": 14},
    "Sarah Ben Ahmed": {"Mathematiques": 18, "Algorithmique": 17},
}

titre("2. HERITAGE ET ENCAPSULATION")
sarah = Etudiant("Sarah Ben Ahmed", 22)
for matiere, note in etudiants["Sarah Ben Ahmed"].items():
    sarah.ajouter_note(matiere, note)

rima = Etudiant("Rima Harrath", 21)
for matiere, note in etudiants["Rima Harrath"].items():
    rima.ajouter_note(matiere, note)

fatma = Professeur("Fatma Ben Salah", 45, ["Mathematiques", "Physique"])

print("Heritage        : Etudiant -> Personne :", issubclass(Etudiant, Personne))
print("Heritage        : Professeur -> Personne :", issubclass(Professeur, Personne))
print("Attribut protege: rima._notes =", rima._notes)
print("Acces controle  : rima.notes =", rima.notes, "(copie en lecture seule)")

copie = rima.notes
copie["Physique"] = 0
print("Apres copie['Physique'] = 0, la vraie moyenne reste", f"{rima.moyenne():.2f}/20")

titre("3. POLYMORPHISME")
personnes = [sarah, rima, fatma]
for personne in personnes:
    print(" -", personne)          # __str__ redefini dans chaque sous-classe

print()
print("d'affichage commun, resultats differents :")
print(" - str(sarah)    ->", str(sarah))
print(" - str(fatma)    ->", str(fatma))

titre("4. CONTROLE D'ERREUR")
cas = [
    ("Nom vide", lambda: Personne("   ", 21)),
    ("Age hors bornes", lambda: Personne("Rima Harrath", 150)),
    ("Note > 20", lambda: rima.ajouter_note("Python", 25)),
    ("Matiere vide", lambda: rima.ajouter_note("  ", 12)),
    ("Professeur sans matiere", lambda: Professeur("Karim Ayari", 34, [])),
]
for libelle, action in cas:
    try:
        action()
    except (ValueError, TypeError) as erreur:
        print(f" - {libelle:<24} -> {type(erreur).__name__} : {erreur}")

titre("5. L'ECOLE (COMPOSITION ET STATISTIQUES)")
ecole = Ecole("des Ingenieurs")
for personne in personnes:
    ecole.ajouter_personne(personne)

print(ecole)
print()
print(f"Moyenne generale : {ecole.moyenne_generale():.2f}/20")
print(f"Meilleur etudiant: {ecole.meilleur_etudiant()}")

try:
    ecole.ajouter_personne(Etudiant("Rima Harrath", 21))
except ValueError as erreur:
    print(f"Doublon refuse    : {erreur}")
print()
