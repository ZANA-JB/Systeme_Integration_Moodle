import sys
from pathlib import Path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root / 'src'))

from csv_import_manager import CSVImportManager
from database import ResultsDatabase


def main():
    db = ResultsDatabase(str(project_root / 'data' / 'resultats.db'))
    importer = CSVImportManager(db)

    # Collect files in data folder
    data_dir = project_root / 'data'
    files = []
    for ext in ('*.csv', '*.xlsx', '*.xls'):
        files.extend(list(data_dir.glob(ext)))

    file_paths = [str(p) for p in files]
    if not file_paths:
        print('No files found in data/ to import')
        return

    print(f'Found {len(file_paths)} files to import:')
    for p in file_paths:
        print(' -', p)

    stats = importer.import_multiple_csv(file_paths=file_paths, cohorte_id=None, importe_par=None)
    print('\nImport stats:')
    for k, v in stats.items():
        print(f'  {k}: {v}')

    # Force generation and indicators
    res = db.generer_bulletins_consolides()
    print('\nBulletin generation result:', res)
    ind = db.calculer_indicateurs_performance()
    print('\nIndicators computed:')
    print(ind)

    # Show sample bulletins
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM bulletins_consolides")
    print('\nTotal bulletins in DB:', cur.fetchone()[0])
    cur.execute("SELECT etudiant_id, moyenne_generale, mention, statut FROM bulletins_consolides LIMIT 5")
    print('Sample bulletins:', cur.fetchall())
    conn.close()

    print('\nDone. The import created/updated data and computed indicators.\n')

if __name__ == '__main__':
    main()
