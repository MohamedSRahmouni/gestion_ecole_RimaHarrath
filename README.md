# Gestion École

Application web en Python (FastAPI) pour gérer les étudiants, les professeurs et les notes. Elle propose un tableau de bord, une liste des étudiants et des professeurs, un classement et des formulaires d’ajout. Le profil affiché dans la démonstration est celui de **Rima Harrath** ; il n’y a pas de système de connexion.

## 1. Prérequis

- **Python 3.10 ou plus récent** (3.11 recommandé), avec `pip` et `venv`.
- **Git** si vous souhaitez cloner le dépôt. Sinon, téléchargez et décompressez le projet.
- **PostgreSQL** avec les outils `psql` et `createdb` uniquement si vous souhaitez conserver les données entre les redémarrages. Il n’est pas nécessaire pour essayer l’application : elle peut fonctionner en mémoire avec des données de démonstration.

## 2. Récupérer le projet

Si vous n’avez pas encore le projet :

```bash
git clone https://github.com/MohamedSRahmouni/gestion_ecole_RimaHarrath.git
cd gestion_ecole_RimaHarrath
```

Si le projet est déjà sur votre ordinateur, ouvrez un terminal à sa racine (le dossier contenant `app.py` et `requirements.txt`). Toutes les commandes ci-dessous sont à exécuter depuis ce dossier.

## 3. Installer les dépendances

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

Si PowerShell bloque l’activation, vous pouvez utiliser directement l’interpréteur de l’environnement, sans changer la politique d’exécution :

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Si `py` n’est pas disponible sous Windows, essayez `python` à la place. Sous Linux, si la commande `venv` échoue, installez le paquet `python3-venv` de votre distribution, puis réessayez.

## 4. Lancer l’application

Avec l’environnement activé :

```bash
python app.py
```

Ouvrez ensuite **http://localhost:8000** dans votre navigateur. La documentation interactive de l’API est disponible sur **http://localhost:8000/docs**. Laissez le terminal ouvert ; pour arrêter le serveur, appuyez sur `Ctrl+C`.

Pour le développement, cette commande alternative redémarre le serveur automatiquement après une modification du code :

```bash
python -m uvicorn app:app --reload
```

Si le port 8000 est déjà utilisé, lancez le serveur sur un autre port puis ouvrez **http://localhost:8001** :

```bash
python -m uvicorn app:app --port 8001
```

Au premier lancement, sans PostgreSQL accessible, l’application utilise automatiquement les données de démonstration en mémoire. Les ajouts, modifications et suppressions sont alors perdus au redémarrage. Le message `[PostgreSQL] Connexion impossible` dans le terminal est attendu si PostgreSQL n’est pas disponible ; il n’empêche pas le fonctionnement en mémoire.

## 5. Facultatif : activer PostgreSQL

Pour conserver les données, démarrez votre service PostgreSQL puis créez la base et importez le schéma et les données d’exemple :

```bash
createdb -h localhost -U postgres -W gestion_ecole
psql -h localhost -U postgres -d gestion_ecole -W -f database.sql
```

Ces commandes demandent le mot de passe du rôle `postgres`. Adaptez l’hôte, le rôle ou le nom de la base à votre installation. Si la base `gestion_ecole` existe déjà, ne relancez pas `createdb`.

**Attention :** `database.sql` supprime et recrée les tables et leurs données. Exécutez-le uniquement sur une base vide ou de test, ou si vous souhaitez volontairement réinitialiser les données.

Copiez ensuite le modèle de configuration :

```bash
# Linux / macOS
cp .env.example .env
```

```powershell
# Windows (PowerShell)
Copy-Item .env.example .env
```

Ouvrez `.env` et modifiez `DATABASE_URL` avec vos propres identifiants si nécessaire :

```dotenv
DATABASE_URL=postgresql://postgres:VOTRE_MOT_DE_PASSE@localhost:5432/gestion_ecole
```

Le fichier `.env` est ignoré par Git : ne le partagez pas. L’application lit ce fichier automatiquement ; une variable d’environnement `DATABASE_URL` déjà définie a priorité. Sans `.env` ni variable, elle tente aussi l’adresse locale par défaut (`postgres:password@localhost:5432/gestion_ecole`). Si la connexion ou la lecture échoue, elle revient aux données en mémoire. Après avoir importé le script et configuré `.env`, relancez `python app.py` ; le message `[PostgreSQL] École chargée depuis la base.` confirme le chargement depuis PostgreSQL.

**Erreur `[PostgreSQL] Connexion impossible : 'utf-8' codec can't decode byte 0xe9 ...`** : le fichier `.env` n’est pas enregistré en UTF-8. C’est ce qui se passe quand on l’édite avec le Bloc-notes et qu’on choisit « ANSI » : l’accent « é » y est alors l’octet `0xE9`, qui n’existe pas en UTF-8. `db.py` relit aujourd’hui le fichier en UTF-8, puis en Windows-1252 et Latin-1, donc la connexion fonctionne quand même ; pour faire disparaître le message, enregistrez le fichier en UTF-8 (VS Code : barre de statut → encodage → **Save with Encoding** → **UTF-8**). Vérifiez aussi que le mot de passe inscrit dans `DATABASE_URL` est le bon — les accents y sont autorisés.

Les autres messages `[PostgreSQL] ...` sont suivis d’une indication : `PostgreSQL n’est pas démarré` (démarrez le service), `vérifiez le mot de passe` (voir `DATABASE_URL`) ou `la base n’existe pas encore` (relancez `createdb`). Tant que PostgreSQL n’est pas prêt, l’application fonctionne avec les données de démonstration en mémoire.

## 6. Facultatif : lancer la version terminal

Un menu interactif distinct est également disponible. Il fonctionne sans PostgreSQL et démarre avec une école vide ; ses données ne sont ni partagées avec le site ni conservées après fermeture.

```bash
python gestion_ecole.py
```

Choisissez `0` pour quitter. Pour désactiver l’environnement virtuel après avoir arrêté l’application, utilisez `deactivate` (si vous l’avez activé).
