import sqlite3
import os

DB='data/resultats.db'
print('DB path:', DB)
print('Exists:', os.path.exists(DB))
if not os.path.exists(DB):
    print('DB not found, exiting')
    exit(1)
conn=sqlite3.connect(DB)
c=conn.cursor()

def safe_count(q):
    try:
        c.execute(q)
        return c.fetchone()[0]
    except Exception as e:
        return f'ERROR: {e}'

print('notes_ue:', safe_count('SELECT COUNT(*) FROM notes_ue'))
print('bulletins_consolides:', safe_count('SELECT COUNT(*) FROM bulletins_consolides'))
print('bulletins_with_avg NOT NULL:', safe_count("SELECT COUNT(*) FROM bulletins_consolides WHERE moyenne_generale IS NOT NULL"))
print('bulletins_with_avg >0:', safe_count("SELECT COUNT(*) FROM bulletins_consolides WHERE moyenne_generale IS NOT NULL AND moyenne_generale > 0"))
print('etudiants:', safe_count('SELECT COUNT(*) FROM etudiants'))

# show examples
try:
    c.execute("SELECT etudiant_id, moyenne_generale, mention, statut FROM bulletins_consolides LIMIT 5")
    rows=c.fetchall()
    print('examples:', rows)
except Exception as e:
    print('examples error:', e)

conn.close()
