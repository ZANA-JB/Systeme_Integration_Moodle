import os
from src.database import ResultsDatabase
from src.report import BulletinGenerator


def test_generate_all_bulletins_ui_path():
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
    import pandas as pd
    df_notes = pd.read_sql_query(q, conn)
    conn.close()
    moyennes = db.get_all_results()
    indicators = db.get_latest_indicators()

    gen = BulletinGenerator(output_dir='test_output')
    files = gen.generate_all_bulletins(df_notes, moyennes, indicators)

    # If there are valid moyennes, we must generate at least one bulletin
    if len(moyennes) > 0:
        assert len(files) > 0
    else:
        assert files == []
