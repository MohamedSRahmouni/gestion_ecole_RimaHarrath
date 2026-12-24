from .personne import Personne


class Professeur(Personne):
    """Un professeur est une personne qui enseigne des matières."""

    def __init__(self, nom, age, matieres):
        super().__init__(nom, age)
        self._matieres = []

        for matiere in matieres:
            matiere = matiere.strip().capitalize()

            if matiere and matiere not in self._matieres:
                self._matieres.append(matiere)

        if not self._matieres:
            raise ValueError(
                "Un professeur doit avoir au moins une matière."
            )

    @property
    def matieres(self):
        return list(self._matieres)

    def enseigne(self):
        return ", ".join(self._matieres)

    def __str__(self):
        return (
            f"Professeur : {super().__str__()} "
            f"- enseigne {self.enseigne()}"
        )