"""
Script de diagnostic rapide pour la base SQLite du projet.
Génère un fichier texte `artifacts/db_probe_output.txt` avec le résultat.
"""
import sqlite3
import os
import sys
from datetime import datetime

OUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'artifacts')
os.makedirs(OUT_DIR, exist_ok=True)
OUT_FILE = os.path.join(OUT_DIR, 'db_probe_output.txt')

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'resultats.db')
DB_PATH = os.path.abspath(DB_PATH)

lines = []
lines.append(f"DB probe executed: {datetime.now().isoformat()}")
lines.append(f"DB path: {DB_PATH}")

if not os.path.isfile(DB_PATH):
    lines.append("ERROR: database file not found")
    with open(OUT_FILE, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print('\n'.join(lines))
    sys.exit(1)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

try:
    def show_table_info(table):
        try:
            cur.execute(f"PRAGMA table_info({table})")
            info = cur.fetchall()
            lines.append(f"--- PRAGMA table_info({table}) -> {len(info)} cols")
            for col in info:
                lines.append(str(col))
        except Exception as e:
            lines.append(f"PRAGMA failed for {table}: {e}")

    tables = ['etudiants', 'notes_ue', 'unites_enseignement', 'bulletins_consolides', 'indicateurs_performance']
    for t in tables:
        show_table_info(t)

    # Counts
    for t in ['etudiants', 'notes_ue', 'bulletins_consolides', 'indicateurs_performance']:
        try:
            cur.execute(f"SELECT COUNT(*) FROM {t}")
            c = cur.fetchone()[0]
            lines.append(f"COUNT {t}: {c}")
        except Exception as e:
            lines.append(f"COUNT {t}: ERROR - {e}")

    # Sample rows with repr to reveal hidden chars and types
    def sample_rows(query, tag, limit=5):
        try:
            cur.execute(query)
            rows = cur.fetchmany(limit)
            lines.append(f"--- SAMPLE {tag}: {len(rows)} rows")
            for r in rows:
                # Show each value repr and type
                vals = []
                for v in r:
                    try:
                        vt = type(v).__name__
                        vr = repr(v)
                        vals.append(f"({vt}) {vr}")
                    except Exception as e:
                        vals.append(f"(ERR) {e}")
                lines.append(' | '.join(vals))
        except Exception as e:
            lines.append(f"SAMPLE {tag} ERROR: {e}")

    sample_rows('SELECT id, nom, prenom, email FROM etudiants LIMIT 10', 'etudiants')
    sample_rows('SELECT id, etudiant_id, ue_id, note, type_evaluation FROM notes_ue LIMIT 10', 'notes_ue')
    sample_rows('SELECT id, etudiant_id, moyenne_generale, mention, statut FROM bulletins_consolides LIMIT 10', 'bulletins_consolides')
    sample_rows('SELECT id, type_indicateur, nombre_etudiants, moyenne_generale, taux_reussite FROM indicateurs_performance ORDER BY date_calcul DESC LIMIT 10', 'indicateurs_performance')

    # Specific diagnostic: attempt to run the filtered query used in calculer_indicateurs_performance
    try:
        cur.execute("SELECT COUNT(*) FROM bulletins_consolides WHERE moyenne_generale IS NOT NULL AND moyenne_generale > 0")
        c_ok = cur.fetchone()[0]
        lines.append(f"COUNT bulletins with moyenne>0: {c_ok}")

        # Try join against etudiants
        cur.execute("SELECT COUNT(*) FROM bulletins_consolides b JOIN etudiants e ON b.etudiant_id = e.id WHERE b.moyenne_generale IS NOT NULL AND b.moyenne_generale > 0")
        c_join = cur.fetchone()[0]
        lines.append(f"COUNT bulletins join etudiants with moyenne>0: {c_join}")

    except Exception as e:
        lines.append(f"Diagnostic filtered counts error: {e}")

    # Check types of etudiant_id in bulletins_consolides table via PRAGMA table_info was earlier; show a hexdump for first etudiant_id value
    try:
        cur.execute("SELECT etudiant_id FROM bulletins_consolides LIMIT 5")
        rows = cur.fetchall()
        lines.append(f"bulletins_consolides.etudiant_id raw reprs:")
        for r in rows:
            v = r[0]
            try:
                lines.append(f"value: {repr(v)} | type: {type(v).__name__}")
                if isinstance(v, (bytes, bytearray)):
                    lines.append(f"bytes hex: {v.hex()}")
            except Exception as e:
                lines.append(f"error while showing value: {e}")
    except Exception as e:
        lines.append(f"Could not read bulletins_consolides.etudiant_id: {e}")

finally:
    try:
        conn.close()
    except:
        pass

with open(OUT_FILE, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print('\n'.join(lines))
print('\nOutput saved to:', OUT_FILE)
