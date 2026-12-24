class Personne:
    """Classe de base pour les personnes de l'école."""

    def __init__(self, nom, age):
        if not isinstance(nom, str) or not nom.strip():
            raise ValueError("Le nom ne peut pas être vide.")

        self._nom = nom.strip()
        self.age = age

    @property
    def nom(self):
        return self._nom

    @property
    def age(self):
        return self._age

    @age.setter
    def age(self, valeur):
        if not isinstance(valeur, int) or not 3 <= valeur <= 100:
            raise ValueError("L'âge doit être un entier entre 3 et 100.")

        self._age = valeur

    def afficher(self):
        print(self)

    def __str__(self):
        return f"{self.nom} ({self.age} ans)"