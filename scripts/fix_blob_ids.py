"""
Script de correction: remplace les valeurs BLOB stockées dans
`bulletins_consolides.etudiant_id` par des entiers (little-endian).
Fait une sauvegarde de la base avant modification.
"""
import sqlite3
import os
import shutil
from datetime import datetime

DB = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'data', 'resultats.db'))
BACKUP = DB.replace('.db', f'_backup_before_fix_{datetime.now().strftime("%Y%m%d%H%M%S")}.db')

print('DB path:', DB)
if not os.path.isfile(DB):
    print('ERROR: database not found')
    raise SystemExit(1)

print('Creating backup:', BACKUP)
shutil.copy(DB, BACKUP)

conn = sqlite3.connect(DB)
cur = conn.cursor()

try:
    # Find rows where etudiant_id is a blob
    cur.execute("SELECT id, etudiant_id FROM bulletins_consolides WHERE typeof(etudiant_id) = 'blob'")
    rows = cur.fetchall()
    print(f'Found {len(rows)} rows with BLOB etudiant_id')

    fixed = 0
    for row in rows:
        row_id, blob_val = row
        if blob_val is None:
            continue
        if not isinstance(blob_val, (bytes, bytearray)):
            continue
        # Convert little-endian bytes to integer
        try:
            if len(blob_val) == 0:
                continue
            # Limit length to 8 for safety
            if len(blob_val) > 8:
                print(f'Skipping id {row_id} (blob too long: {len(blob_val)})')
                continue
            new_id = int.from_bytes(blob_val, byteorder='little', signed=False)
            print(f'Row {row_id}: blob {blob_val!r} -> int {new_id}')
            # Update the row with integer value
            cur.execute('UPDATE bulletins_consolides SET etudiant_id = ? WHERE id = ?', (new_id, row_id))
            fixed += 1
        except Exception as e:
            print('Error converting row', row_id, e)
            continue

    conn.commit()
    print(f'Fixed {fixed} rows')

    # Additional: check other tables for blob etudiant_id (notes_ue)
    cur.execute("SELECT COUNT(*) FROM sqlite_master WHERE sql LIKE '%bulletins_consolides%'")
    # report success
    print('Done')

finally:
    conn.close()
