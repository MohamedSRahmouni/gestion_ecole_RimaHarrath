# Gestion Ecole

Application web en Python (FastAPI) pour gerer les etudiants, les professeurs et les notes. Elle propose un tableau de bord, une liste des etudiants et des professeurs, un classement et des formulaires d’ajout. Le profil affiche dans la demonstration est celui de **Rima Harrath** ; il n’y a pas de systeme de connexion.

## 1. Prerequis

- **Python 3.10 ou plus recent** (3.11 recommande), avec `pip` et `venv`.
- **Git** si vous souhaitez cloner le depot. Sinon, telechargez et decompressez le projet.
- **PostgreSQL** avec les outils `psql` et `createdb` uniquement si vous souhaitez conserver les donnees entre les redemarrages. Il n’est pas necessaire pour essayer l’application : elle peut fonctionner en memoire avec des donnees de demonstration.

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

Ouvrez ensuite **http://localhost:8000** dans votre navigateur. La documentation interactive de l’API est disponible sur **http://localhost:8000/docs**. Laissez le terminal ouvert ; pour arreter le serveur, appuyez sur `Ctrl+C`.

Pour le developpement, cette commande alternative redemarre le serveur automatiquement apres une modification du code :

```bash
python -m uvicorn app:app --reload
```

Si le port 8000 est deja utilise, lancez le serveur sur un autre port puis ouvrez **http://localhost:8001** :

```bash
python -m uvicorn app:app --port 8001
```

Au premier lancement, sans PostgreSQL accessible, l’application utilise automatiquement les donnees de demonstration en memoire. Les ajouts, modifications et suppressions sont alors perdus au redemarrage. Le message `[PostgreSQL] Connexion impossible` dans le terminal est attendu si PostgreSQL n’est pas disponible ; il n’empeche pas le fonctionnement en memoire.

## 5. Facultatif : activer PostgreSQL

Pour conserver les donnees, demarrez votre service PostgreSQL puis creez la base et importez le schema et les donnees d’exemple :

```bash
createdb -h localhost -U postgres -W gestion_ecole
psql -h localhost -U postgres -d gestion_ecole -W -f database.sql
```

Ces commandes demandent le mot de passe du role `postgres`. Adaptez l’hote, le role ou le nom de la base a votre installation. Si la base `gestion_ecole` existe deja, ne relancez pas `createdb`.

**Attention :** `database.sql` supprime et recree les tables et leurs donnees. Executez-le uniquement sur une base vide ou de test, ou si vous souhaitez volontairement reinitialiser les donnees.

Copiez ensuite le modele de configuration :

```bash
# Linux / macOS
cp .env.example .env
```

```powershell
# Windows (PowerShell)
Copy-Item .env.example .env
```

Ouvrez `.env` et modifiez `DATABASE_URL` avec vos propres identifiants si necessaire :

```dotenv
DATABASE_URL=postgresql://postgres:VOTRE_MOT_DE_PASSE@localhost:5432/gestion_ecole
```

Le fichier `.env` est ignore par Git : ne le partagez pas. L’application lit ce fichier automatiquement ; une variable d’environnement `DATABASE_URL` deja definie a priorite. Sans `.env` ni variable, elle tente aussi l’adresse locale par defaut (`postgres:password@localhost:5432/gestion_ecole`). Si la connexion ou la lecture echoue, elle revient aux donnees en memoire. Apres avoir importe le script et configure `.env`, relancez `python app.py` ; le message `[PostgreSQL] Ecole chargee depuis la base.` confirme le chargement depuis PostgreSQL.

**Erreur `[PostgreSQL] Connexion impossible : 'utf-8' codec can't decode byte 0xe9 ...`** : le fichier `.env` n’est pas enregistre en UTF-8. C’est ce qui se passe quand on l’edite avec le Bloc-notes et qu’on choisit « ANSI » : l’accent « e » y est alors l’octet `0xE9`, qui n’existe pas en UTF-8. `db.py` relit aujourd’hui le fichier en UTF-8, puis en Windows-1252 et Latin-1, donc la connexion fonctionne quand meme ; pour faire disparaitre le message, enregistrez le fichier en UTF-8 (VS Code : barre de statut → encodage → **Save with Encoding** → **UTF-8**). Verifiez aussi que le mot de passe inscrit dans `DATABASE_URL` est le bon — les accents y sont autorises.

Les autres messages `[PostgreSQL] ...` sont suivis d’une indication : `PostgreSQL n’est pas demarre` (demarrez le service), `verifiez le mot de passe` (voir `DATABASE_URL`) ou `la base n’existe pas encore` (relancez `createdb`). Tant que PostgreSQL n’est pas pret, l’application fonctionne avec les donnees de demonstration en memoire.

## 6. Facultatif : lancer la version terminal

Un menu interactif distinct est egalement disponible. Il fonctionne sans PostgreSQL et demarre avec une ecole vide ; ses donnees ne sont ni partagees avec le site ni conservees apres fermeture.

```bash
python gestion_ecole.py
```

Choisissez `0` pour quitter. Pour desactiver l’environnement virtuel apres avoir arrete l’application, utilisez `deactivate` (si vous l’avez active).
