from .personne import Personne


class Etudiant(Personne):
    """Un etudiant est une personne qui possede des notes."""

    def __init__(self, nom, age):
        super().__init__(nom, age)
        self._notes = {}

    @property
    def notes(self):
        return dict(self._notes)

    def ajouter_note(self, matiere, note):
        matiere = matiere.strip().capitalize()

        if not matiere:
            raise ValueError("La matiere ne peut pas etre vide.")

        if not 0 <= note <= 20:
            raise ValueError("La note doit etre comprise entre 0 et 20.")

        self._notes[matiere] = note

    def moyenne(self):
        if not self._notes:
            return None

        return sum(self._notes.values()) / len(self._notes)

    def __str__(self):
        moyenne = self.moyenne()

        if moyenne is None:
            texte = "aucune note"
        else:
            texte = f"moyenne {moyenne:.2f}/20"

        return f"Etudiant : {super().__str__()} - {texte}"