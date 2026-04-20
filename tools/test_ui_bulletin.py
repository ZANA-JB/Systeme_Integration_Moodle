from src.database import ResultsDatabase
import pandas as pd
from src.report import BulletinGenerator

if __name__ == '__main__':
    db = ResultsDatabase('data/resultats.db')
    conn = db.get_connection()
    q = '''
    SELECT 
        e.nom || ' ' || COALESCE(e.prenom, '') as etudiant,
        m.nom as matiere,
        n.note,
        m.coefficient
    FROM notes n
    JOIN etudiants e ON n.etudiant_id = e.id
    JOIN matieres m ON n.matiere_id = m.id
    ORDER BY e.nom, COALESCE(e.prenom, ''), m.nom
    '''
    df_notes = pd.read_sql_query(q, conn)
    conn.close()
    moyennes = db.get_all_results()
    ind = db.get_latest_indicators()
    print('df_notes rows:', len(df_notes))
    print('moyennes rows:', len(moyennes))
    gen = BulletinGenerator(output_dir='test_output')
    files = gen.generate_all_bulletins(df_notes, moyennes, ind)
    print('generated files count:', len(files))
    for f in files[:5]:
        print(' -', f)
