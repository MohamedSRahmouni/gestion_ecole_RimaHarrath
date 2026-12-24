from entities.ecole import Ecole
from entities.etudiant import Etudiant
from entities.professeur import Professeur


MENU = """
===== GESTIONNAIRE D'ÉCOLE =====
1. Ajouter un étudiant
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
    nom = input("Nom de l'étudiant : ")
    personne = ecole.rechercher(nom)

    if not isinstance(personne, Etudiant):
        raise ValueError("Étudiant introuvable.")

    return personne


def main():
    ecole = Ecole("des Ingénieurs")

    while True:
        print(MENU)
        choix = input("Votre choix : ").strip()

        try:
            if choix == "1":
                nom = input("Nom : ")
                age = saisir_nombre("Âge : ", int)

                etudiant = Etudiant(nom, age)
                ecole.ajouter_personne(etudiant)
                print("Étudiant ajouté.")

            elif choix == "2":
                nom = input("Nom : ")
                age = saisir_nombre("Âge : ", int)
                texte = input("Matières séparées par des virgules : ")

                professeur = Professeur(nom, age, texte.split(","))
                ecole.ajouter_personne(professeur)
                print("Professeur ajouté.")

            elif choix == "3":
                etudiant = trouver_etudiant(ecole)
                matiere = input("Matière : ")
                note = saisir_nombre("Note /20 : ", float)

                etudiant.ajouter_note(matiere, note)
                print("Note enregistrée.")

            elif choix == "4":
                nom = input("Nom : ")
                ecole.supprimer_personne(nom)
                print("Personne supprimée.")

            elif choix == "5":
                print(ecole)

            elif choix == "6":
                moyenne = ecole.moyenne_generale()

                if moyenne is None:
                    print("Aucune note disponible.")
                else:
                    print(f"Moyenne générale : {moyenne:.2f}/20")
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