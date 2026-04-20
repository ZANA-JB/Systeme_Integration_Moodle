from src.csv_import_manager import CSVImportManager
from src.database import ResultsDatabase
from pathlib import Path

if __name__ == '__main__':
    db = ResultsDatabase('data/resultats.db')
    mgr = CSVImportManager(db)
    uploads = list(Path('data/uploads').glob('*'))
    paths = [str(p) for p in uploads]
    print('Importing files:', paths)
    stats = mgr.import_multiple_csv(paths, cohorte_id=None, importe_par=None, create_if_missing=True)
    print('Stats:', stats)
