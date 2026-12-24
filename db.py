"""Pont optionnel entre l'application FastAPI et PostgreSQL.

Preparation (vraies valeurs de connexion) :
    1. executer le script database.sql sur votre base :
         psql -U postgres -d gestion_ecole -f database.sql
    2. definir la variable d'environnement DATABASE_URL :
         export DATABASE_URL=postgresql://postgres:password@localhost:5432/gestion_ecole
       ou simplement copier le modele :  cp .env.example .env
       (db.py lit automatiquement le fichier .env s'il existe ; la variable
       d'environnement reelle reste prioritaire sur le fichier)
       Le fichier .env est relu en UTF-8, puis en Windows-1252 et Latin-1 :
       un fichier enregistre en « ANSI » par le Bloc-notes (accent « e »
       = octet 0xE9) reste utilisable.

Sans DATABASE_URL, ces fonctions renvoient None / False et l'application
fonctionne en memoire (donnees de demonstration).

sauvegarder_ecole() reecrit le contenu de l'ecole dans la base a chaque
mutation (jeu de donnees petit : etudiants / professeurs / notes).
"""

import os

from entities.ecole import Ecole
from entities.etudiant import Etudiant
from entities.professeur import Professeur

# URL reelle de la base (POSTGRES_USER=postgres, POSTGRES_PASSWORD=password,
# POSTGRES_DB=gestion_ecole) — utilisee si .env et DATABASE_URL sont absents
URL_POSTGRES = "postgresql://postgres:password@localhost:5432/gestion_ecole"


# Encodages testes pour le fichier .env, dans l'ordre :
#   utf-8-sig -> UTF-8, avec ou sans BOM (recommande)
#   cp1252    -> « ANSI » de Windows (Notepad, editeurs anciens)
#   latin-1   -> ne peut jamais echouer, filet de securite
ENCODAGES_ENV = ("utf-8-sig", "cp1252", "latin-1")

_averti_encodage = False


def _decoder_fichier_env(brut):
    """Decode le contenu brut du fichier .env.

    Un `.env` enregistre par un editeur Windows en « ANSI » contient des
    octets comme 0xE9 (« e ») qui ne sont pas de l'UTF-8 : on essaie donc
    plusieurs encodages avant d'abandonner.
    """
    global _averti_encodage

    for encodage in ENCODAGES_ENV:
        try:
            texte = brut.decode(encodage)
        except UnicodeDecodeError:
            continue

        if encodage != "utf-8-sig" and not _averti_encodage:
            _averti_encodage = True
            print(
                f"[PostgreSQL] Le fichier .env n'est pas en UTF-8 "
                f"(decodage {encodage})."
            )
        return texte

    return ""


def _charger_fichier_env():
    """Charge les variables d'un fichier .env (non versionne) dans l'environnement.

    Le fichier est relu quelle que soit son encodage (UTF-8, Windows-1252,
    Latin-1). Une variable deja definie dans l'environnement reste
    prioritaire.
    """
    chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")

    if not os.path.isfile(chemin):
        return

    try:
        with open(chemin, "rb") as fichier:
            brut = fichier.read()
    except OSError as erreur:
        print(f"[PostgreSQL] Lecture de .env impossible : {erreur}")
        return

    if not brut.strip():
        return

    for ligne in _decoder_fichier_env(brut).splitlines():
        ligne = ligne.strip()
        if not ligne or ligne.startswith("#") or "=" not in ligne:
            continue
        cle, _, valeur = ligne.partition("=")
        cle = cle.strip()
        if not cle:
            continue
        os.environ.setdefault(cle, valeur.strip().strip('"').strip("'"))


def _nettoyer_url(url):
    """Rend l'URL de connexion exploitable quel que soit son encodage d'origine.

    Une variable d'environnement contenant des octets non UTF-8 se retrouve
    sous forme de caracteres « surrogate » : on les re-interprete en
    Windows-1252 pour retrouver le caractere d'origine (0xE9 -> « e »).
    """
    if not isinstance(url, str):
        return url

    if any("\udc80" <= caractere <= "\udcff" for caractere in url):
        try:
            url = url.encode("utf-8", "surrogateescape").decode("cp1252")
        except (UnicodeEncodeError, UnicodeDecodeError):
            url = url.encode("utf-8", "replace").decode("utf-8", "replace")

    return url


def _connexion():
    _charger_fichier_env()
    url = _nettoyer_url(os.environ.get("DATABASE_URL", URL_POSTGRES))
    import psycopg2  # import tardif : sans psycopg2 installe, inutile

    return psycopg2.connect(url)


def _indice(erreur):
    """Indication courte pour comprendre un echec de connexion ou de lecture."""
    if isinstance(erreur, UnicodeError):
        return (
            "  -> chaine de connexion mal encodee : "
            "enregistrez le fichier .env en UTF-8"
        )

    texte = str(erreur)

    if "Connection refused" in texte or "could not connect" in texte.lower():
        return "  -> PostgreSQL n'est pas demarre (ou pas sur ce port)"

    if "password authentication" in texte.lower():
        return "  -> verifiez le mot de passe dans DATABASE_URL"

    if "does not exist" in texte:
        return "  -> la base n'existe pas encore : createdb -U postgres gestion_ecole"

    return ""


def charger_ecole():
    """Charge professeurs, etudiants et notes depuis PostgreSQL.

    Renvoie un objet Ecole, ou None si DATABASE_URL n'est pas defini
    ou si la connexion echoue (l'application bascule alors en memoire).
    """
    try:
        conn = _connexion()
    except Exception as erreur:
        print(f"[PostgreSQL] Connexion impossible : {erreur}{_indice(erreur)}")
        return None

    if conn is None:
        return None

    try:
        ecole = Ecole("des Ingenieurs")

        with conn.cursor() as cur:
            # Matieres par professeur
            cur.execute(
                "SELECT professeur_id, matiere "
                "FROM professeur_matieres ORDER BY professeur_id, matiere"
            )
            matieres = {}
            for pid, matiere in cur.fetchall():
                matieres.setdefault(pid, []).append(matiere)

            # Professeurs
            cur.execute("SELECT id, nom, age FROM professeurs ORDER BY id")
            for pid, nom, age in cur.fetchall():
                if matieres.get(pid):
                    ecole.ajouter_personne(
                        Professeur(nom, age, matieres[pid])
                    )

            # Notes par etudiant
            cur.execute(
                "SELECT etudiant_id, matiere, note FROM notes "
                "ORDER BY etudiant_id, id"
            )
            notes = {}
            for eid, matiere, note in cur.fetchall():
                notes.setdefault(eid, []).append((matiere, float(note)))

            # Etudiants
            cur.execute("SELECT id, nom, age FROM etudiants ORDER BY id")
            for eid, nom, age in cur.fetchall():
                etudiant = Etudiant(nom, age)
                for matiere, note in notes.get(eid, []):
                    etudiant.ajouter_note(matiere, note)
                ecole.ajouter_personne(etudiant)

        return ecole

    except Exception as erreur:
        print(f"[PostgreSQL] Lecture impossible : {erreur}")
        return None

    finally:
        conn.close()


def sauvegarder_ecole(ecole):
    """Reecrit l'etat complet de l'ecole dans PostgreSQL (transaction).

    Renvoie True si la sauvegarde a reussi, False sinon (ou si
    DATABASE_URL n'est pas defini).
    """
    try:
        conn = _connexion()
    except Exception as erreur:
        print(f"[PostgreSQL] Connexion impossible : {erreur}{_indice(erreur)}")
        return False

    if conn is None:
        return False

    try:
        with conn:
            with conn.cursor() as cur:
                # On repart d'une base propre (reecriture complete)
                cur.execute("DELETE FROM notes")
                cur.execute("DELETE FROM professeur_matieres")
                cur.execute("DELETE FROM professeurs")
                cur.execute("DELETE FROM etudiants")

                for personne in ecole.liste_personnes:
                    if isinstance(personne, Professeur):
                        cur.execute(
                            "INSERT INTO professeurs (nom, age) "
                            "VALUES (%s, %s) RETURNING id",
                            (personne.nom, personne.age),
                        )
                        pid = cur.fetchone()[0]
                        for matiere in personne.matieres:
                            cur.execute(
                                "INSERT INTO professeur_matieres "
                                "(professeur_id, matiere) VALUES (%s, %s)",
                                (pid, matiere),
                            )

                    elif isinstance(personne, Etudiant):
                        cur.execute(
                            "INSERT INTO etudiants (nom, age) "
                            "VALUES (%s, %s) RETURNING id",
                            (personne.nom, personne.age),
                        )
                        eid = cur.fetchone()[0]
                        for matiere, note in personne.notes.items():
                            cur.execute(
                                "INSERT INTO notes "
                                "(etudiant_id, matiere, note) "
                                "VALUES (%s, %s, %s)",
                                (eid, matiere, note),
                            )

        return True

    except Exception as erreur:
        print(f"[PostgreSQL] Sauvegarde impossible : {erreur}")
        return False

    finally:
        conn.close()
