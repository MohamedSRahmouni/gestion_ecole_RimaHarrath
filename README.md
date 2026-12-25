# Gestion Ecole

Application web en Python (FastAPI) pour gerer les etudiants, les professeurs et les notes. Elle propose un tableau de bord, une liste des etudiants et des professeurs, un classement et des formulaires d’ajout. Le profil affiche dans la demonstration est celui de **Rima Harrath** ; il n’y a pas de systeme de connexion.

## 1. Prerequis

- **Python 3.10 ou plus recent** (3.11 recommande), avec `pip` et `venv`.
- **Git** si vous souhaitez cloner le depot. Sinon, telechargez et decompressez le projet.

## 2. Recuperer le projet

Si vous n’avez pas encore le projet :

```bash
git clone https://github.com/MohamedSRahmouni/gestion_ecole_RimaHarrath.git
cd gestion_ecole_RimaHarrath
```

Si le projet est deja sur votre ordinateur, ouvrez un terminal a sa racine (le dossier contenant `app.py` et `requirements.txt`). Toutes les commandes ci-dessous sont a executer depuis ce dossier.

## 3. Installer les dependances

### Linux / macOS

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Windows (PowerShell)

```powershell
py --version
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Si PowerShell bloque l’activation, vous pouvez utiliser directement l’interpreteur de l’environnement, sans changer la politique d’execution :

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Si `py` n’est pas disponible sous Windows, essayez `python` a la place. Sous Linux, si la commande `venv` echoue, installez le paquet `python3-venv` de votre distribution, puis reessayez.

## 4. Lancer l’application

Avec l’environnement active :

```bash
python app.py
```

Attendez le message `Application startup complete` dans le terminal, puis ouvrez **http://localhost:8000** dans votre navigateur. Le terminal reste ouvert et attend les requetes : c’est normal. La documentation interactive de l’API est disponible sur **http://localhost:8000/docs**. Pour arreter le serveur, appuyez sur `Ctrl+C`.

Pour le developpement, cette commande alternative redemarre le serveur automatiquement apres une modification du code :

```bash
python -m uvicorn app:app --reload
```

Si le port 8000 est deja utilise, lancez le serveur sur un autre port puis ouvrez **http://localhost:8001** :

```bash
python -m uvicorn app:app --port 8001
```

L’application demarre avec un jeu de donnees de demonstration et fonctionne en memoire : les ajouts, modifications et suppressions sont conserves pendant la duree de la session mais sont perdus au redemarrage du serveur. Aucune base de donnees n’est requise.

## 5. Facultatif : lancer la version terminal

Un menu interactif distinct est egalement disponible. Il fonctionne en memoire et demarre avec une ecole vide ; ses donnees ne sont ni partagees avec le site ni conservees apres fermeture.

```bash
python gestion_ecole.py
```

Choisissez `0` pour quitter. Pour desactiver l’environnement virtuel apres avoir arrete l’application, utilisez `deactivate` (si vous l’avez active).

## 6. Tests automatises

Le projet est couvert par **36 tests** (`pytest`) : 24 tests unitaires sur le modele objet
et 12 tests d'integration sur les pages et formulaires.

```bash
python -m pip install pytest
python -m pytest -v
```

Resultat attendu : `36 passed`. La sortie complete est archivee dans
`docs/resultats_pytest.txt`. Une demonstration commentee des concepts POO est egalement
disponible :

```bash
python demo_poo.py
```

## 7. Documentation et presentation

- `Presentation_POO_Gestion_Ecole_Rima_Harrath.pdf` : presentation du projet (19 pages) —
  presentation, diagramme UML, explication des concepts (classe/objet, heritage,
  encapsulation, polymorphisme, controle d'erreur), tests et execution.
- `docs/Documentation_POO_Gestion_Ecole.md` : documentation technique complete.
- `docs/generate_presentation.py` : regenere le PDF (`python -m pip install reportlab`
  puis `python docs/generate_presentation.py`).
