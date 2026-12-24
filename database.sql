-- ===================================================================== --
--  Gestion Ecole — script PostgreSQL
--  Ecole des Ingenieurs
--
--  Execution (valeurs reelles) — PostgreSQL installe localement, sans Docker :
--      createdb gestion_ecole
--      psql -U postgres -d gestion_ecole -f database.sql
--  (si le mot de passe est demande : ajouter -W)
--
--  Ce script recree le schema et le jeu de donnees d'exemple identique
--  a l'application FastAPI (app.py) : memes etudiants, professeurs, notes.
--
--  Ensuite, connectez l'application (ou copiez .env.example vers .env) :
--      export DATABASE_URL=postgresql://postgres:password@localhost:5432/gestion_ecole
--      .venv/bin/python app.py
-- ===================================================================== --

-- Nettoyage (script re-executable)
DROP TABLE IF EXISTS notes CASCADE;
DROP TABLE IF EXISTS professeur_matieres CASCADE;
DROP TABLE IF EXISTS etudiants CASCADE;
DROP TABLE IF EXISTS professeurs CASCADE;
DROP VIEW IF EXISTS v_moyennes;

-- --------------------------------------------------------------------- --
-- 1. TABLES
-- --------------------------------------------------------------------- --

-- Les etudiants (classe Etudiant de entities/etudiant.py)
CREATE TABLE etudiants (
    id   SERIAL PRIMARY KEY,
    nom  VARCHAR(100) NOT NULL UNIQUE,
    age  INTEGER NOT NULL CHECK (age BETWEEN 3 AND 100)
);

-- Les professeurs (classe Professeur de entities/professeur.py)
CREATE TABLE professeurs (
    id   SERIAL PRIMARY KEY,
    nom  VARCHAR(100) NOT NULL UNIQUE,
    age  INTEGER NOT NULL CHECK (age BETWEEN 3 AND 100)
);

-- Les matieres enseignees (Professeur.matieres — au moins une matiere)
CREATE TABLE professeur_matieres (
    professeur_id INTEGER NOT NULL
        REFERENCES professeurs (id) ON DELETE CASCADE,
    matiere       VARCHAR(100) NOT NULL,
    PRIMARY KEY (professeur_id, matiere),
    CHECK (LENGTH(TRIM(matiere)) > 0)
);

-- Les notes (Etudiant.ajouter_note — une note par matiere et par etudiant,
-- comme le dictionnaire Etudiant._notes qui ecrase la valeur existante)
CREATE TABLE notes (
    id            SERIAL PRIMARY KEY,
    etudiant_id   INTEGER NOT NULL
        REFERENCES etudiants (id) ON DELETE CASCADE,
    matiere       VARCHAR(100) NOT NULL,
    note          NUMERIC(4, 2) NOT NULL CHECK (note BETWEEN 0 AND 20),
    date_creation DATE NOT NULL DEFAULT CURRENT_DATE,
    UNIQUE (etudiant_id, matiere),
    CHECK (LENGTH(TRIM(matiere)) > 0)
);

CREATE INDEX idx_notes_etudiant ON notes (etudiant_id);

-- --------------------------------------------------------------------- --
-- 2. VUE : moyenne par etudiant (equivalent de Etudiant.moyenne())
-- --------------------------------------------------------------------- --

CREATE OR REPLACE VIEW v_moyennes AS
SELECT
    e.id,
    e.nom,
    e.age,
    COUNT(n.id)      AS nb_notes,
    ROUND(AVG(n.note), 2) AS moyenne
FROM etudiants e
LEFT JOIN notes n ON n.etudiant_id = e.id
GROUP BY e.id, e.nom, e.age
ORDER BY moyenne DESC NULLS LAST;

-- --------------------------------------------------------------------- --
-- 3. DONNEES D'EXEMPLE (identiques a la demo de app.py)
-- --------------------------------------------------------------------- --

INSERT INTO etudiants (nom, age) VALUES
    ('Sarah Ben Ahmed', 22),
    ('Yassine Laabidi', 20),
    ('Rima Harrath',   21),
    ('Ines Kammoun',    23),
    ('Hichem Trabelsi', 19),
    ('Rania Bouzid',    22),
    ('Omar Khelifi',    20);

INSERT INTO professeurs (nom, age) VALUES
    ('Fatma Ben Salah', 45),
    ('Karim Ayari',     34),
    ('Salma Laroui',    29),
    ('Mehdi Jlassi',    41);

INSERT INTO professeur_matieres (professeur_id, matiere)
SELECT p.id, m.matiere
FROM professeurs p
JOIN (VALUES
    ('Fatma Ben Salah', 'Mathematiques'),
    ('Fatma Ben Salah', 'Physique'),
    ('Karim Ayari',     'Algorithmique'),
    ('Karim Ayari',     'Base de donnees'),
    ('Salma Laroui',    'Anglais'),
    ('Mehdi Jlassi',    'Philosophie'),
    ('Mehdi Jlassi',    'Histoire')
) AS m (nom, matiere) ON m.nom = p.nom;

INSERT INTO notes (etudiant_id, matiere, note)
SELECT e.id, n.matiere, n.note
FROM etudiants e
JOIN (VALUES
    ('Sarah Ben Ahmed', 'Mathematiques',   18.00),
    ('Sarah Ben Ahmed', 'Algorithmique',   17.00),
    ('Sarah Ben Ahmed', 'Physique',        16.00),
    ('Sarah Ben Ahmed', 'Anglais',         16.00),
    ('Sarah Ben Ahmed', 'Philosophie',     15.00),
    ('Sarah Ben Ahmed', 'Base de donnees', 15.00),

    ('Yassine Laabidi', 'Mathematiques',   16.00),
    ('Yassine Laabidi', 'Algorithmique',   16.00),
    ('Yassine Laabidi', 'Physique',        15.00),
    ('Yassine Laabidi', 'Anglais',         15.00),
    ('Yassine Laabidi', 'Philosophie',     15.00),

    ('Rima Harrath',   'Mathematiques',   17.00),
    ('Rima Harrath',   'Algorithmique',   15.00),
    ('Rima Harrath',   'Physique',        14.00),
    ('Rima Harrath',   'Philosophie',     13.00),
    ('Rima Harrath',   'Anglais',         13.50),

    ('Ines Kammoun',    'Mathematiques',   14.00),
    ('Ines Kammoun',    'Algorithmique',   13.00),
    ('Ines Kammoun',    'Physique',        13.00),
    ('Ines Kammoun',    'Anglais',         12.50),

    ('Hichem Trabelsi', 'Mathematiques',   12.00),
    ('Hichem Trabelsi', 'Algorithmique',   11.00),
    ('Hichem Trabelsi', 'Physique',        12.00),
    ('Hichem Trabelsi', 'Anglais',         12.00),

    ('Rania Bouzid',    'Mathematiques',   10.00),
    ('Rania Bouzid',    'Physique',         9.00)

    -- Omar Khelifi : aucun etudiant note (aucune ligne)
) AS n (nom, matiere, note) ON n.nom = e.nom;

-- --------------------------------------------------------------------- --
-- 4. VERIFICATION
-- --------------------------------------------------------------------- --

-- Classement des etudiants par moyenne
SELECT
    ROW_NUMBER() OVER (ORDER BY moyenne DESC NULLS LAST) AS rang,
    nom,
    age,
    nb_notes,
    COALESCE(moyenne::text, 'aucune note') AS moyenne
FROM v_moyennes;

-- Qui enseigne quoi ?
SELECT p.nom AS professeur, string_agg(m.matiere, ', ' ORDER BY m.matiere) AS matieres
FROM professeurs p
JOIN professeur_matieres m ON m.professeur_id = p.id
GROUP BY p.nom
ORDER BY p.nom;
