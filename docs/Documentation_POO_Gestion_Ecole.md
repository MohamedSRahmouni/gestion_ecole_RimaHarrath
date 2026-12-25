# Documentation — Projet « Gestion d'École »

**Module :** Programmation Orientée Objet
**Réalisée par :** Rima Harrath
**Année universitaire :** 2025 – 2026
**Technologies :** Python 3.11 · FastAPI · Jinja2 · CSS · pytest

Ce dossier contient la documentation du projet et les supports de soutenance :

| Fichier | Contenu |
| --- | --- |
| `../Presentation_POO_Gestion_Ecole_Rima_Harrath.pdf` | Présentation (19 diapositives) : présentation, diagramme UML, explication des concepts POO, tests et exécution |
| `Documentation_POO_Gestion_Ecole.md` | Ce document : documentation technique complète |
| `resultats_pytest.txt` | Sortie réelle de `python -m pytest -v` (36 tests) |
| `resultats_demo.txt` | Sortie réelle de `python demo_poo.py` |
| `resultats_application.txt` | Vérification HTTP des routes de l'application |
| `generate_presentation.py` | Script qui régénère la présentation PDF (reportlab) |

---

## 1. Objectifs du projet

1. Modéliser les acteurs d'une école avec des classes claires : `Personne`, `Etudiant`,
   `Professeur`, `Ecole`.
2. Mettre en pratique les quatre piliers de la POO : **héritage**, **encapsulation**,
   **polymorphisme** et **contrôle d'erreur**.
3. Réutiliser le même modèle objet dans deux interfaces : une **application web**
   (FastAPI + Jinja2) et une **version console** (`gestion_ecole.py`).
4. Prouver le comportement du code par des **tests automatisés** (pytest).

---

## 2. Organisation du code

```text
gestion_ecole_RimaHarrath/
├── entities/                 # LE MODELE OBJET (cœur du projet)
│   ├── personne.py           # classe mère : nom, âge, validation, afficher(), __str__
│   ├── etudiant.py           # Personne + notes, moyenne()
│   ├── professeur.py         # Personne + matières, enseigne()
│   └── ecole.py              # composition 0..* Personne + statistiques
├── app.py                    # couche web FastAPI (routes, formulaires, messages)
├── frontend/                 # templates Jinja2 + feuille de style
│   ├── templates/*.html
│   └── static/css/style.css
├── gestion_ecole.py          # version console (menu interactif)
├── demo_poo.py               # démonstration commentée des concepts POO
├── tests/
│   ├── conftest.py           # rend `entities` importable
│   ├── test_entities.py      # 24 tests unitaires sur le modèle
│   └── test_app.py           # 12 tests d'intégration sur les routes web
├── docs/                     # documentation, résultats, générateur du PDF
└── requirements.txt
```

L'application ne nécessite **aucune base de données** : les données vivent en mémoire et
un jeu de démonstration est chargé au démarrage (4 professeurs, 7 étudiants, dont le
profil de **Rima Harrath**).

---

## 3. Installation et lancement

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows : .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python app.py                      # site web  -> http://localhost:8000
python gestion_ecole.py            # version console
python demo_poo.py                 # démonstration POO en console
```

Documentation interactive de l'API : <http://localhost:8000/docs>.

---

## 4. Le modèle objet (diagramme de classes)

```mermaid
classDiagram
    class Personne {
        -_nom : str
        -_age : int
        +afficher() void
        +__str__() str
    }
    class Etudiant {
        -_notes : dict
        +ajouter_note(matiere, note)
        +moyenne() float
        +__str__() str
    }
    class Professeur {
        -_matieres : list
        +enseigne() str
        +__str__() str
    }
    class Ecole {
        -nom : str
        -_liste_personnes : list
        +rechercher(nom) Personne
        +ajouter_personne(p) void
        +supprimer_personne(nom)
        +moyenne_generale() float
        +meilleur_etudiant() Etudiant
    }

    Personne <|-- Etudiant
    Personne <|-- Professeur
    Ecole "1" *-- "0..*" Personne
```

* `Personne <|-- Etudiant / Professeur` : **héritage** (généralisation).
* `Ecole "1" *-- "0..*" Personne` : **composition**, l'école possède sa liste de personnes.
* Préfixe `-` : attribut protégé (accès par propriété), `+` : méthode publique.

### Rôles des classes

| Classe | Responsabilité | Fichier |
| --- | --- | --- |
| `Personne` | État commun (nom, âge) et validation ; `afficher()` | `entities/personne.py` |
| `Etudiant` | Notes par matière, moyenne, ajout contrôlé d'une note | `entities/etudiant.py` |
| `Professeur` | Matières enseignées (nettoyées et dédoublonnées) | `entities/professeur.py` |
| `Ecole` | Répertoire, recherche, suppression, moyennes, classement | `entities/ecole.py` |

---

## 5. Les concepts POO dans le code

### 5.1 Classe et objet

Une **classe** décrit des attributs et des méthodes ; un **objet** est une instance créée
par le constructeur `__init__`. `self` désigne l'objet en cours.

```python
rima = Personne("Rima Harrath", 21)
rima.__dict__        # {'_nom': 'Rima Harrath', '_age': 21}
print(rima)          # Rima Harrath (21 ans)
```

### 5.2 Héritage

```python
class Etudiant(Personne):
    def __init__(self, nom, age):
        super().__init__(nom, age)   # réutilise la validation du parent
        self._notes = {}             # étend la classe mère
```

Nom, âge et validation sont écrits **une seule fois** dans `Personne`. Vérifié par
`issubclass(Etudiant, Personne)  # True` et `isinstance(etudiant, Personne)  # True`.

### 5.3 Encapsulation

* attributs protégés : `_nom`, `_age`, `_notes`, `_matieres`, `_liste_personnes` ;
* accès en lecture par `@property` (`nom`, `age`, `notes`, `matieres`, `liste_personnes`) ;
* écriture validée par `@age.setter` et par les méthodes `ajouter_note()`,
  `ajouter_personne()` ;
* les accesseurs renvoient des **copies** (`dict(self._notes)`, `list(self._matieres)`) :
  il est impossible de contourner la validation depuis l'extérieur.

```python
copie = rima.notes
copie["Physique"] = 0          # ne modifie pas l'objet
rima.moyenne()                 # 15.33/20 — intacte
```

### 5.4 Polymorphisme

Chaque sous-classe **redéfinit** `__str__()`. Une seule boucle traite donc des objets de
types différents :

```python
for personne in ecole.liste_personnes:
    print(personne)
# Etudiant : Sarah Ben Ahmed (22 ans) - moyenne 17.50/20
# Etudiant : Rima Harrath (21 ans) - moyenne 15.33/20
# Professeur : Fatma Ben Salah (45 ans) - enseigne Mathematiques, Physique
```

`ecole.meilleur_etudiant()` utilise `max(..., key=Etudiant.moyenne, default=None)` : les
étudiants sans note sont ignorés sans `if` supplémentaire.

### 5.5 Contrôle d'erreur

| Situation | Exception | Message |
| --- | --- | --- |
| Nom vide | `ValueError` | `Le nom ne peut pas etre vide.` |
| Âge hors bornes (3–100) | `ValueError` | `L'age doit etre un entier entre 3 et 100.` |
| Note hors 0–20 | `ValueError` | `La note doit etre comprise entre 0 et 20.` |
| Matière vide | `ValueError` | `La matiere ne peut pas etre vide.` |
| Professeur sans matière | `ValueError` | `Un professeur doit avoir au moins une matiere.` |
| Doublon dans l'école | `ValueError` | `Rima Harrath existe deja.` |
| Objet qui n'est pas une `Personne` | `TypeError` | `Seules des personnes peuvent etre ajoutees.` |

La couche web intercepte ces exceptions et redirige vers la page du formulaire avec le
message dans l'URL (`?erreur=...`) : l'utilisateur voit une phrase claire, jamais une
trace serveur. La version console redemande la saisie (`saisir_nombre`).

---

## 6. Tests

### 6.1 Stratégie

| Niveau | Fichier | Nombre | Ce qui est vérifié |
| --- | --- | --- | --- |
| Unitaire | `tests/test_entities.py` | 24 | constructeurs, propriétés, héritage, polymorphisme, moyennes, exceptions |
| Intégration | `tests/test_app.py` | 12 | pages HTML, formulaires, redirections `303`, messages d'erreur |

Outils : `pytest` (assertions, `pytest.raises`, `@pytest.mark.parametrize`) et
`fastapi.testclient.TestClient` (aucun navigateur nécessaire).

### 6.2 Exécution

```bash
pip install pytest
python -m pytest -v
```

Résultat réel (voir `resultats_pytest.txt`) :

```text
36 passed, 1 warning in 0.37s
```

Quelques tests représentatifs :

| Concept | Test | Résultat |
| --- | --- | --- |
| Classe et objet | `test_creation_objet_personne` | PASSED |
| Héritage | `test_etudiant_et_professeur_heritent_de_personne` | PASSED |
| Encapsulation | `test_listes_exposees_en_lecture_seule` | PASSED |
| Polymorphisme | `test_str_est_redefini_dans_chaque_classe` | PASSED |
| Contrôle d'erreur | `test_personne_leve_value_error` (5 cas) | PASSED |
| Web (formulaires) | `test_note_hors_bornes_affiche_une_erreur` | PASSED |

Lancer un seul fichier ou un seul test :

```bash
python -m pytest -v tests/test_entities.py
python -m pytest -v tests/test_entities.py::test_str_est_redefini_dans_chaque_classe
```

### 6.3 Exécution de l'application

`resultats_application.txt` conserve la vérification réelle des routes : les 8 pages
répondent `200`, un ajout en double renvoie `303` vers `/ajouter?erreur=...`.

---

## 7. Routes de l'application web

| Méthode | Route | Rôle |
| --- | --- | --- |
| GET | `/` | Tableau de bord de Rima Harrath (moyenne, rang, meilleure matière) |
| GET | `/mes-notes` | Détail des notes par matière |
| GET | `/etudiants` | Liste et recherche des étudiants |
| GET | `/professeurs` | Liste des professeurs et statistiques |
| GET | `/ajouter` | Formulaires d'ajout |
| POST | `/ajouter/etudiant` | Crée un `Etudiant` puis l'ajoute à l'école |
| POST | `/ajouter/professeur` | Crée un `Professeur` puis l'ajoute à l'école |
| POST | `/ajouter/note` | Ajoute une note à un étudiant (validation 0–20) |
| POST | `/supprimer` | Supprime une personne |
| GET | `/docs` | Documentation interactive générée par FastAPI |

---

## 8. Régénérer la présentation PDF

```bash
pip install reportlab
python docs/generate_presentation.py
```

Le script `docs/generate_presentation.py` dessine les 19 diapositives (dont le diagramme
UML vectoriel) avec reportlab et écrit
`Presentation_POO_Gestion_Ecole_Rima_Harrath.pdf` à la racine du projet. Les résultats
affichés dans la présentation proviennent des exécutions réelles archivées dans ce dossier.

---

## 9. Pistes d'amélioration

* persistance des données (SQLite + ORM) ;
* authentification et rôles (étudiant, professeur, administration) ;
* coefficients et découpage en trimestres ;
* export des bulletins en PDF ;
* déploiement en ligne et élargissement de la base de tests.
