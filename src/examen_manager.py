"""
Module de gestion des examens Moodle avec quartiles Q1-Q40
Compatible avec l'extraction des données détaillées d'examen
"""
import sqlite3
import pandas as pd
import logging
from datetime import datetime
from typing import Optional, Dict, List
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ExamenManager:
    """Gestionnaire des examens avec données détaillées et quartiles"""
    
    def __init__(self, db_path: str = "data/resultats.db"):
        """
        Initialise le gestionnaire d'examens
        
        Args:
            db_path: Chemin vers la base de données
        """
        self.db_path = db_path
        self.conn = None
        self._init_connection()
    
    def _init_connection(self):
        """Initialise la connexion à la base"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
    
    def get_connection(self):
        """Obtient une nouvelle connexion pour le thread actuel"""
        return sqlite3.connect(self.db_path, check_same_thread=False)
    
    def importer_examens_depuis_csv(self, csv_path: str, matiere_nom: str, 
                                   user_id: Optional[int] = None) -> bool:
        """
        Importe les données d'examens depuis un CSV Moodle
        
        Format CSV attendu :
        Numéro | Nom | Prénom | État | Commencé le | Terminé | Temps utilisé | Note/20 | Q1 | Q2 | ... | Q40
        
        Args:
            csv_path: Chemin du fichier CSV
            matiere_nom: Nom de la matière/UE
            user_id: ID de l'utilisateur qui importe
            
        Returns:
            True si succès
        """
        try:
            # Lire le CSV
            df = pd.read_csv(csv_path, encoding='utf-8-sig', sep=';')
            
            # Normaliser les noms de colonnes
            df.columns = df.columns.str.strip()
            
            # Mapping des colonnes possibles
            col_mapping = {
                'numero': ['Numéro', 'numero', 'Numero', 'N°'],
                'nom': ['Nom', 'nom', 'Nom de famille'],
                'prenom': ['Prénom', 'prenom', 'Prenom'],
                'etat': ['État', 'etat', 'Etat', 'Statut'],
                'commence_le': ['Commencé le', 'commence_le', 'Debut', 'Date début'],
                'termine_le': ['Terminé', 'termine_le', 'Fin', 'Date fin'],
                'temps_utilise': ['Temps utilisé', 'temps_utilise', 'Durée', 'Temps'],
                'note': ['Note/20', 'note', 'Note']
            }
            
            # Détecter les colonnes
            colonnes_detectees = {}
            for key, possibles in col_mapping.items():
                for col in df.columns:
                    if col in possibles:
                        colonnes_detectees[key] = col
                        break
            
            # Vérifier que les colonnes essentielles sont présentes
            colonnes_requises = ['nom', 'note']
            for col in colonnes_requises:
                if col not in colonnes_detectees:
                    logger.error(f"❌ Colonne requise manquante: {col}")
                    return False
            
            # Identifier les colonnes de quartiles (Q1 à Q40)
            quartile_cols = [col for col in df.columns if col.startswith('Q') and col[1:].isdigit()]
            quartile_cols.sort(key=lambda x: int(x[1:]))
            
            logger.info(f"📊 Colonnes détectées: {list(colonnes_detectees.keys())}")
            logger.info(f"📊 Quartiles trouvés: {len(quartile_cols)} ({quartile_cols[:5]}...)")
            
            # Récupérer ou créer la matière
            matiere_id = self._get_or_create_matiere(matiere_nom)
            
            imported_count = 0
            cursor = self.conn.cursor()
            
            for index, row in df.iterrows():
                try:
                    # Numéro de ligne
                    numero_ligne = row[colonnes_detectees.get('numero')] if 'numero' in colonnes_detectees else index + 1
                    
                    # Nom et prénom
                    nom = str(row[colonnes_detectees['nom']]).strip()
                    prenom = str(row[colonnes_detectees['prenom']]).strip() if 'prenom' in colonnes_detectees else ""
                    
                    # Données d'examen
                    etat = str(row[colonnes_detectees.get('etat', '')]) if 'etat' in colonnes_detectees else "Terminé"
                    note_sur_20 = float(row[colonnes_detectees['note']]) if pd.notna(row[colonnes_detectees['note']]) else None
                    
                    # Dates et temps
                    commence_le = row[colonnes_detectees.get('commence_le')] if 'commence_le' in colonnes_detectees else None
                    termine_le = row[colonnes_detectees.get('termine_le')] if 'termine_le' in colonnes_detectees else None
                    temps_utilise = row[colonnes_detectees.get('temps_utilise')] if 'temps_utilise' in colonnes_detectees else None
                    
                    # Convertir les dates si nécessaire
                    if pd.notna(commence_le) and isinstance(commence_le, str):
                        try:
                            commence_le = pd.to_datetime(commence_le, dayfirst=True)
                        except:
                            commence_le = None
                    
                    if pd.notna(termine_le) and isinstance(termine_le, str):
                        try:
                            termine_le = pd.to_datetime(termine_le, dayfirst=True)
                        except:
                            termine_le = None
                    
                    # Récupérer ou créer l'étudiant
                    etudiant_id = self._get_or_create_etudiant(nom, prenom, numero_ligne)
                    
                    # Insérer l'examen
                    cursor.execute('''
                        INSERT OR REPLACE INTO examens 
                        (etudiant_id, matiere_id, etat, commence_le, termine_le, 
                         temps_utilise, note_sur_20, importe_par)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (etudiant_id, matiere_id, etat, commence_le, termine_le, 
                          temps_utilise, note_sur_20, user_id))
                    
                    examen_id = cursor.lastrowid
                    
                    # Extraire les quartiles (Q1 à Q40)
                    quartiles = {}
                    for q_col in quartile_cols:
                        q_num = int(q_col[1:])  # Extraire le numéro (Q1 -> 1)
                        if 1 <= q_num <= 40:
                            val = row[q_col]
                            quartiles[q_col] = float(val) if pd.notna(val) else None
                    
                    # Insérer les quartiles s'il y en a
                    if quartiles:
                        self._insert_quartiles(examen_id, quartiles)
                    
                    imported_count += 1
                    
                except Exception as e:
                    logger.warning(f"⚠ Ligne {index + 1} ignorée: {str(e)}")
                    continue
            
            self.conn.commit()
            logger.info(f"✅ {imported_count} examens importés avec succès")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur import examens: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    def _get_or_create_etudiant(self, nom: str, prenom: str, numero_ligne: int) -> int:
        """Récupère ou crée un étudiant"""
        cursor = self.conn.cursor()
        
        # Chercher l'étudiant existant
        cursor.execute('''
            SELECT id FROM etudiants 
            WHERE nom = ? AND prenom = ?
        ''', (nom, prenom))
        
        result = cursor.fetchone()
        if result:
            return result[0]
        
        # Créer l'étudiant
        cursor.execute('''
            INSERT INTO etudiants (nom, prenom, numero_ligne)
            VALUES (?, ?, ?)
        ''', (nom, prenom, numero_ligne))
        
        self.conn.commit()
        return cursor.lastrowid
    
    def _get_or_create_matiere(self, nom: str) -> int:
        """Récupère ou crée une matière"""
        cursor = self.conn.cursor()
        
        cursor.execute('SELECT id FROM matieres WHERE nom = ?', (nom,))
        result = cursor.fetchone()
        
        if result:
            return result[0]
        
        cursor.execute('''
            INSERT INTO matieres (nom, coefficient)
            VALUES (?, 1.0)
        ''', (nom,))
        
        self.conn.commit()
        return cursor.lastrowid
    
    def _insert_quartiles(self, examen_id: int, quartiles: Dict[str, float]):
        """Insère les quartiles pour un examen"""
        cursor = self.conn.cursor()
        
        # Préparer les 40 colonnes (Q1 à Q40)
        q_values = []
        for i in range(1, 41):
            q_key = f'Q{i}'
            q_values.append(quartiles.get(q_key))
        
        # Construire la requête d'insertion
        placeholders = ', '.join(['?'] * 40)
        cursor.execute(f'''
            INSERT INTO quartiles_examens 
            (examen_id, Q1, Q2, Q3, Q4, Q5, Q6, Q7, Q8, Q9, Q10,
             Q11, Q12, Q13, Q14, Q15, Q16, Q17, Q18, Q19, Q20,
             Q21, Q22, Q23, Q24, Q25, Q26, Q27, Q28, Q29, Q30,
             Q31, Q32, Q33, Q34, Q35, Q36, Q37, Q38, Q39, Q40)
            VALUES (?, {placeholders})
        ''', [examen_id] + q_values)
    
    def get_examens_par_matiere(self, matiere_nom: str) -> pd.DataFrame:
        """
        Récupère tous les examens d'une matière avec détails
        
        Returns:
            DataFrame avec colonnes: Numéro, Nom, Prénom, État, Commencé le, 
            Terminé, Temps utilisé, Note/20, Q1-Q40
        """
        query = '''
            SELECT 
                e.numero_ligne as Numero,
                e.nom as Nom,
                e.prenom as Prenom,
                ex.etat as État,
                ex.commence_le as "Commencé le",
                ex.termine_le as Terminé,
                ex.temps_utilise as "Temps utilisé",
                ex.note_sur_20 as "Note/20"
            FROM examens ex
            JOIN etudiants e ON ex.etudiant_id = e.id
            JOIN matieres m ON ex.matiere_id = m.id
            WHERE m.nom = ?
            ORDER BY e.numero_ligne
        '''
        
        conn = self.get_connection()
        try:
            df = pd.read_sql_query(query, conn, params=(matiere_nom,))
            
            # Ajouter les quartiles
            if not df.empty:
                df = self._add_quartiles_to_dataframe(df, matiere_nom, conn)
            
            return df
        finally:
            conn.close()
    
    def _add_quartiles_to_dataframe(self, df: pd.DataFrame, matiere_nom: str, conn) -> pd.DataFrame:
        """Ajoute les colonnes de quartiles au DataFrame"""
        query = '''
            SELECT 
                e.nom, e.prenom,
                q.Q1, q.Q2, q.Q3, q.Q4, q.Q5, q.Q6, q.Q7, q.Q8, q.Q9, q.Q10,
                q.Q11, q.Q12, q.Q13, q.Q14, q.Q15, q.Q16, q.Q17, q.Q18, q.Q19, q.Q20,
                q.Q21, q.Q22, q.Q23, q.Q24, q.Q25, q.Q26, q.Q27, q.Q28, q.Q29, q.Q30,
                q.Q31, q.Q32, q.Q33, q.Q34, q.Q35, q.Q36, q.Q37, q.Q38, q.Q39, q.Q40
            FROM quartiles_examens q
            JOIN examens ex ON q.examen_id = ex.id
            JOIN etudiants e ON ex.etudiant_id = e.id
            JOIN matieres m ON ex.matiere_id = m.id
            WHERE m.nom = ?
        '''
        
        df_quartiles = pd.read_sql_query(query, conn, params=(matiere_nom,))
        
        if not df_quartiles.empty:
            # Fusionner avec le DataFrame principal
            df = df.merge(df_quartiles, left_on=['Nom', 'Prenom'], 
                         right_on=['nom', 'prenom'], how='left')
            df = df.drop(['nom', 'prenom'], axis=1, errors='ignore')
        
        return df
    
    def get_statistiques_examens(self, matiere_nom: str) -> Dict:
        """Calcule les statistiques pour une matière"""
        query = '''
            SELECT 
                COUNT(*) as nb_etudiants,
                AVG(note_sur_20) as moyenne,
                MIN(note_sur_20) as note_min,
                MAX(note_sur_20) as note_max,
                COUNT(CASE WHEN etat = 'Terminé' THEN 1 END) as nb_termines,
                AVG(CASE WHEN etat = 'Terminé' THEN note_sur_20 END) as moyenne_termines
            FROM examens ex
            JOIN matieres m ON ex.matiere_id = m.id
            WHERE m.nom = ?
        '''
        
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(query, (matiere_nom,))
            result = cursor.fetchone()
            
            if result:
                return {
                    'nb_etudiants': result[0],
                    'moyenne': round(result[1], 2) if result[1] else 0,
                    'note_min': result[2],
                    'note_max': result[3],
                    'nb_termines': result[4],
                    'moyenne_termines': round(result[5], 2) if result[5] else 0,
                    'taux_completion': round((result[4] / result[0] * 100), 1) if result[0] > 0 else 0
                }
            return {}
        finally:
            conn.close()
    
    def exporter_examens_vers_excel(self, matiere_nom: str, output_path: str) -> bool:
        """
        Exporte les examens vers Excel avec toutes les colonnes
        
        Args:
            matiere_nom: Nom de la matière
            output_path: Chemin du fichier de sortie
            
        Returns:
            True si succès
        """
        try:
            df = self.get_examens_par_matiere(matiere_nom)
            
            if df.empty:
                logger.warning(f"Aucun examen trouvé pour {matiere_nom}")
                return False
            
            # Créer le fichier Excel
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                # Feuille 1: Données complètes
                df.to_excel(writer, sheet_name='Examens', index=False)
                
                # Feuille 2: Statistiques
                stats = self.get_statistiques_examens(matiere_nom)
                df_stats = pd.DataFrame([stats])
                df_stats.to_excel(writer, sheet_name='Statistiques', index=False)
                
                # Feuille 3: Analyse par quartile
                if any(f'Q{i}' in df.columns for i in range(1, 41)):
                    q_cols = [c for c in df.columns if c.startswith('Q')]
                    df_quartiles = df[['Nom', 'Prenom', 'Note/20'] + q_cols]
                    df_quartiles.to_excel(writer, sheet_name='Quartiles', index=False)
            
            logger.info(f"✅ Export Excel réussi: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur export Excel: {str(e)}")
            return False


def main():
    """Fonction de test"""
    print("\n=== Test du module ExamenManager ===\n")
    
    manager = ExamenManager()
    
    # Test d'import
    csv_test = "data/examens_test.csv"
    if Path(csv_test).exists():
        print(f"Import depuis {csv_test}...")
        success = manager.importer_examens_depuis_csv(csv_test, "Mathématiques")
        
        if success:
            print("✅ Import réussi")
            
            # Afficher les statistiques
            stats = manager.get_statistiques_examens("Mathématiques")
            print(f"\nStatistiques:")
            for key, value in stats.items():
                print(f"  {key}: {value}")
            
            # Exporter
            manager.exporter_examens_vers_excel("Mathématiques", "output/examens_export.xlsx")
        else:
            print("❌ Échec de l'import")
    else:
        print(f"⚠ Fichier de test non trouvé: {csv_test}")


if __name__ == "__main__":
    main()
