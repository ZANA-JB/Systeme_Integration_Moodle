import sys
from pathlib import Path

# Ensure project's src directory is importable
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root / 'src'))

from database import ResultsDatabase

if __name__ == '__main__':
    db = ResultsDatabase(str(project_root / 'data' / 'resultats.db'))
    conn = db.get_connection()
    cur = conn.cursor()
    print('DB path:', db.db_path)
    cur.execute("SELECT COUNT(*) FROM notes_ue")
    print('notes_ue:', cur.fetchone()[0])
    cur.execute("SELECT COUNT(*) FROM bulletins_consolides")
    print('bulletins_consolides:', cur.fetchone()[0])
    cur.execute("SELECT COUNT(*) FROM bulletins_consolides WHERE moyenne_generale IS NOT NULL AND moyenne_generale>0")
    print('bulletins_with_avg>0:', cur.fetchone()[0])
    cur.execute("SELECT COUNT(*) FROM etudiants")
    print('etudiants:', cur.fetchone()[0])
    cur.execute("SELECT etudiant_id, moyenne_generale, mention, statut FROM bulletins_consolides LIMIT 5")
    rows = cur.fetchall()
    print('sample bulletins:', rows)
    conn.close()