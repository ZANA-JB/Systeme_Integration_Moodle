import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / 'src'))

from database import ResultsDatabase
from csv_import_manager import CSVImportManager
import pandas as pd

# Prepare DB and manager
db = ResultsDatabase('data/resultats.db')
manager = CSVImportManager(db)

# Ensure admin user exists
import hashlib
admin_hash = hashlib.sha256('admin123'.encode()).hexdigest()
try:
	db.add_user('admin', admin_hash, 'Admin', 'System', 'admin@test.fr', 'admin')
except Exception:
	pass

# Create a small sample DataFrame emulating Moodle export
df = pd.DataFrame([
	{'prenom': 'Alice', 'nom_famille': 'Dupont', 'Note/20,00': '15,50'},
	{'prenom': 'Bob', 'nom_famille': 'Martin', 'Note/20,00': '12,00'},
	{'prenom': 'Chloé', 'nom_famille': 'Bernard', 'Note/20,00': '8,75'},
])

# Save to CSV
csv_path = Path('data/test_moodle_import.csv')
csv_path.parent.mkdir(exist_ok=True)
df.to_csv(csv_path, index=False, sep='\t', encoding='utf-8')

print('\n=== Running import test ===')
res = manager.import_csv_to_database(str(csv_path), cohorte_id=None, importe_par=1, create_if_missing=True)
print('Import result:', res)

# Summary counts
import sqlite3
conn = sqlite3.connect('data/resultats.db')
cur = conn.cursor()
for t in ['notes_ue', 'unites_enseignement', 'etudiants', 'bulletins_consolides']:
	try:
		cur.execute(f'SELECT COUNT(*) FROM {t}')
		print(f"{t}:", cur.fetchone()[0])
	except Exception as e:
		print(f"{t}: error -> {e}")
conn.close()
