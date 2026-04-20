# Script helper to create a fresh test database and populate it with minimal demo data
# Usage: py -3 scripts\create_test_db.py

import sys
from pathlib import Path
import shutil
import pandas as pd

# Ensure src is importable
repo_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(repo_root / 'src'))

try:
    from database import ResultsDatabase
except Exception as e:
    print("Erreur import ResultsDatabase:", e)
    raise

DB_PATH = repo_root / 'data' / 'resultats.db'
BACKUP_DIR = repo_root / 'data'

# 1) Backup existing DB if present
if DB_PATH.exists():
    bak_name = DB_PATH.with_suffix('.db.' + __import__('datetime').datetime.now().strftime('%Y%m%d%H%M%S') + '.bak')
    print(f"Sauvegarde de la base existante -> {bak_name}")
    shutil.copy2(DB_PATH, bak_name)
    try:
        DB_PATH.unlink()
        print("Ancienne base supprimée.")
    except Exception as e:
        print("Impossible de supprimer l'ancienne base:", e)
        sys.exit(1)

# 2) Create new DB
db = ResultsDatabase(str(DB_PATH))

# ============================================================
# INSERTION DES 3 UTILISATEURS DE TEST
# ============================================================
def insert_user_if_not_exists(username, plain_password, nom, prenom, role):
    """
    Insère un utilisateur si son username n'existe pas déjà.
    """
    import hashlib
    pwd_hash = hashlib.sha256(plain_password.encode()).hexdigest()

    conn = db.get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM utilisateurs WHERE username=?", (username,))
    exists = cur.fetchone()[0]

    if exists == 0:
        cur.execute(
            """
            INSERT INTO utilisateurs (username, password_hash, nom, prenom, role, actif)
            VALUES (?, ?, ?, ?, ?, 1)
            """,
            (username, pwd_hash, nom, prenom, role)
        )
        conn.commit()
        print(f"Utilisateur créé -> {username} / {plain_password}")
    else:
        print(f"Utilisateur existe déjà -> {username}")

    conn.close()


# --- Admin ---
insert_user_if_not_exists(
    username="admin",
    plain_password="admin123",
    nom="Administrateur",
    prenom="System",
    role="admin"
)

# --- Enseignant ---
insert_user_if_not_exists(
    username="enseignant",
    plain_password="prof123",
    nom="Professeur",
    prenom="Demo",
    role="enseignant"
)

# --- Étudiant ---
insert_user_if_not_exists(
    username="etudiant1",
    plain_password="etud123",
    nom="Etudiant",
    prenom="Test",
    role="etudiant"
)

# ============================================================

# Insert demo student + subject & notes
try:
    et_id = db.insert_student('Dupont', 'Alice')
    ue_id = db.insert_subject('Mathématiques', 1.0)

    df_demo = pd.DataFrame([{
        'etudiant': 'Alice Dupont',
        'matiere': 'Mathématiques',
        'note': 15.0,
        'coefficient': 1.0,
        'session': 'Session 1'
    }])

    db.consolidate_notes(df_demo, user_id=None, source='test')
    print("Notes de démonstration insérées.")

    result = db.generer_bulletins_consolides()
    print("Résultat génération bulletins:", result)

    indicateurs = db.calculer_indicateurs_performance()
    print("Indicateurs calculés:", indicateurs)

except Exception as e:
    print("Erreur insertion données de test:", e)
    raise

print("Terminé. Base de test créée:", DB_PATH)
