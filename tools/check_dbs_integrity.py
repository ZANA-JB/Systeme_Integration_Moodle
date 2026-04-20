import sqlite3
from pathlib import Path
p = Path('data')
for f in sorted(p.glob('*.db')):
    try:
        conn = sqlite3.connect(f)
        cur = conn.execute('PRAGMA integrity_check')
        ok = cur.fetchone()[0]
        print(f.name, '=>', ok)
        conn.close()
    except Exception as e:
        print(f.name, '=> ERROR:', e)
