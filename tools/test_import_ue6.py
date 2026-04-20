import sys
from pathlib import Path
# ensure src is importable when running tools scripts
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'src'))
from csv_import_manager import CSVImportManager
from database import ResultsDatabase

p = Path('data') / 'Sujet dexamen UE 6 Enjeux et planification énergétiques-Juin 2025_notes.xlsx'
print('FILE EXISTS:', p.exists(), '->', p)

db = ResultsDatabase('data/resultats.db')
manager = CSVImportManager(db)

print('START IMPORT')
ok = manager.import_csv_to_database(str(p), create_if_missing=True, importe_par=None)
print('END IMPORT', ok)
