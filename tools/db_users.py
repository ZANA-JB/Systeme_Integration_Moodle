import sys
from pathlib import Path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root / 'src'))
from database import ResultsDatabase
if __name__ == '__main__':
    db = ResultsDatabase(str(project_root / 'data' / 'resultats.db'))
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM utilisateurs")
    print('utilisateurs:', cur.fetchone()[0])
    conn.close()