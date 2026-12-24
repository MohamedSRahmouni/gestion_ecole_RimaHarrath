from entities.ecole import Ecole
from entities.etudiant import Etudiant
from entities.professeur import Professeur


MENU = """
===== GESTIONNAIRE D'ECOLE =====
1. Ajouter un etudiant
2. Ajouter un professeur
3. Ajouter une note
4. Supprimer une personne
5. Afficher la liste
6. Afficher les statistiques
0. Quitter
"""


def saisir_nombre(message, type_nombre):
    while True:
        try:
            texte = input(message).strip().replace(",", ".")
            return type_nombre(texte)
        except ValueError:
            print("Veuillez saisir un nombre valide.")


def trouver_etudiant(ecole):
    nom = input("Nom de l'etudiant : ")
    personne = ecole.rechercher(nom)

    if not isinstance(personne, Etudiant):
        raise ValueError("Etudiant introuvable.")

    return personne


def main():
    ecole = Ecole("des Ingenieurs")

    while True:
        print(MENU)
        choix = input("Votre choix : ").strip()

        try:
            if choix == "1":
                nom = input("Nom : ")
                age = saisir_nombre("Age : ", int)

                etudiant = Etudiant(nom, age)
                ecole.ajouter_personne(etudiant)
                print("Etudiant ajoute.")

            elif choix == "2":
                nom = input("Nom : ")
                age = saisir_nombre("Age : ", int)
                texte = input("Matieres separees par des virgules : ")

                professeur = Professeur(nom, age, texte.split(","))
                ecole.ajouter_personne(professeur)
                print("Professeur ajoute.")

            elif choix == "3":
                etudiant = trouver_etudiant(ecole)
                matiere = input("Matiere : ")
                note = saisir_nombre("Note /20 : ", float)

                etudiant.ajouter_note(matiere, note)
                print("Note enregistree.")

            elif choix == "4":
                nom = input("Nom : ")
                ecole.supprimer_personne(nom)
                print("Personne supprimee.")

            elif choix == "5":
                print(ecole)

            elif choix == "6":
                moyenne = ecole.moyenne_generale()

                if moyenne is None:
                    print("Aucune note disponible.")
                else:
                    print(f"Moyenne generale : {moyenne:.2f}/20")
                    print(f"Meilleur : {ecole.meilleur_etudiant()}")

            elif choix == "0":
                print("Au revoir !")
                break

            else:
                print("Choix invalide.")

        except (ValueError, TypeError) as erreur:
            print(f"Erreur : {erreur}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nAu revoir !")