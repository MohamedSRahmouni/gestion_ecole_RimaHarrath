from .personne import Personne
from .etudiant import Etudiant


class Ecole:
    """Gere les personnes et les statistiques de l'ecole."""

    def __init__(self, nom):
        self.nom = nom
        self._liste_personnes = []

    @property
    def liste_personnes(self):
        return list(self._liste_personnes)

    def rechercher(self, nom):
        cible = nom.strip().lower()

        for personne in self._liste_personnes:
            if personne.nom.lower() == cible:
                return personne

        return None

    def ajouter_personne(self, personne):
        if not isinstance(personne, Personne):
            raise TypeError("Seules des personnes peuvent etre ajoutees.")

        if self.rechercher(personne.nom):
            raise ValueError(f"{personne.nom} existe deja.")

        self._liste_personnes.append(personne)

    def supprimer_personne(self, nom):
        personne = self.rechercher(nom)

        if personne is None:
            raise ValueError(f"{nom} est introuvable.")

        self._liste_personnes.remove(personne)

    def _etudiants_notes(self):
        return [
            personne
            for personne in self._liste_personnes
            if isinstance(personne, Etudiant)
            and personne.moyenne() is not None
        ]

    def moyenne_generale(self):
        etudiants = self._etudiants_notes()

        if not etudiants:
            return None

        return sum(e.moyenne() for e in etudiants) / len(etudiants)

    def meilleur_etudiant(self):
        return max(
            self._etudiants_notes(),
            key=Etudiant.moyenne,
            default=None
        )

    def __str__(self):
        if not self._liste_personnes:
            return f"Ecole {self.nom} : aucune personne inscrite."

        lignes = [f"Ecole {self.nom} :"]

        for personne in self._liste_personnes:
            lignes.append(f" - {personne}")

        return "\n".join(lignes)