"""Application web « Gestion Ecole » — FastAPI.

Remplace l'ancienne version Flask : memes routes, memes templates Jinja,
meme branchement sur le code Python existant (entities/).

L'application fonctionne en memoire avec un jeu de donnees de demonstration :
les ajouts, modifications et suppressions sont perdus au redemarrage.

Lancement :
    .venv/bin/python app.py    puis ouvrir http://localhost:8000
"""

from pathlib import Path
from urllib.parse import urlencode

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.templating import Jinja2Templates

from entities.ecole import Ecole
from entities.etudiant import Etudiant
from entities.professeur import Professeur

app = FastAPI(title="Gestion Ecole", docs_url="/docs", openapi_url="/openapi.json")

# Templates Jinja + fichiers statiques (CSS)
FRONTEND_DIR = Path(__file__).resolve().parent / "frontend"
templates = Jinja2Templates(directory=str(FRONTEND_DIR / "templates"))
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR / "static")), name="static")

# Nom de l'etudiant « connecte » sur le front (structure cote etudiant)
ETUDIANT_CONNECTE = "Rima Harrath"


# --------------------------------------------------------------------- #
#  url_for compatible avec les templates (chemins relatifs)
# --------------------------------------------------------------------- #

ROUTES = {
    "index": "/",
    "mes_notes": "/mes-notes",
    "liste_etudiants": "/etudiants",
    "liste_professeurs": "/professeurs",
    "ajouter": "/ajouter",
    "ajouter_etudiant": "/ajouter/etudiant",
    "ajouter_professeur": "/ajouter/professeur",
    "ajouter_note": "/ajouter/note",
    "supprimer": "/supprimer",
}


def url_for(endpoint, **kwargs):
    if endpoint == "static":
        return "/static/" + kwargs.get("filename", "")
    return ROUTES[endpoint]


# On remplace l'url_for de Starlette (URLs absolues) par des chemins relatifs
templates.env.globals["url_for"] = url_for


# --------------------------------------------------------------------- #
#  Initialisation : ecole de demonstration en memoire
# --------------------------------------------------------------------- #

def creer_ecole_demo():
    """Reconstitue l'ecole avec le jeu de donnees de demonstration."""
    ecole = Ecole("des Ingenieurs")

    professeurs = [
        ("Fatma Ben Salah", 45, ["Mathematiques", "Physique"]),
        ("Karim Ayari", 34, ["Algorithmique", "Base de donnees"]),
        ("Salma Laroui", 29, ["Anglais"]),
        ("Mehdi Jlassi", 41, ["Philosophie", "Histoire"]),
    ]
    for nom, age, matieres in professeurs:
        ecole.ajouter_personne(Professeur(nom, age, matieres))

    etudiants = {
        "Sarah Ben Ahmed": (22, {
            "Mathematiques": 18, "Algorithmique": 17, "Physique": 16,
            "Anglais": 16, "Philosophie": 15, "Base de donnees": 15,
        }),
        "Yassine Laabidi": (20, {
            "Mathematiques": 16, "Algorithmique": 16, "Physique": 15,
            "Anglais": 15, "Philosophie": 15,
        }),
        "Rima Harrath": (21, {
            "Mathematiques": 17, "Algorithmique": 15, "Physique": 14,
            "Philosophie": 13, "Anglais": 13.5,
        }),
        "Ines Kammoun": (23, {
            "Mathematiques": 14, "Algorithmique": 13, "Physique": 13,
            "Anglais": 12.5,
        }),
        "Hichem Trabelsi": (19, {
            "Mathematiques": 12, "Algorithmique": 11, "Physique": 12,
            "Anglais": 12,
        }),
        "Rania Bouzid": (22, {"Mathematiques": 10, "Physique": 9}),
        "Omar Khelifi": (20, {}),
    }

    for nom, (age, notes) in etudiants.items():
        etudiant = Etudiant(nom, age)
        for matiere, note in notes.items():
            etudiant.ajouter_note(matiere, note)
        ecole.ajouter_personne(etudiant)

    return ecole


ecole = creer_ecole_demo()


# --------------------------------------------------------------------- #
#  Filtres Jinja (appreciations, couleurs, initiales)
# --------------------------------------------------------------------- #

def appreciation(note):
    if note >= 16:
        return "Excellent"
    if note >= 14:
        return "Tres bien"
    if note >= 12:
        return "Bien"
    if note >= 10:
        return "Passable"
    return "Insuffisant"


def niveau_barre(note):
    if note >= 14:
        return "good"
    if note >= 10:
        return "mid"
    return "low"


def niveau_badge(note):
    if note >= 14:
        return "green"
    if note >= 12:
        return "blue"
    if note >= 10:
        return "amber"
    return "red"


def initiales(nom):
    mots = nom.split()
    return "".join(m[0].upper() for m in mots[:2])


templates.env.filters["appreciation"] = appreciation
templates.env.filters["niveau"] = niveau_barre
templates.env.filters["badge_niveau"] = niveau_badge
templates.env.filters["initiales"] = initiales


# --------------------------------------------------------------------- #
#  Utilitaires : rendu des pages + redirections (Post/Redirect/Get)
# --------------------------------------------------------------------- #

def etudiants_ecole():
    return [p for p in ecole.liste_personnes if isinstance(p, Etudiant)]


def professeurs_ecole():
    return [p for p in ecole.liste_personnes if isinstance(p, Professeur)]


def classement():
    notes = [e for e in etudiants_ecole() if e.moyenne() is not None]
    return sorted(notes, key=lambda e: e.moyenne(), reverse=True)


def page(request: Request, nom_template: str, **contexte):
    """Rend une page avec les messages (query ?succes= / ?erreur=) et le profil."""
    contexte.update(
        request=request,
        succes=request.query_params.get("succes"),
        erreur=request.query_params.get("erreur"),
        etudiant_connecte=ecole.rechercher(ETUDIANT_CONNECTE),
    )
    return templates.TemplateResponse(request, nom_template, contexte)


def rediriger(vers: str, succes: str | None = None, erreur: str | None = None):
    """Redirection 303 avec message passe dans l'URL (remplace le flash Flask)."""
    params = {
        cle: valeur
        for cle, valeur in (("succes", succes), ("erreur", erreur))
        if valeur
    }
    url = f"{vers}?{urlencode(params)}" if params else vers
    return RedirectResponse(url=url, status_code=303)


# --------------------------------------------------------------------- #
#  Routes — pages
# --------------------------------------------------------------------- #

@app.get("/")
def index(request: Request):
    etudiant = ecole.rechercher(ETUDIANT_CONNECTE)
    classe = classement()
    rang = next(
        (i + 1 for i, e in enumerate(classe) if e.nom == ETUDIANT_CONNECTE),
        None,
    )
    return page(
        request,
        "index.html",
        active_page="index",
        etudiant=etudiant,
        classement=classe[:5],
        rang=rang,
        total_classe=len(classe),
        total_etudiants=len(etudiants_ecole()),
        meilleure_matiere=(
            max(etudiant.notes, key=etudiant.notes.get)
            if etudiant and etudiant.notes
            else None
        ),
        dernieres_notes=(
            list(etudiant.notes.items())[::-1][:3] if etudiant else []
        ),
    )


@app.get("/mes-notes")
def mes_notes(request: Request):
    etudiant = ecole.rechercher(ETUDIANT_CONNECTE)
    notes = etudiant.notes if etudiant else {}

    if notes:
        matiere_max = max(notes, key=notes.get)
        matiere_min = min(notes, key=notes.get)
        note_max, note_min = notes[matiere_max], notes[matiere_min]
        moyenne = etudiant.moyenne()
    else:
        matiere_max = matiere_min = None
        note_max = note_min = moyenne = None

    return page(
        request,
        "mes-notes.html",
        active_page="mes-notes",
        etudiant=etudiant,
        notes=notes,
        moyenne=moyenne,
        nb_notes=len(notes),
        note_max=note_max,
        note_min=note_min,
        matiere_max=matiere_max,
        matiere_min=matiere_min,
    )


@app.get("/etudiants")
def liste_etudiants(request: Request, q: str = ""):
    q = q.strip().lower()
    etudiants = etudiants_ecole()
    if q:
        etudiants = [e for e in etudiants if q in e.nom.lower()]

    return page(
        request,
        "etudiants.html",
        active_page="etudiants",
        etudiants=etudiants,
        q=q,
        moyenne_classe=ecole.moyenne_generale(),
        nb_reussites=len(
            [e for e in etudiants_ecole() if e.moyenne() is not None]
        ),
    )


@app.get("/professeurs")
def liste_professeurs(request: Request):
    professeurs = professeurs_ecole()
    total_matieres = sum(len(p.matieres) for p in professeurs)
    moyenne_age = (
        round(sum(p.age for p in professeurs) / len(professeurs))
        if professeurs
        else None
    )
    return page(
        request,
        "professeurs.html",
        active_page="professeurs",
        professeurs=professeurs,
        total_matieres=total_matieres,
        moyenne_age=moyenne_age,
    )


@app.get("/ajouter")
def ajouter(request: Request):
    return page(
        request,
        "ajouter.html",
        active_page="ajouter",
        etudiants=etudiants_ecole(),
    )


# --------------------------------------------------------------------- #
#  Routes — actions (appellent le code Python existant)
# --------------------------------------------------------------------- #

@app.post("/ajouter/etudiant")
async def ajouter_etudiant(request: Request):
    try:
        form = await request.form()
        nom = str(form["nom"]).strip()
        age = int(form["age"])
        ecole.ajouter_personne(Etudiant(nom, age))   # entities/ecole.py
        return rediriger(
            "/ajouter",
            succes=f"Etudiant « {nom} » ajoute avec succes.",
        )
    except (ValueError, TypeError, KeyError) as erreur:
        return rediriger("/ajouter", erreur=f"Erreur : {erreur}")


@app.post("/ajouter/professeur")
async def ajouter_professeur(request: Request):
    try:
        form = await request.form()
        nom = str(form["nom"]).strip()
        age = int(form["age"])
        matieres = str(form["matieres"]).split(",")
        ecole.ajouter_personne(Professeur(nom, age, matieres))
        return rediriger(
            "/ajouter",
            succes=f"Professeur « {nom} » ajoute avec succes.",
        )
    except (ValueError, TypeError, KeyError) as erreur:
        return rediriger("/ajouter", erreur=f"Erreur : {erreur}")


@app.post("/ajouter/note")
async def ajouter_note(request: Request):
    try:
        form = await request.form()
        nom_etudiant = str(form["etudiant"])
        matiere = str(form["matiere"]).strip()
        note = float(form["note"])

        etudiant = ecole.rechercher(nom_etudiant)
        if not isinstance(etudiant, Etudiant):
            raise ValueError("Etudiant introuvable.")

        etudiant.ajouter_note(matiere, note)         # entities/etudiant.py
        return rediriger(
            "/ajouter",
            succes=(
                f"Note de {note:g}/20 en {matiere} "
                f"enregistree pour {nom_etudiant}."
            ),
        )
    except (ValueError, TypeError, KeyError) as erreur:
        return rediriger("/ajouter", erreur=f"Erreur : {erreur}")


@app.post("/supprimer")
async def supprimer(request: Request):
    try:
        form = await request.form()
        nom = str(form["nom"]).strip()
        ecole.supprimer_personne(nom)                # entities/ecole.py
        return rediriger("/etudiants", succes=f"Personne « {nom} » supprimee.")
    except (ValueError, TypeError, KeyError) as erreur:
        return rediriger("/etudiants", erreur=f"Erreur : {erreur}")


# --------------------------------------------------------------------- #

if __name__ == "__main__":
    import os

    import uvicorn

    port = int(os.environ.get("PORT", 8000))
    print(f"Gestion Ecole : ouvrez http://localhost:{port} dans votre navigateur.", flush=True)
    uvicorn.run(app, host="0.0.0.0", port=port, log_level="info")
