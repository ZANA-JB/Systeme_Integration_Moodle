"""
Module de gestion de la base de données avec support multi-utilisateurs
"""
import sqlite3
import pandas as pd
from datetime import datetime
from typing import Optional, List, Dict
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ResultsDatabase:
    """Classe pour gérer la base de données des résultats"""
    
    def __init__(self, db_path: str = "data/resultats.db"):
        """
        Initialise la connexion à la base de données
        
        Args:
            db_path: Chemin vers la base de données SQLite
        """
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.conn = None
        self.init_database()
    
    def get_connection(self):
        """Obtient une nouvelle connexion à la base de données pour le thread actuel"""
        return sqlite3.connect(self.db_path, check_same_thread=False)
    
    def init_database(self):
        """Initialise toutes les tables de la base de données"""
        try:
            self.conn = self.get_connection()
            cursor = self.conn.cursor()
            
            # Table des utilisateurs (pour authentification)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS utilisateurs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    nom TEXT NOT NULL,
                    prenom TEXT,
                    email TEXT,
                    role TEXT NOT NULL CHECK(role IN ('admin', 'enseignant', 'etudiant')),
                    actif BOOLEAN DEFAULT 1,
                    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    derniere_connexion TIMESTAMP
                )
            ''')
            
            # Table des étudiants avec informations complètes
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS etudiants (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    numero_ligne INTEGER,
                    nom TEXT NOT NULL,
                    prenom TEXT NOT NULL,
                    utilisateur_id INTEGER,
                    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (utilisateur_id) REFERENCES utilisateurs (id)
                )
            ''')
            
            # Table des matières
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS matieres (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT UNIQUE NOT NULL,
                    coefficient REAL DEFAULT 1.0,
                    enseignant_id INTEGER,
                    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (enseignant_id) REFERENCES utilisateurs (id)
                )
            ''')
            
            # Table des examens avec détails complets (structure Moodle)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS examens (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    etudiant_id INTEGER NOT NULL,
                    matiere_id INTEGER NOT NULL,
                    etat TEXT NOT NULL,
                    commence_le TIMESTAMP,
                    termine_le TIMESTAMP,
                    temps_utilise TEXT,
                    note_sur_20 REAL CHECK(note_sur_20 >= 0 AND note_sur_20 <= 20),
                    date_extraction TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    importe_par INTEGER,
                    FOREIGN KEY (etudiant_id) REFERENCES etudiants (id),
                    FOREIGN KEY (matiere_id) REFERENCES matieres (id),
                    FOREIGN KEY (importe_par) REFERENCES utilisateurs (id),
                    UNIQUE(etudiant_id, matiere_id)
                )
            ''')
            
            # Table des quartiles (Q1 à Q40) pour chaque examen
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS quartiles_examens (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    examen_id INTEGER NOT NULL,
                    Q1 REAL, Q2 REAL, Q3 REAL, Q4 REAL, Q5 REAL,
                    Q6 REAL, Q7 REAL, Q8 REAL, Q9 REAL, Q10 REAL,
                    Q11 REAL, Q12 REAL, Q13 REAL, Q14 REAL, Q15 REAL,
                    Q16 REAL, Q17 REAL, Q18 REAL, Q19 REAL, Q20 REAL,
                    Q21 REAL, Q22 REAL, Q23 REAL, Q24 REAL, Q25 REAL,
                    Q26 REAL, Q27 REAL, Q28 REAL, Q29 REAL, Q30 REAL,
                    Q31 REAL, Q32 REAL, Q33 REAL, Q34 REAL, Q35 REAL,
                    Q36 REAL, Q37 REAL, Q38 REAL, Q39 REAL, Q40 REAL,
                    FOREIGN KEY (examen_id) REFERENCES examens (id) ON DELETE CASCADE
                )
            ''')
            
            # Table des notes (conservée pour compatibilité)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    etudiant_id INTEGER,
                    matiere_id INTEGER,
                    note REAL NOT NULL CHECK(note >= 0 AND note <= 20),
                    date_saisie TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    saisi_par INTEGER,
                    FOREIGN KEY (etudiant_id) REFERENCES etudiants (id),
                    FOREIGN KEY (matiere_id) REFERENCES matieres (id),
                    FOREIGN KEY (saisi_par) REFERENCES utilisateurs (id),
                    UNIQUE(etudiant_id, matiere_id)
                )
            ''')
            
            # Table des résultats consolidés
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS resultats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    etudiant_id INTEGER,
                    moyenne_generale REAL,
                    moyenne_simple REAL,
                    mention TEXT,
                    statut TEXT,
                    rang INTEGER,
                    date_calcul TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (etudiant_id) REFERENCES etudiants (id)
                )
            ''')
            
            # Table des indicateurs globaux
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS indicateurs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre_etudiants INTEGER,
                    moyenne_classe REAL,
                    mediane_classe REAL,
                    ecart_type REAL,
                    taux_reussite REAL,
                    taux_excellence REAL,
                    note_min REAL,
                    note_max REAL,
                    date_calcul TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Table d'historique des imports
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS imports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fichier_source TEXT,
                    nombre_lignes INTEGER,
                    date_import TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    statut TEXT,
                    importe_par INTEGER,
                    FOREIGN KEY (importe_par) REFERENCES utilisateurs (id)
                )
            ''')
            
            # Table des logs de connexion
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS logs_connexion (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    utilisateur_id INTEGER,
                    date_connexion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    ip_adresse TEXT,
                    succes BOOLEAN,
                    FOREIGN KEY (utilisateur_id) REFERENCES utilisateurs (id)
                )
            ''')
            
            # Table des accès aux bulletins
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS acces_bulletins (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    utilisateur_id INTEGER,
                    etudiant_id INTEGER,
                    date_acces TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    type_acces TEXT,
                    FOREIGN KEY (utilisateur_id) REFERENCES utilisateurs (id),
                    FOREIGN KEY (etudiant_id) REFERENCES etudiants (id)
                )
            ''')
            
            self.conn.commit()
            logger.info("✓ Base de données initialisée avec succès")
            
        except sqlite3.Error as e:
            logger.error(f"Erreur initialisation DB : {str(e)}")
    
    def insert_student(self, nom: str, prenom: str = "", numero_ligne: int = None, 
                      utilisateur_id: Optional[int] = None) -> int:
        """Insère un étudiant avec nom, prénom et numéro de ligne"""
        cursor = self.conn.cursor()
        try:
            cursor.execute(
                'INSERT INTO etudiants (nom, prenom, numero_ligne, utilisateur_id) VALUES (?, ?, ?, ?)',
                (nom, prenom, numero_ligne, utilisateur_id)
            )
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            # L'étudiant existe, récupérer son ID
            cursor.execute('SELECT id FROM etudiants WHERE nom = ? AND prenom = ?', (nom, prenom))
            result = cursor.fetchone()
            if result:
                return result[0]
            # Sinon chercher juste par nom
            cursor.execute('SELECT id FROM etudiants WHERE nom = ?', (nom,))
            result = cursor.fetchone()
            return result[0] if result else None
    
    def insert_subject(self, nom: str, coefficient: float = 1.0, 
                      enseignant_id: Optional[int] = None) -> int:
        """Insère une matière et retourne son ID"""
        cursor = self.conn.cursor()
        try:
            cursor.execute(
                'INSERT INTO matieres (nom, coefficient, enseignant_id) VALUES (?, ?, ?)',
                (nom, coefficient, enseignant_id)
            )
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            cursor.execute('SELECT id FROM matieres WHERE nom = ?', (nom,))
            return cursor.fetchone()[0]
    
    def consolidate_notes(self, df_notes: pd.DataFrame, 
                         user_id: Optional[int] = None) -> bool:
        """
        Consolide les notes dans la base de données
        
        Args:
            df_notes: DataFrame avec les notes
            user_id: ID de l'utilisateur qui importe
            
        Returns:
            True si succès
        """
        try:
            cursor = self.conn.cursor()
            
            # Vider les tables pour réimport complet
            cursor.execute('DELETE FROM notes')
            cursor.execute('DELETE FROM resultats')
            
            imported_count = 0
            
            for _, row in df_notes.iterrows():
                # Insérer/récupérer l'étudiant
                etudiant_id = self.insert_student(row['etudiant'])
                
                # Insérer/récupérer la matière
                coefficient = row.get('coefficient', 1.0)
                matiere_id = self.insert_subject(row['matiere'], coefficient)
                
                # Insérer la note
                cursor.execute('''
                    INSERT OR REPLACE INTO notes (etudiant_id, matiere_id, note, saisi_par)
                    VALUES (?, ?, ?, ?)
                ''', (etudiant_id, matiere_id, row['note'], user_id))
                
                imported_count += 1
            
            self.conn.commit()
            logger.info(f"✓ {imported_count} notes consolidées dans la BD")
            return True
            
        except Exception as e:
            logger.error(f"Erreur consolidation : {str(e)}")
            self.conn.rollback()
            return False
    
    def save_results(self, df_moyennes: pd.DataFrame) -> bool:
        """
        Sauvegarde les résultats calculés
        
        Args:
            df_moyennes: DataFrame avec les moyennes
            
        Returns:
            True si succès
        """
        try:
            cursor = self.conn.cursor()
            
            # Ajouter le rang si absent
            if 'rang' not in df_moyennes.columns:
                df_moyennes = df_moyennes.sort_values(
                    'moyenne_generale', 
                    ascending=False
                ).reset_index(drop=True)
                df_moyennes['rang'] = range(1, len(df_moyennes) + 1)
            
            for _, row in df_moyennes.iterrows():
                # Récupérer l'ID de l'étudiant
                cursor.execute(
                    'SELECT id FROM etudiants WHERE nom = ?',
                    (row['etudiant'],)
                )
                result = cursor.fetchone()
                if result:
                    etudiant_id = result[0]
                    
                    cursor.execute('''
                        INSERT INTO resultats 
                        (etudiant_id, moyenne_generale, moyenne_simple, 
                         mention, statut, rang)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (
                        etudiant_id,
                        row['moyenne_generale'],
                        row.get('moyenne_simple', row['moyenne_generale']),
                        row['mention'],
                        row['statut'],
                        row['rang']
                    ))
            
            self.conn.commit()
            logger.info(f"✓ Résultats de {len(df_moyennes)} étudiants sauvegardés")
            return True
            
        except Exception as e:
            logger.error(f"Erreur sauvegarde résultats : {str(e)}")
            self.conn.rollback()
            return False
    
    def save_indicators(self, indicators: Dict) -> bool:
        """Sauvegarde les indicateurs globaux"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO indicateurs 
                (nombre_etudiants, moyenne_classe, mediane_classe, 
                 ecart_type, taux_reussite, taux_excellence, note_min, note_max)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                indicators['nombre_etudiants'],
                indicators['moyenne_classe'],
                indicators['mediane_classe'],
                indicators['ecart_type'],
                indicators['taux_reussite'],
                indicators['taux_excellence'],
                indicators.get('note_min', 0),
                indicators.get('note_max', 20)
            ))
            self.conn.commit()
            logger.info("✓ Indicateurs sauvegardés")
            return True
        except Exception as e:
            logger.error(f"Erreur sauvegarde indicateurs : {str(e)}")
            return False
    
    def log_import(self, fichier: str, nb_lignes: int, statut: str = "SUCCESS", 
                   user_id: Optional[int] = None):
        """Enregistre un import dans l'historique"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO imports (fichier_source, nombre_lignes, statut, importe_par)
            VALUES (?, ?, ?, ?)
        ''', (fichier, nb_lignes, statut, user_id))
        self.conn.commit()
    
    def log_bulletin_access(self, user_id: int, etudiant_nom: str, 
                           type_acces: str = "consultation"):
        """Log l'accès à un bulletin"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT id FROM etudiants WHERE nom = ?', (etudiant_nom,))
        result = cursor.fetchone()
        if result:
            etudiant_id = result[0]
            cursor.execute('''
                INSERT INTO acces_bulletins (utilisateur_id, etudiant_id, type_acces)
                VALUES (?, ?, ?)
            ''', (user_id, etudiant_id, type_acces))
            self.conn.commit()
    
    def get_all_results(self) -> pd.DataFrame:
        """Récupère tous les résultats"""
        query = '''
            SELECT 
                e.nom as etudiant,
                r.moyenne_generale,
                r.moyenne_simple,
                r.mention,
                r.statut,
                r.rang,
                r.date_calcul
            FROM resultats r
            JOIN etudiants e ON r.etudiant_id = e.id
            ORDER BY r.rang
        '''
        conn = self.get_connection()
        try:
            return pd.read_sql_query(query, conn)
        finally:
            conn.close()
    
    def get_student_details(self, nom_etudiant: str) -> Dict:
        """Récupère les détails d'un étudiant"""
        query_notes = '''
            SELECT 
                m.nom as matiere,
                n.note,
                m.coefficient
            FROM notes n
            JOIN etudiants e ON n.etudiant_id = e.id
            JOIN matieres m ON n.matiere_id = m.id
            WHERE e.nom = ?
            ORDER BY m.nom
        '''
        query_result = '''
            SELECT 
                r.moyenne_generale,
                r.mention,
                r.statut,
                r.rang
            FROM resultats r
            JOIN etudiants e ON r.etudiant_id = e.id
            WHERE e.nom = ?
        '''
        conn = self.get_connection()
        try:
            df_notes = pd.read_sql_query(query_notes, conn, params=(nom_etudiant,))
            df_result = pd.read_sql_query(query_result, conn, params=(nom_etudiant,))
            
            return {
                'notes': df_notes,
                'resultats': df_result.to_dict('records')[0] if not df_result.empty else {}
            }
        finally:
            conn.close()
    
    def get_results_by_teacher(self, enseignant_id: int) -> pd.DataFrame:
        """Récupère les résultats des étudiants d'un enseignant"""
        query = '''
            SELECT DISTINCT
                e.nom as etudiant,
                r.moyenne_generale,
                r.mention,
                r.statut,
                r.rang
            FROM resultats r
            JOIN etudiants e ON r.etudiant_id = e.id
            JOIN notes n ON n.etudiant_id = e.id
            JOIN matieres m ON n.matiere_id = m.id
            WHERE m.enseignant_id = ?
            ORDER BY r.rang
        '''
        conn = self.get_connection()
        try:
            return pd.read_sql_query(query, conn, params=(enseignant_id,))
        finally:
            conn.close()
    
    def get_subject_statistics(self, matiere_nom: Optional[str] = None) -> pd.DataFrame:
        """Récupère les statistiques par matière"""
        conn = self.get_connection()
        try:
            if matiere_nom:
                query = '''
                    SELECT 
                        m.nom as matiere,
                        COUNT(n.note) as nb_notes,
                        AVG(n.note) as moyenne,
                        MIN(n.note) as min,
                        MAX(n.note) as max
                    FROM notes n
                    JOIN matieres m ON n.matiere_id = m.id
                    WHERE m.nom = ?
                    GROUP BY m.nom
                '''
                return pd.read_sql_query(query, conn, params=(matiere_nom,))
            else:
                query = '''
                    SELECT 
                        m.nom as matiere,
                        m.coefficient,
                        COUNT(n.note) as nb_notes,
                        AVG(n.note) as moyenne,
                        MIN(n.note) as min,
                        MAX(n.note) as max
                    FROM notes n
                    JOIN matieres m ON n.matiere_id = m.id
                    GROUP BY m.id, m.nom, m.coefficient
                    ORDER BY m.nom
                '''
                return pd.read_sql_query(query, conn)
        finally:
            conn.close()
    
    def add_user(self, username: str, password_hash: str, nom: str, 
                 prenom: str = None, email: str = None, role: str = 'etudiant', actif: bool = True) -> bool:
        """
        Ajoute un nouvel utilisateur à la base de données
        
        Args:
            username: Nom d'utilisateur unique
            password_hash: Hash du mot de passe
            nom: Nom de famille
            prenom: Prénom (optionnel)
            email: Adresse email
            role: Rôle (admin, enseignant, etudiant) - NE PAS MODIFIER CET ORDRE
            actif: Si l'utilisateur est actif
            
        Returns:
            True si succès, False si l'utilisateur existe déjà
        """
        try:
            # Validation du rôle AVANT insertion
            valid_roles = ['admin', 'enseignant', 'etudiant']
            if role not in valid_roles:
                logger.error(f"❌ Rôle invalide: {role}. Attendu: {valid_roles}")
                return False
            
            cursor = self.conn.cursor()
            
            # Debug: Afficher ce qui va être inséré
            logger.info(f"📝 Création utilisateur: {username} avec rôle '{role}'")
            
            cursor.execute('''
                INSERT INTO utilisateurs 
                (username, password_hash, nom, prenom, email, role, actif)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (username, password_hash, nom, prenom, email, role, actif))
            self.conn.commit()
            
            # Vérification: relire l'utilisateur créé
            cursor.execute('SELECT role FROM utilisateurs WHERE username = ?', (username,))
            result = cursor.fetchone()
            actual_role = result[0] if result else 'ERREUR'
            
            if actual_role == role:
                logger.info(f"✅ Utilisateur créé: {username} (rôle: {role})")
                return True
            else:
                logger.error(f"❌ Rôle incorrect après création: attendu '{role}', obtenu '{actual_role}'")
                return False
                
        except sqlite3.IntegrityError:
            logger.warning(f"⚠ Utilisateur {username} existe déjà")
            return False
        except Exception as e:
            logger.error(f"❌ Erreur création utilisateur: {str(e)}")
            self.conn.rollback()
            return False
    
    def authenticate(self, username: str, password_hash: str) -> Optional[Dict]:
        """
        Authentifie un utilisateur
        
        Args:
            username: Nom d'utilisateur
            password_hash: Hash du mot de passe
            
        Returns:
            Informations utilisateur si authentifié, None sinon
        """
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT id, username, nom, prenom, email, role, actif
            FROM utilisateurs
            WHERE username = ? AND password_hash = ? AND actif = 1
        ''', (username, password_hash))
        
        result = cursor.fetchone()
        if result:
            # Mettre à jour la dernière connexion
            cursor.execute('''
                UPDATE utilisateurs 
                SET derniere_connexion = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (result[0],))
            self.conn.commit()
            
            # Log la connexion
            self.log_connexion(result[0], True)
            
            return {
                'id': result[0],
                'username': result[1],
                'nom': result[2],
                'prenom': result[3],
                'email': result[4],
                'role': result[5],
                'actif': result[6]
            }
        
        # Log l'échec de connexion
        cursor.execute('SELECT id FROM utilisateurs WHERE username = ?', (username,))
        user = cursor.fetchone()
        if user:
            self.log_connexion(user[0], False)
        
        return None
    
    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """Récupère un utilisateur par son username"""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, username, nom, prenom, email, role, actif, date_creation
                FROM utilisateurs
                WHERE username = ?
            ''', (username,))
            
            result = cursor.fetchone()
            if result:
                return {
                    'id': result[0],
                    'username': result[1],
                    'nom': result[2],
                    'prenom': result[3],
                    'email': result[4],
                    'role': result[5],
                    'actif': result[6],
                    'date_creation': result[7]
                }
            return None
        finally:
            conn.close()
    
    def update_password(self, username: str, new_password_hash: str) -> bool:
        """Met à jour le mot de passe d'un utilisateur"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE utilisateurs 
                SET password_hash = ?
                WHERE username = ?
            ''', (new_password_hash, username))
            self.conn.commit()
            logger.info(f"✓ Mot de passe mis à jour pour {username}")
            return cursor.rowcount > 0
        except Exception as e:
            logger.error(f"Erreur mise à jour mot de passe: {str(e)}")
            return False
    
    def delete_user(self, username: str) -> bool:
        """Supprime un utilisateur de la base de données"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('DELETE FROM utilisateurs WHERE username = ?', (username,))
            self.conn.commit()
            if cursor.rowcount > 0:
                logger.info(f"✓ Utilisateur {username} supprimé")
                return True
            return False
        except Exception as e:
            logger.error(f"Erreur suppression utilisateur: {str(e)}")
            return False
    
    def list_users_by_role(self, role: str) -> List[Dict]:
        """Liste tous les utilisateurs d'un certain rôle"""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, username, nom, prenom, email, role, actif, date_creation
                FROM utilisateurs
                WHERE role = ?
                ORDER BY nom, prenom
            ''', (role,))
            
            users = []
            for row in cursor.fetchall():
                users.append({
                    'id': row[0],
                    'username': row[1],
                    'nom': row[2],
                    'prenom': row[3],
                    'email': row[4],
                    'role': row[5],
                    'actif': row[6],
                    'date_creation': row[7]
                })
            return users
        finally:
            conn.close()
    
    def log_connexion(self, user_id: int, succes: bool, ip: str = None):
        """Log une tentative de connexion"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO logs_connexion (utilisateur_id, succes, ip_adresse)
                VALUES (?, ?, ?)
            ''', (user_id, succes, ip))
            self.conn.commit()
        except Exception as e:
            logger.error(f"Erreur log connexion: {str(e)}")
    
    def get_latest_indicators(self) -> Optional[Dict]:
        """Récupère les derniers indicateurs calculés"""
        query = '''
            SELECT 
                nombre_etudiants,
                moyenne_classe,
                mediane_classe,
                ecart_type,
                taux_reussite,
                taux_excellence,
                note_min,
                note_max
            FROM indicateurs
            ORDER BY date_calcul DESC
            LIMIT 1
        '''
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(query)
            result = cursor.fetchone()
            
            if result:
                return {
                    'nombre_etudiants': result[0],
                    'moyenne_classe': result[1],
                    'mediane_classe': result[2],
                    'ecart_type': result[3],
                    'taux_reussite': result[4],
                    'taux_excellence': result[5],
                    'note_min': result[6],
                    'note_max': result[7]
                }
            return None
        finally:
            conn.close()
    
    def get_import_history(self, limit: int = 10) -> pd.DataFrame:
        """Récupère l'historique des imports"""
        query = '''
            SELECT 
                i.fichier_source,
                i.nombre_lignes,
                i.statut,
                i.date_import,
                u.nom as importe_par
            FROM imports i
            LEFT JOIN utilisateurs u ON i.importe_par = u.id
            ORDER BY i.date_import DESC
            LIMIT ?
        '''
        conn = self.get_connection()
        try:
            return pd.read_sql_query(query, conn, params=(limit,))
        finally:
            conn.close()
    
    def get_student_by_user(self, user_id: int) -> Optional[str]:
        """Récupère le nom de l'étudiant associé à un utilisateur"""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT nom FROM etudiants WHERE utilisateur_id = ?
            ''', (user_id,))
            result = cursor.fetchone()
            return result[0] if result else None
        finally:
            conn.close()
    
    def link_user_to_student(self, user_id: int, student_name: str) -> bool:
        """Associe un utilisateur à un étudiant"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE etudiants 
                SET utilisateur_id = ? 
                WHERE nom = ?
            ''', (user_id, student_name))
            self.conn.commit()
            return True
        except Exception as e:
            logger.error(f"Erreur association utilisateur-étudiant: {str(e)}")
            return False
    
    def get_stats_dashboard(self, role: str, user_id: int) -> Dict:
        """Récupère les statistiques pour le tableau de bord selon le rôle"""
        stats = {}
        cursor = self.conn.cursor()
        
        if role == 'admin':
            # Stats globales
            cursor.execute('SELECT COUNT(*) FROM etudiants')
            stats['total_etudiants'] = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM matieres')
            stats['total_matieres'] = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM utilisateurs WHERE role = "enseignant"')
            stats['total_enseignants'] = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM imports')
            stats['total_imports'] = cursor.fetchone()[0]
            
        elif role == 'enseignant':
            # Stats pour l'enseignant
            cursor.execute('''
                SELECT COUNT(DISTINCT m.id)
                FROM matieres m
                WHERE m.enseignant_id = ?
            ''', (user_id,))
            stats['mes_matieres'] = cursor.fetchone()[0]
            
            cursor.execute('''
                SELECT COUNT(DISTINCT e.id)
                FROM etudiants e
                JOIN notes n ON n.etudiant_id = e.id
                JOIN matieres m ON n.matiere_id = m.id
                WHERE m.enseignant_id = ?
            ''', (user_id,))
            stats['mes_etudiants'] = cursor.fetchone()[0]
            
        elif role == 'etudiant':
            # Stats pour l'étudiant
            etudiant_nom = self.get_student_by_user(user_id)
            if etudiant_nom:
                cursor.execute('''
                    SELECT COUNT(*)
                    FROM notes n
                    JOIN etudiants e ON n.etudiant_id = e.id
                    WHERE e.nom = ?
                ''', (etudiant_nom,))
                stats['mes_notes'] = cursor.fetchone()[0]
                
                cursor.execute('''
                    SELECT moyenne_generale, rang
                    FROM resultats r
                    JOIN etudiants e ON r.etudiant_id = e.id
                    WHERE e.nom = ?
                ''', (etudiant_nom,))
                result = cursor.fetchone()
                if result:
                    stats['ma_moyenne'] = result[0]
                    stats['mon_rang'] = result[1]
        
        return stats
    
    def close(self):
        """Ferme la connexion à la base de données"""
        if self.conn:
            self.conn.close()
            logger.info("✓ Connexion DB fermée")


def main():
    """Test de la base de données"""
    db = ResultsDatabase("data/test_resultats.db")
    
    print("\n=== Test Base de Données ===")
    
    # Test d'insertion
    print("\nTest d'insertion...")
    etud_id = db.insert_student("Alice Dupont")
    mat_id = db.insert_subject("Mathématiques", 3.0)
    print(f"✓ Étudiant ID: {etud_id}, Matière ID: {mat_id}")
    
    # Test de récupération
    print("\nRésultats:")
    df = db.get_all_results()
    print(df)
    
    # Test statistiques
    print("\nStatistiques matières:")
    stats = db.get_subject_statistics()
    print(stats)
    
    db.close()


if __name__ == "__main__":
    main()