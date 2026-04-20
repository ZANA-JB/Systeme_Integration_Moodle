import sqlite3
from pathlib import Path

files = [
    Path('data/resultats.db'),
    Path('data/resultats_backup_before_fix_20251115145420.db'),
    Path('data/test_resultats.db'),
    Path('data/test_corrections.db'),
    Path('src/data/resultats.db')
]

for f in files:
    print('\nDB:', f)
    if not f.exists():
        print('  MISSING')
        continue
    conn = sqlite3.connect(str(f))
    cur = conn.cursor()
    for t in ['utilisateurs','etudiants','notes_ue','notes','matieres','unites_enseignement','bulletins_consolides','resultats','logs_connexion']:
        try:
            cur.execute(f'SELECT COUNT(*) FROM {t}')
            print(f'  {t:20} ->', cur.fetchone()[0])
        except Exception as e:
            print(f'  {t:20} -> ERROR')
    conn.close()