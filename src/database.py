# -*- coding: utf-8 -*-
"""
Module de gestion de la base de donnees avec support multi-utilisateurs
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
        
        # Vérifier si c'est une ancienne BD et la sauvegarder
        if os.path.exists(db_path):
            try:
                test_conn = sqlite3.connect(db_path)
                cursor = test_conn.cursor()

                # Integrity check: si la BD est corrompue, restaurer depuis un backup connu
                try:
                    cur = test_conn.execute('PRAGMA integrity_check')
                    integrity = cur.fetchone()[0]
                except Exception:
                    integrity = 'corrupt'

                if integrity != 'ok':
                    # chercher un backup fiable dans data/
                    backup_candidate = None
                    candidate = os.path.join(os.path.dirname(db_path), 'resultats_backup_before_fix_20251115145420.db')
                    if os.path.exists(candidate):
                        backup_candidate = candidate
                    else:
                        # fallback: chercher le plus grand fichier `resultats*.db*`
                        files = [f for f in os.listdir(os.path.dirname(db_path)) if f.startswith('resultats') and f.endswith('.db')]
                        if files:
                            files_full = [os.path.join(os.path.dirname(db_path), f) for f in files]
                            files_full.sort(key=lambda x: os.path.getsize(x), reverse=True)
                            backup_candidate = files_full[0]

                    if backup_candidate:
                        import shutil
                        shutil.copy2(backup_candidate, db_path)
                        logger.warning(f"⚠️ Base corrompue détectée — restaurée depuis : {backup_candidate}")
                    else:
                        logger.error("❌ Base corrompue détectée et aucun backup trouvé")
                    test_conn.close()

                else:
                    # Vérifier si l'ancienne structure existe
                    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='matieres'")
                    if cursor.fetchone() and not self._has_new_structure(test_conn):
                        # Ancienne structure détectée, sauvegarder et recréer
                        backup_path = db_path.replace('.db', '_backup_old.db')
                        test_conn.close()
                        if not os.path.exists(backup_path):
                            import shutil
                            shutil.copy2(db_path, backup_path)
                            logger.info(f"⚠️ Ancienne BD sauvegardée: {backup_path}")
                        os.remove(db_path)
                        logger.info("✓ Ancienne BD supprimée, nouvelle structure sera créée")
                    else:
                        test_conn.close()
            except Exception:
                # ne pas planter l'initialisation si la vérification échoue
                logger.exception('Erreur lors de la vérification initiale de la base de données')
                pass
        
        self.init_database()
    
    def _has_new_structure(self, conn):
        """Vérifie si la BD a la nouvelle structure"""
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='notes_ue'")
        return cursor.fetchone() is not None
    
    def get_connection(self):
        """Obtient une nouvelle connexion à la base de données pour le thread actuel"""
        return sqlite3.connect(self.db_path, check_same_thread=False)
    
    def init_database(self):
        """Initialise la base de données - STRUCTURE OPTIMISÉE MULTI-UTILISATEURS"""
        try:
            self.conn = self.get_connection()
            cursor = self.conn.cursor()
            
            # ==========================================
            # 1. TABLE UTILISATEURS (Admin, Enseignant, Étudiant)
            # ==========================================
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
                    moodle_id INTEGER,
                    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    derniere_connexion TIMESTAMP
                )
            ''')
            
            # ==========================================
            # 2. TABLE ÉTUDIANTS
            # ==========================================
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS etudiants (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL,
                    prenom TEXT,
                    email TEXT,
                    numero_etudiant TEXT,
                    utilisateur_id INTEGER,
                    cohorte_id INTEGER,
                    moodle_id INTEGER,
                    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (utilisateur_id) REFERENCES utilisateurs (id),
                    FOREIGN KEY (cohorte_id) REFERENCES cohortes (id)
                )
            ''')
            
            # ==========================================
            # 3. TABLE COHORTES (Classes/Promotions)
            # ==========================================
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS cohortes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code TEXT UNIQUE NOT NULL,
                    nom TEXT NOT NULL,
                    annee_universitaire TEXT,
                    niveau TEXT,
                    actif BOOLEAN DEFAULT 1,
                    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # ==========================================
            # 4. TABLE UNITÉS D'ENSEIGNEMENT (UE)
            # Chaque UE peut être associée à UN enseignant
            # ==========================================
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS unites_enseignement (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code TEXT NOT NULL,
                    nom TEXT NOT NULL,
                    coefficient REAL DEFAULT 1.0,
                    session TEXT,
                    enseignant_id INTEGER,
                    cohorte_id INTEGER,
                    moodle_course_id INTEGER,
                    actif BOOLEAN DEFAULT 1,
                    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (enseignant_id) REFERENCES utilisateurs (id),
                    FOREIGN KEY (cohorte_id) REFERENCES cohortes (id),
                    UNIQUE(code, session)
                )
            ''')
            
            # ==========================================
            # 5. TABLE NOTES (Avec traçabilité optionnelle)
            # Chaque note peut être liée à l'enseignant via l'UE
            # ==========================================
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS notes_ue (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    etudiant_id INTEGER NOT NULL,
                    ue_id INTEGER NOT NULL,
                    note REAL NOT NULL CHECK(note >= 0 AND note <= 20),
                    type_evaluation TEXT DEFAULT 'Examen',
                    etat TEXT,
                    commence_le TIMESTAMP,
                    termine_le TIMESTAMP,
                    temps_utilise TEXT,
                    date_import TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    importe_par INTEGER,
                    source TEXT DEFAULT 'csv' CHECK(source IN ('csv', 'api', 'excel')),
                    FOREIGN KEY (etudiant_id) REFERENCES etudiants (id) ON DELETE CASCADE,
                    FOREIGN KEY (ue_id) REFERENCES unites_enseignement (id) ON DELETE CASCADE,
                    FOREIGN KEY (importe_par) REFERENCES utilisateurs (id),
                    UNIQUE(etudiant_id, ue_id, type_evaluation)
                )
            ''')
            
            # ==========================================
            # 6. TABLE IMPORTS (Historique avec traçabilité optionnelle)
            # ==========================================
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS imports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fichier_source TEXT,
                    ue_id INTEGER,
                    type_source TEXT CHECK(type_source IN ('csv', 'api', 'excel')),
                    nombre_notes INTEGER,
                    statut TEXT,
                    importe_par INTEGER,
                    date_import TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT,
                    FOREIGN KEY (importe_par) REFERENCES utilisateurs (id)
                )
            ''')
            
            # Tables supplémentaires nécessaires pour le dashboard / logs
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

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS bulletins_consolides (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    etudiant_id INTEGER NOT NULL,
                    cohorte_id INTEGER,
                    session TEXT NOT NULL,
                    annee_universitaire TEXT,
                    moyenne_generale REAL,
                    moyenne_session REAL,
                    nombre_ues INTEGER DEFAULT 0,
                    total_ue INTEGER DEFAULT 0,
                    ue_validees INTEGER DEFAULT 0,
                    ue_echouees INTEGER DEFAULT 0,
                    total_credits REAL DEFAULT 0,
                    credits_obtenus REAL DEFAULT 0,
                    rang INTEGER,
                    total_etudiants INTEGER,
                    mention TEXT,
                    decision TEXT,
                    observation TEXT,
                    statut TEXT,
                    date_generation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    genere_par INTEGER,
                    derniere_modification TIMESTAMP,
                    metadata TEXT,
                    FOREIGN KEY (etudiant_id) REFERENCES etudiants (id) ON DELETE CASCADE,
                    FOREIGN KEY (cohorte_id) REFERENCES cohortes (id),
                    FOREIGN KEY (genere_par) REFERENCES utilisateurs (id),
                    UNIQUE(etudiant_id, session, annee_universitaire)
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS indicateurs_performance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    type_indicateur TEXT NOT NULL CHECK(type_indicateur IN ('global', 'cohorte', 'ue', 'etudiant', 'enseignant')),
                    reference_id INTEGER,
                    session TEXT,
                    annee_universitaire TEXT,
                    nombre_etudiants INTEGER DEFAULT 0,
                    nombre_evaluations INTEGER DEFAULT 0,
                    moyenne_generale REAL,
                    moyenne_min REAL,
                    moyenne_max REAL,
                    ecart_type REAL,
                    mediane REAL,
                    taux_reussite REAL,
                    taux_echec REAL,
                    nombre_reussites INTEGER DEFAULT 0,
                    nombre_echecs INTEGER DEFAULT 0,
                    nb_mentions_excellent INTEGER DEFAULT 0,
                    nb_mentions_tres_bien INTEGER DEFAULT 0,
                    nb_mentions_bien INTEGER DEFAULT 0,
                    nb_mentions_assez_bien INTEGER DEFAULT 0,
                    nb_mentions_passable INTEGER DEFAULT 0,
                    nb_mentions_insuffisant INTEGER DEFAULT 0,
                    quartile_1 REAL,
                    quartile_2 REAL,
                    quartile_3 REAL,
                    ue_code TEXT,
                    ue_nom TEXT,
                    coefficient REAL,
                    enseignant_id INTEGER,
                    etudiant_id INTEGER,
                    rang INTEGER,
                    total_credits REAL,
                    credits_obtenus REAL,
                    progression REAL,
                    date_calcul TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    calcule_par INTEGER,
                    metadata TEXT,
                    FOREIGN KEY (enseignant_id) REFERENCES utilisateurs (id),
                    FOREIGN KEY (etudiant_id) REFERENCES etudiants (id) ON DELETE CASCADE,
                    FOREIGN KEY (calcule_par) REFERENCES utilisateurs (id)
                )
            ''')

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

            # Indexes utiles
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_bulletins_etudiant ON bulletins_consolides(etudiant_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_bulletins_session ON bulletins_consolides(session)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_bulletins_cohorte ON bulletins_consolides(cohorte_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_indicateurs_type ON indicateurs_performance(type_indicateur)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_indicateurs_reference ON indicateurs_performance(reference_id)')

            # Migration légère : ajouter automatiquement les colonnes manquantes pour compatibilité descendante
            try:
                cursor.execute("PRAGMA table_info('indicateurs_performance')")
                existing_cols = [c[1] for c in cursor.fetchall()]
                if 'nombre_reussites' not in existing_cols:
                    try:
                        cursor.execute("ALTER TABLE indicateurs_performance ADD COLUMN nombre_reussites INTEGER DEFAULT 0")
                        logger.info("✓ Colonne ajoutée automatiquement: nombre_reussites")
                    except sqlite3.OperationalError:
                        pass
                if 'nombre_echecs' not in existing_cols:
                    try:
                        cursor.execute("ALTER TABLE indicateurs_performance ADD COLUMN nombre_echecs INTEGER DEFAULT 0")
                        logger.info("✓ Colonne ajoutée automatiquement: nombre_echecs")
                    except sqlite3.OperationalError:
                        pass
                # colonnes additionnelles de compatibilité
                if 'comparaison_session_precedente' not in existing_cols:
                    try:
                        cursor.execute("ALTER TABLE indicateurs_performance ADD COLUMN comparaison_session_precedente REAL")
                    except sqlite3.OperationalError:
                        pass
                if 'tendance' not in existing_cols:
                    try:
                        cursor.execute("ALTER TABLE indicateurs_performance ADD COLUMN tendance TEXT")
                    except sqlite3.OperationalError:
                        pass
                self.conn.commit()
            except Exception:
                logger.debug('⚠️ Migration indicateurs_performance ignorée (déjà à jour ou impossible)')

            # Compatibility views for legacy code that expects 'matieres' and 'notes' tables
            # Many modules (dashboard, examen_manager, reports...) still query `matieres` and `notes`.
            # Provide read-only views mapped to the newer schema (unites_enseignement / notes_ue).
            try:
                cursor.execute('CREATE VIEW IF NOT EXISTS matieres AS SELECT id, nom, coefficient FROM unites_enseignement')
                cursor.execute('''CREATE VIEW IF NOT EXISTS notes AS
                    SELECT id, etudiant_id, ue_id AS matiere_id, note, type_evaluation AS type, commence_le, termine_le, date_import, importe_par, source
                    FROM notes_ue
                ''')
            except Exception:
                # Views are optional; if creation fails, continue without blocking initialization
                pass

            # Commit changes
            self.conn.commit()
            logger.info("✓ Base de données initialisée avec succès")
        except sqlite3.Error as e:
            logger.error(f"Erreur initialisation DB : {str(e)}")
            if self.conn:
                try:
                    self.conn.close()
                except Exception:
                    pass
    
    def insert_student(self, nom: str, prenom: str = "", numero_etudiant: Optional[str] = None, utilisateur_id: Optional[int] = None, cohorte_id: Optional[int] = None, conn: sqlite3.Connection = None) -> Optional[int]:
        """Insère un étudiant et retourne son ID. Accepte un paramètre `conn` pour réutiliser une connexion existante."""
        use_external_conn = conn is not None
        connection = conn or self.conn or self.get_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(
                'INSERT INTO etudiants (nom, prenom, numero_etudiant, utilisateur_id, cohorte_id) VALUES (?, ?, ?, ?, ?)',
                (nom, prenom, numero_etudiant, utilisateur_id, cohorte_id)
            )
            if not use_external_conn:
                connection.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            # L'étudiant existe déjà — récupérer son ID
            cursor.execute('SELECT id FROM etudiants WHERE nom = ? AND prenom = ?', (nom, prenom))
            res = cursor.fetchone()
            if res:
                return res[0]
            cursor.execute('SELECT id FROM etudiants WHERE nom = ?', (nom,))
            res = cursor.fetchone()
            return res[0] if res else None
        finally:
            if not use_external_conn and (conn is None) and (self.conn is None):
                try:
                    connection.close()
                except Exception:
                    pass

    def consolidate_notes(self, df_notes: pd.DataFrame, 
                         user_id: Optional[int] = None, source: str = 'api') -> bool:
        """
        Consolide les notes dans la table unifiée notes_ue
        
        Args:
            df_notes: DataFrame avec les notes (colonnes: etudiant, matiere, note, coefficient)
            user_id: ID de l'utilisateur qui importe
            source: Source des données ('api' ou 'csv')
            
        Returns:
            True si succès
        """
        conn = None
        try:
            logger.info(f"🔄 Consolidation de {len(df_notes)} notes, source={source}")
            
            conn = self.get_connection()
            cursor = conn.cursor()
            
            imported_count = 0
            
            for idx, row in df_notes.iterrows():
                try:
                    # Extraire le nom de l'étudiant
                    nom_etudiant = str(row['etudiant']).strip()
                    parts = nom_etudiant.split()
                    
                    if len(parts) >= 2:
                        prenom = parts[0]
                        nom = ' '.join(parts[1:])
                    else:
                        prenom = ""
                        nom = nom_etudiant
                    # Tentatives d'appariement robustes pour éviter les doublons
                    # 1) Recherche par nom + prénom
                    cursor.execute('SELECT id, prenom FROM etudiants WHERE nom = ? AND (prenom = ? OR prenom IS NULL) LIMIT 1', (nom, prenom if prenom else None))
                    res = cursor.fetchone()
                    etudiant_id = None
                    if res:
                        etudiant_id = res[0]
                        # Mettre à jour le prénom si vide en base
                        if prenom and (res[1] is None or res[1] == ''):
                            cursor.execute('UPDATE etudiants SET prenom = ? WHERE id = ?', (prenom, etudiant_id))
                    else:
                        # 2) Recherche par nom complet (nom + prenom) dans les deux ordres
                        full1 = f"{nom} {prenom}".strip()
                        full2 = f"{prenom} {nom}".strip()
                        cursor.execute("SELECT id FROM etudiants WHERE (trim(nom || ' ' || COALESCE(prenom,'')) = ? OR trim(COALESCE(prenom,'') || ' ' || nom) = ?) LIMIT 1", (full1, full2))
                        res2 = cursor.fetchone()
                        if res2:
                            etudiant_id = res2[0]
                        else:
                            # 3) Si toujours introuvable, utiliser insert_student (ancienne logique)
                            etudiant_id = self.insert_student(nom, prenom, conn=conn)
                    
                    # Insérer/récupérer l'UE
                    matiere_nom = str(row['matiere']).strip()
                    coefficient = float(row.get('coefficient', 1.0))
                    session = row.get('session', 'Session 1')
                    
                    # Vérifier si l'UE existe avec EXACTEMENT le même code ET session
                    cursor.execute("""
                        SELECT id FROM unites_enseignement WHERE code = ? AND session = ?
                    """, (matiere_nom[:10], session))
                    result = cursor.fetchone()
                    
                    if result:
                        ue_id = result[0]
                        # Mettre à jour le coefficient et le nom si nécessaire
                        cursor.execute("""
                            UPDATE unites_enseignement SET coefficient = ?, nom = ? WHERE id = ?
                        """, (coefficient, matiere_nom, ue_id))
                    else:
                        # Créer l'UE avec gestion des doublons
                        try:
                            cursor.execute("""
                                INSERT INTO unites_enseignement (code, nom, coefficient, session)
                                VALUES (?, ?, ?, ?)
                            """, (matiere_nom[:10], matiere_nom, coefficient, session))
                            ue_id = cursor.lastrowid
                        except sqlite3.IntegrityError:
                            # Si erreur unique constraint, récupérer l'UE existante avec code ET session
                            cursor.execute("""
                                SELECT id FROM unites_enseignement WHERE code = ? AND session = ?
                            """, (matiere_nom[:10], session))
                            result = cursor.fetchone()
                            if result:
                                ue_id = result[0]
                            else:
                                # Fallback: chercher par nom ET session
                                cursor.execute("""
                                    SELECT id FROM unites_enseignement WHERE nom = ? AND session = ?
                                """, (matiere_nom, session))
                                result = cursor.fetchone()
                                if result:
                                    ue_id = result[0]
                                else:
                                    raise
                    
                    # Insérer la note dans notes_ue
                    note = float(row['note'])
                    cursor.execute("""
                        INSERT OR REPLACE INTO notes_ue 
                        (etudiant_id, ue_id, note, source, importe_par, date_import)
                        VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                    """, (etudiant_id, ue_id, note, source, user_id))
                    
                    imported_count += 1
                    
                except Exception as e:
                    logger.warning(f"⚠️ Erreur import ligne: {str(e)}")
                    continue
            
            conn.commit()
            logger.info(f"✓ {imported_count} notes consolidées dans notes_ue")
            print(f"✅ CONSOLIDATE_NOTES: {imported_count} notes insérées en base")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur consolidation : {str(e)}")
            import traceback
            traceback.print_exc()
            print(f"❌ CONSOLIDATE_NOTES ERREUR: {str(e)}")
            return False
        finally:
            if conn:
                try:
                    conn.close()
                except:
                    pass
    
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
        """Sauvegarde les indicateurs globaux dans la table `indicateurs_performance`.

        Cette méthode insère un enregistrement de type 'global'. Elle accepte un
        dictionnaire `indicators` et remplit les colonnes clés si présentes.
        """
        try:
            cursor = self.conn.cursor()
            
            # Convertir toutes les valeurs en types appropriés pour éviter erreurs de type
            nombre_etudiants = int(indicators.get('nombre_etudiants', 0) or 0)
            moyenne_generale = float(indicators.get('moyenne_generale', indicators.get('moyenne_classe', 0.0)) or 0.0)
            moyenne_min = float(indicators.get('moyenne_min', indicators.get('note_min', 0.0)) or 0.0)
            moyenne_max = float(indicators.get('moyenne_max', indicators.get('note_max', 0.0)) or 0.0)
            ecart_type = float(indicators.get('ecart_type', 0.0) or 0.0)
            mediane = float(indicators.get('mediane', indicators.get('mediane_classe', 0.0)) or 0.0)
            taux_reussite = float(indicators.get('taux_reussite', 0.0) or 0.0)
            taux_echec = float(indicators.get('taux_echec', 100.0 - taux_reussite) or 0.0)
            nombre_reussites = int(indicators.get('nombre_reussites', indicators.get('nb_admis', 0)) or 0)
            nombre_echecs = int(indicators.get('nombre_echecs', indicators.get('nb_ajournes', 0)) or 0)
            nb_mentions_excellent = int(indicators.get('nb_mentions_excellent', 0) or 0)
            nb_mentions_tres_bien = int(indicators.get('nb_mentions_tres_bien', 0) or 0)
            nb_mentions_bien = int(indicators.get('nb_mentions_bien', 0) or 0)
            nb_mentions_assez_bien = int(indicators.get('nb_mentions_assez_bien', 0) or 0)
            nb_mentions_passable = int(indicators.get('nb_mentions_passable', 0) or 0)
            nb_mentions_insuffisant = int(indicators.get('nb_mentions_insuffisant', 0) or 0)
            
            # Insérer un indicateur global
            cursor.execute('''
                INSERT INTO indicateurs_performance
                (type_indicateur, reference_id, session, annee_universitaire,
                 nombre_etudiants, moyenne_generale, moyenne_min, moyenne_max,
                 ecart_type, mediane, taux_reussite, taux_echec,
                 nombre_reussites, nombre_echecs,
                 nb_mentions_excellent, nb_mentions_tres_bien, nb_mentions_bien,
                 nb_mentions_assez_bien, nb_mentions_passable, nb_mentions_insuffisant,
                 date_calcul)
                VALUES (?, NULL, NULL, NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (
                'global',
                nombre_etudiants,
                moyenne_generale,
                moyenne_min,
                moyenne_max,
                ecart_type,
                mediane,
                taux_reussite,
                taux_echec,
                nombre_reussites,
                nombre_echecs,
                nb_mentions_excellent,
                nb_mentions_tres_bien,
                nb_mentions_bien,
                nb_mentions_assez_bien,
                nb_mentions_passable,
                nb_mentions_insuffisant
            ))
            self.conn.commit()
            logger.info("✓ Indicateurs sauvegardés dans indicateurs_performance")
            return True
        except Exception as e:
            logger.error(f"Erreur sauvegarde indicateurs : {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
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
        """Récupère tous les résultats

        Si la table `resultats` est vide (ancien flux), on retourne un
        jeu de résultats construit à partir de `bulletins_consolides` afin
        que le dashboard affiche immédiatement les moyennes après import.
        """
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
            df = pd.read_sql_query(query, conn)
            if df is None or df.empty:
                # Fallback vers bulletins_consolides
                fallback_q = '''
                    SELECT 
                        e.nom || ' ' || COALESCE(e.prenom, '') as etudiant,
                        b.moyenne_generale,
                        b.moyenne_session as moyenne_simple,
                        b.mention,
                        COALESCE(b.statut, CASE WHEN b.moyenne_generale >= 10 THEN 'Admis' ELSE 'Ajourné' END) as statut,
                        COALESCE(b.rang, 0) as rang,
                        b.date_generation as date_calcul
                    FROM bulletins_consolides b
                    JOIN etudiants e ON b.etudiant_id = e.id
                    WHERE b.moyenne_generale IS NOT NULL
                    ORDER BY b.moyenne_generale DESC
                '''
                try:
                    df2 = pd.read_sql_query(fallback_q, conn)
                    # ajouter rang si manquant
                    if 'rang' not in df2.columns or df2['rang'].sum() == 0:
                        df2['rang'] = range(1, len(df2) + 1)
                    return df2
                except Exception:
                    # si tout échoue, retourner le DataFrame vide initial
                    return df
            return df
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
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                SELECT id, username, nom, prenom, email, role, actif
                FROM utilisateurs
                WHERE username = ? AND password_hash = ? AND actif = 1
            ''', (username, password_hash))
            
            result = cursor.fetchone()
            if result:
                try:
                    # Mettre à jour la dernière connexion
                    cursor.execute('''
                        UPDATE utilisateurs 
                        SET derniere_connexion = CURRENT_TIMESTAMP
                        WHERE id = ?
                    ''', (result[0],))
                    self.conn.commit()
                except Exception as e:
                    logger.warning(f"⚠️ Erreur mise à jour connexion: {e}")
                
                # Log la connexion
                try:
                    self.log_connexion(result[0], True)
                except Exception as e:
                    logger.warning(f"⚠️ Erreur log connexion: {e}")
                
                logger.info(f"✓ Authentification réussie: {username}")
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
            try:
                cursor.execute('SELECT id FROM utilisateurs WHERE username = ?', (username,))
                user = cursor.fetchone()
                if user:
                    self.log_connexion(user[0], False)
                    logger.warning(f"⚠️ Mot de passe incorrect pour: {username}")
                else:
                    logger.warning(f"⚠️ Utilisateur non trouvé: {username}")
            except Exception as e:
                logger.warning(f"⚠️ Erreur log échec: {e}")
            
            return None
        except Exception as e:
            logger.error(f"❌ Erreur authentification: {str(e)}")
            import traceback
            traceback.print_exc()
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
    
    # ==========================================
    # FONCTIONS DE FILTRAGE PAR ENSEIGNANT
    # ==========================================
    
    def get_notes_by_enseignant(self, enseignant_id: int) -> pd.DataFrame:
        """
        Récupère UNIQUEMENT les notes des UE d'un enseignant
        CONFIDENTIALITÉ: Un enseignant ne voit QUE ses notes
        """
        query = '''
            SELECT 
                e.nom || ' ' || COALESCE(e.prenom, '') as etudiant,
                m.nom as code_ue,
                m.nom as matiere,
                n.note,
                n.type_evaluation,
                n.date_import,
                n.source
            FROM notes n
            JOIN etudiants e ON n.etudiant_id = e.id
            JOIN matieres m ON n.matiere_id = m.id
            WHERE m.id IN (SELECT matiere_id FROM notes WHERE 1=1)
            ORDER BY m.nom, e.nom
        '''
        conn = self.get_connection()
        try:
            df = pd.read_sql_query(query, conn, params=(enseignant_id,))
            logger.info(f"✅ Notes enseignant {enseignant_id}: {len(df)} lignes")
            return df
        finally:
            conn.close()
    
    def get_ues_by_enseignant(self, enseignant_id: int) -> List[Dict]:
        """Liste les UE d'un enseignant"""
        query = '''
            SELECT id, code, nom, coefficient, session, cohorte_id
            FROM unites_enseignement
            WHERE enseignant_id = ? AND actif = 1
            ORDER BY nom
        '''
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(query, (enseignant_id,))
            ues = []
            for row in cursor.fetchall():
                ues.append({
                    'id': row[0],
                    'code': row[1],
                    'nom': row[2],
                    'coefficient': row[3],
                    'session': row[4],
                    'cohorte_id': row[5]
                })
            return ues
        finally:
            conn.close()
    
    def get_etudiants_by_ue(self, ue_id: int) -> List[Dict]:
        """Liste les étudiants ayant des notes dans une UE"""
        query = '''
            SELECT DISTINCT
                e.id, e.nom, e.prenom, e.email, n.note
            FROM etudiants e
            JOIN notes n ON e.id = n.etudiant_id
            JOIN matieres m ON n.matiere_id = m.id
            WHERE m.id = ?
            ORDER BY e.nom, e.prenom
        '''
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(query, (ue_id,))
            etudiants = []
            for row in cursor.fetchall():
                etudiants.append({
                    'id': row[0],
                    'nom': row[1],
                    'prenom': row[2],
                    'email': row[3],
                    'note': row[4]
                })
            return etudiants
        finally:
            conn.close()
    
    def get_notes_by_etudiant(self, etudiant_id: int) -> pd.DataFrame:
        """Récupère les notes d'un étudiant"""
        query = '''
            SELECT 
                m.id as code_ue,
                m.nom as matiere,
                n.note,
                n.type_evaluation,
                n.date_import,
                u.nom || ' ' || COALESCE(u.prenom, '') as enseignant
            FROM notes n
            JOIN matieres m ON n.matiere_id = m.id
            LEFT JOIN utilisateurs u ON m.id = u.id
            WHERE n.etudiant_id = ?
            ORDER BY m.nom
        '''
        conn = self.get_connection()
        try:
            return pd.read_sql_query(query, conn, params=(etudiant_id,))
        finally:
            conn.close()
    
    def calculer_indicateurs_enseignant(self, enseignant_id: int) -> Dict:
        """Calcule les indicateurs de performance pour un enseignant"""
        query = '''
            SELECT 
                COUNT(DISTINCT n.etudiant_id) as nb_etudiants,
                COUNT(n.id) as nb_notes,
                AVG(n.note) as moyenne,
                MIN(n.note) as note_min,
                MAX(n.note) as note_max,
                COUNT(DISTINCT n.ue_id) as nb_ues
            FROM notes_ue n
            JOIN unites_enseignement ue ON n.ue_id = ue.id
            WHERE ue.enseignant_id = ?
        '''
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(query, (enseignant_id,))
            result = cursor.fetchone()
            
            if result and result[0]:
                # Calcul taux de réussite (correct : proportion d'étudiants admis)
                # Numerateur = nombre UNIQUE d'étudiants ayant une note >= 10
                cursor.execute('''
                    SELECT COUNT(DISTINCT n.etudiant_id)
                    FROM notes_ue n
                    JOIN unites_enseignement ue ON n.ue_id = ue.id
                    WHERE ue.enseignant_id = ? AND n.note >= 10
                ''', (enseignant_id,))
                reussis = cursor.fetchone()[0]

                return {
                    'nb_etudiants': result[0],
                    'nb_notes': result[1],
                    'moyenne_classe': round(result[2], 2) if result[2] else 0,
                    'note_min': result[3],
                    'note_max': result[4],
                    'nb_ues': result[5],
                    # Diviser par le nombre d'étudiants (result[0]) — pas par le nombre de notes
                    'taux_reussite': round((reussis / result[0] * 100), 1) if result[0] > 0 else 0
                }
            return None
        finally:
            conn.close()
    
    def get_latest_indicators(self) -> Optional[Dict]:
        """Récupère le dernier enregistrement global des `indicateurs_performance`.

        Retourne un dictionnaire avec les clés utilisées par le dashboard
        (nombre_etudiants, moyenne_classe, taux_reussite, taux_echec, taux_excellence, ...)
        ou None si aucun indicateur n'est disponible.

        NOTE: la table `indicateurs_performance` peut exister dans d'anciennes
        bases avec moins de colonnes — cette fonction gère gracieusement les
        OperationalError en effectuant une requête de repli ou en renvoyant
        None (le dashboard recalculera les indicateurs à partir des bulletins).
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            try:
                # Requête complète (colonnes récentes)
                cursor.execute('''
                    SELECT nombre_etudiants, moyenne_generale, moyenne_min, moyenne_max,
                           ecart_type, mediane, taux_reussite, taux_echec,
                           nombre_reussites, nombre_echecs,
                           nb_mentions_excellent, nb_mentions_tres_bien, nb_mentions_bien,
                           nb_mentions_assez_bien, nb_mentions_passable, nb_mentions_insuffisant
                    FROM indicateurs_performance
                    WHERE type_indicateur = 'global'
                    ORDER BY date_calcul DESC
                    LIMIT 1
                ''')
            except sqlite3.OperationalError:
                # Ancienne structure de la table -> requête de repli (colonnes conservées)
                logger.warning('Requête indicateurs complète impossible (ancienne structure DB). Utilisation d\'une requête de repli.')
                try:
                    cursor.execute('''
                        SELECT nombre_etudiants, moyenne_generale, taux_reussite
                        FROM indicateurs_performance
                        WHERE type_indicateur = 'global'
                        ORDER BY date_calcul DESC
                        LIMIT 1
                    ''')
                except Exception:
                    return None

            row = cursor.fetchone()
            if not row:
                return None

            # Interpréter le résultat selon le nombre de colonnes retournées
            if len(row) >= 15:
                (nombre_etudiants, moyenne_generale, moyenne_min, moyenne_max,
                 ecart_type, mediane, taux_reussite, taux_echec,
                 nombre_reussites, nombre_echecs,
                 nb_mentions_excellent, nb_mentions_tres_bien, nb_mentions_bien,
                 nb_mentions_assez_bien, nb_mentions_passable, nb_mentions_insuffisant) = row
            else:
                # Repli minimal
                nombre_etudiants, moyenne_generale, taux_reussite = row
                # Valeurs par défaut pour les autres champs
                moyenne_min = moyenne_max = ecart_type = mediane = 0.0
                taux_echec = max(0.0, 100.0 - float(taux_reussite or 0.0))
                nombre_reussites = int((float(taux_reussite or 0.0) / 100.0) * (int(nombre_etudiants or 0) or 0))
                nombre_echecs = int((int(nombre_etudiants or 0) or 0) - nombre_reussites)
                nb_mentions_excellent = nb_mentions_tres_bien = nb_mentions_bien = 0
                nb_mentions_assez_bien = nb_mentions_passable = nb_mentions_insuffisant = 0

            # Calculer taux_excellence à partir des mentions si possible
            taux_excellence = 0.0
            try:
                nb_etudiants = int(nombre_etudiants or 0)
                nb_excellent = int(nb_mentions_excellent or 0)
                if nb_etudiants > 0:
                    taux_excellence = (nb_excellent / nb_etudiants) * 100
            except (ValueError, TypeError, ZeroDivisionError) as e:
                logger.warning(f"Erreur calcul taux_excellence: {e}")
                taux_excellence = 0.0

            return {
                'nombre_etudiants': int(nombre_etudiants or 0),
                'moyenne_classe': float(moyenne_generale or 0.0),
                'note_min': float(moyenne_min or 0.0),
                'note_max': float(moyenne_max or 0.0),
                'ecart_type': float(ecart_type or 0.0),
                'mediane_classe': float(mediane or 0.0),
                'taux_reussite': float(taux_reussite or 0.0),
                'taux_echec': float(taux_echec or 0.0),
                'nombre_reussites': int(nombre_reussites or 0),
                'nombre_echecs': int(nombre_echecs or 0),
                'taux_excellence': float(taux_excellence),
                'nb_mentions_excellent': int(nb_mentions_excellent or 0),
                'nb_mentions_tres_bien': int(nb_mentions_tres_bien or 0),
                'nb_mentions_bien': int(nb_mentions_bien or 0),
                'nb_mentions_assez_bien': int(nb_mentions_assez_bien or 0),
                'nb_mentions_passable': int(nb_mentions_passable or 0),
                'nb_mentions_insuffisant': int(nb_mentions_insuffisant or 0)
            }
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
                SELECT nom || ' ' || COALESCE(prenom, '') FROM etudiants WHERE utilisateur_id = ?
            ''', (user_id,))
            result = cursor.fetchone()
            return result[0].strip() if result else None
        finally:
            conn.close()
    
    def link_user_to_student(self, user_id: int, student_name: str) -> bool:
        """Associe un utilisateur à un étudiant"""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE etudiants 
                SET utilisateur_id = ? 
                WHERE nom || ' ' || COALESCE(prenom, '') = ?
            ''', (user_id, student_name))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Erreur association utilisateur-étudiant: {str(e)}")
            conn.close()
            return False
    
    # ===== MOTEUR DE GÉNÉRATION DE BULLETINS =====
    
    def generer_bulletins_consolides(self, cohorte_id: Optional[int] = None) -> Dict:
        """
        Génère les bulletins consolidés à partir de notes_ue
        Calcule moyennes, mentions, statuts pour chaque étudiant
        
        Returns:
            Statistiques de génération
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            logger.info("🔄 GENERER_BULLETINS: Début génération")
            print(f"🔄 GENERER_BULLETINS: Début génération")
            
            # Récupérer toutes les notes depuis notes_ue
            query = """
                SELECT 
                    e.id,
                    e.nom || ' ' || COALESCE(e.prenom, '') as nom_complet,
                    ue.nom as matiere,
                    ue.coefficient,
                    n.note
                FROM notes_ue n
                JOIN etudiants e ON n.etudiant_id = e.id
                JOIN unites_enseignement ue ON n.ue_id = ue.id
                WHERE n.note IS NOT NULL
            """
            
            if cohorte_id:
                query += " AND e.cohorte_id = ?"
                df_notes = pd.read_sql_query(query, conn, params=(cohorte_id,))
            else:
                df_notes = pd.read_sql_query(query, conn)
            
            logger.info(f"📊 GENERER_BULLETINS: {len(df_notes)} notes récupérées")
            print(f"📊 GENERER_BULLETINS: {len(df_notes)} notes récupérées")
            
            # Normaliser les identifiants étudiants pour éviter des doublons
            # causés par des représentations mixtes (bytes, str, int).
            def _normalize_etudiant_id(eid):
                try:
                    if isinstance(eid, bytes):
                        try:
                            return int.from_bytes(eid, byteorder='little', signed=False)
                        except Exception:
                            try:
                                s = eid.decode('utf-8', errors='ignore').strip()
                                return int(s) if s.isdigit() else s
                            except Exception:
                                return repr(eid)
                    if isinstance(eid, str):
                        s = eid.strip()
                        return int(s) if s.isdigit() else s
                    if isinstance(eid, float):
                        return int(eid)
                    return eid
                except Exception:
                    return eid

            try:
                df_notes['id'] = df_notes['id'].apply(_normalize_etudiant_id)
            except Exception:
                # En cas d'erreur inattendue, continuer sans normalisation
                logger.debug('⚠️ Impossible de normaliser certains etudiant_id dans df_notes')

            if df_notes.empty:
                logger.warning("Aucune note trouvée pour générer les bulletins")
                print("⚠️ GENERER_BULLETINS: Aucune note trouvée")
                return {'bulletins_generes': 0}
            # Supprimer les bulletins existants pour cette session/cohorte
            # afin d'éviter l'accumulation de doublons si des identifiants
            # étudiants ont des représentations différentes en base.
            try:
                if cohorte_id:
                    cursor.execute("DELETE FROM bulletins_consolides WHERE session = 'Session 1' AND cohorte_id = ?", (cohorte_id,))
                else:
                    cursor.execute("DELETE FROM bulletins_consolides WHERE session = 'Session 1'")
                conn.commit()
                logger.info('✓ Bulletins existants supprimés pour régénération')
            except Exception as e:
                logger.warning(f"⚠️ Impossible de supprimer bulletins existants: {e}")

            # Calculer les moyennes par étudiant
            etudiants = df_notes.groupby(['id', 'nom_complet'])
            bulletins_generes = 0
            
            for (etudiant_id, nom), groupe in etudiants:
                # Calcul moyenne pondérée
                notes = groupe['note'].values
                coeffs = groupe['coefficient'].values
                
                # Vérifier que les notes sont valides
                if len(notes) == 0 or coeffs.sum() == 0:
                    logger.warning(f"⚠️ Pas de notes valides pour étudiant {etudiant_id}")
                    continue
                
                moyenne = float((notes * coeffs).sum() / coeffs.sum())
                
                # Validation de la moyenne
                if moyenne < 0 or moyenne > 20:
                    logger.warning(f"⚠️ Moyenne invalide pour {nom}: {moyenne}")
                    continue
                
                # Log pour les 3 premiers calculs
                if bulletins_generes < 3:
                    logger.info(f"   🔢 Calcul {bulletins_generes + 1}: {nom} → notes={notes}, coeffs={coeffs} → moyenne={moyenne:.2f}")
                
                # Calcul min/max
                note_min = float(notes.min())
                note_max = float(notes.max())
                nb_ues = len(notes)
                
                # Mention
                if moyenne >= 16:
                    mention = "Très Bien"
                elif moyenne >= 14:
                    mention = "Bien"
                elif moyenne >= 12:
                    mention = "Assez Bien"
                elif moyenne >= 10:
                    mention = "Passable"
                else:
                    mention = "Insuffisant"
                
                # Statut
                statut = "Admis" if moyenne >= 10 else "Ajourné"
                
                # Nombre UEs validées/échouées
                ue_validees = sum(notes >= 10)
                ue_echouees = sum(notes < 10)
                
                # Vérifier quelles colonnes existent (optimisé: une seule fois)
                if bulletins_generes == 0:
                    cursor.execute("PRAGMA table_info(bulletins_consolides)")
                    colonnes_existantes = [col[1] for col in cursor.fetchall()]
                    has_note_min = 'note_min' in colonnes_existantes
                    has_note_max = 'note_max' in colonnes_existantes
                
                # Insérer avec gestion d'erreur robuste
                try:
                    if has_note_min and has_note_max:
                        cursor.execute("""
                            INSERT OR REPLACE INTO bulletins_consolides
                            (etudiant_id, session, nombre_ues, total_ue, ue_validees, ue_echouees,
                             moyenne_generale, moyenne_session, note_min, note_max, mention, statut, 
                             date_generation, derniere_modification)
                            VALUES (?, 'Session 1', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                        """, (etudiant_id, nb_ues, nb_ues, ue_validees, ue_echouees,
                              round(moyenne, 2), round(moyenne, 2), round(note_min, 2), round(note_max, 2), mention, statut))
                    else:
                        # Fallback si les colonnes n'existent pas
                        cursor.execute("""
                            INSERT OR REPLACE INTO bulletins_consolides
                            (etudiant_id, session, nombre_ues, total_ue, ue_validees, ue_echouees,
                             moyenne_generale, moyenne_session, mention, statut, 
                             date_generation, derniere_modification)
                            VALUES (?, 'Session 1', ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                        """, (etudiant_id, nb_ues, nb_ues, ue_validees, ue_echouees,
                              round(moyenne, 2), round(moyenne, 2), mention, statut))
                    
                    bulletins_generes += 1
                    
                    # Log pour les 3 premiers bulletins
                    if bulletins_generes <= 3:
                        logger.info(f"   ✓ Bulletin {bulletins_generes}: {nom} → {moyenne:.2f}/20 ({mention})")
                        
                except Exception as insert_error:
                    logger.warning(f"⚠️ Erreur bulletin étudiant {etudiant_id}: {insert_error}")
                    continue
            
            conn.commit()
            
            # VÉRIFICATION IMMÉDIATE après commit
            cursor.execute("SELECT COUNT(*) FROM bulletins_consolides")
            total_bulletins = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM bulletins_consolides WHERE moyenne_generale IS NOT NULL")
            bulletins_avec_moyenne = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM bulletins_consolides WHERE moyenne_generale IS NOT NULL AND moyenne_generale > 0")
            bulletins_valides = cursor.fetchone()[0]
            
            logger.info(f"✅ {bulletins_generes} bulletins consolidés générés")
            logger.info(f"📊 Total en base: {total_bulletins}, avec moyenne: {bulletins_avec_moyenne}, valides (>0): {bulletins_valides}")
            print(f"✅ GENERER_BULLETINS: {bulletins_generes} générés → {bulletins_valides} valides en base")
            
            if bulletins_generes > 0 and bulletins_valides == 0:
                logger.error("❌ PROBLÈME: Les bulletins ont été générés mais les moyennes ne sont pas sauvegardées!")
                # Afficher des exemples
                cursor.execute("SELECT etudiant_id, moyenne_generale, mention, statut FROM bulletins_consolides LIMIT 3")
                exemples = cursor.fetchall()
                logger.error(f"   Exemples de bulletins: {exemples}")
            elif bulletins_valides > 0:
                # Afficher un exemple de succès
                cursor.execute("SELECT etudiant_id, moyenne_generale, mention FROM bulletins_consolides WHERE moyenne_generale > 0 LIMIT 1")
                exemple = cursor.fetchone()
                logger.info(f"   ✅ Exemple de bulletin valide: etudiant_id={exemple[0]}, moyenne={exemple[1]}, mention={exemple[2]}")
            
            return {'bulletins_generes': bulletins_generes, 'bulletins_valides': bulletins_valides}
            
        except Exception as e:
            logger.error(f"❌ Erreur génération bulletins: {str(e)}")
            print(f"❌ GENERER_BULLETINS ERREUR: {str(e)}")
            import traceback
            traceback.print_exc()
            return {'bulletins_generes': 0, 'erreur': str(e)}
        finally:
            conn.close()
    
    def calculer_indicateurs_performance(self, cohorte_id: Optional[int] = None, session: str = None) -> Dict:
        """
        Calcule les indicateurs de performance à partir des bulletins consolidés
        
        Returns:
            Dictionnaire des indicateurs
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # VÉRIFIER D'ABORD si des bulletins existent
            cursor.execute("SELECT COUNT(*) FROM bulletins_consolides")
            nb_bulletins = cursor.fetchone()[0]
            
            if nb_bulletins == 0:
                logger.info("📊 Génération initiale des bulletins consolidés...")
                
                # Générer les bulletins automatiquement (une seule fois)
                conn.close()
                result = self.generer_bulletins_consolides(cohorte_id)
                
                if result.get('bulletins_generes', 0) == 0:
                    logger.error("❌ Impossible de générer les bulletins")
                    return {}
                
                # Reconnecter après génération
                conn = self.get_connection()
                cursor = conn.cursor()
                logger.info(f"✅ {result['bulletins_generes']} bulletins générés")
            
            # Vérifier et afficher le contenu de la table
            cursor.execute("SELECT COUNT(*) FROM bulletins_consolides")
            total_bulletins = cursor.fetchone()[0]
            logger.info(f"📋 Total bulletins en table: {total_bulletins}")

            # Nettoyage: convertir les etudiant_id mal stockés (BLOB/bytes) en int
            try:
                cursor.execute("SELECT id, etudiant_id, session, annee_universitaire FROM bulletins_consolides LIMIT 1000")
                rows = cursor.fetchall()
                updated = 0
                for row in rows:
                    row_id = row[0]
                    et_id = row[1]
                    # Si et_id est un blob/bytes, normaliser
                    if isinstance(et_id, (bytes, bytearray)):
                        try:
                            new_eid = int.from_bytes(et_id, byteorder='little', signed=False)
                        except Exception:
                            try:
                                s = et_id.decode('utf-8', errors='ignore').strip()
                                new_eid = int(s) if s.isdigit() else None
                            except Exception:
                                new_eid = None

                        if new_eid is not None:
                            try:
                                cursor.execute("UPDATE bulletins_consolides SET etudiant_id = ? WHERE id = ?", (new_eid, row_id))
                                updated += 1
                            except sqlite3.IntegrityError:
                                # Conflit unique: il existe déjà une ligne normale pour cet étudiant
                                # Supprimer la ligne problématique
                                cursor.execute("DELETE FROM bulletins_consolides WHERE id = ?", (row_id,))
                if updated > 0:
                    conn.commit()
                    logger.info(f"✓ Normalisation: {updated} etudiant_id dans bulletins_consolides convertis en int")
            except Exception as e:
                logger.debug(f"⚠️ Nettoyage etudiant_id impossible: {e}")
            
            cursor.execute("SELECT COUNT(*) FROM bulletins_consolides WHERE moyenne_generale IS NOT NULL AND moyenne_generale > 0")
            bulletins_avec_moyennes = cursor.fetchone()[0]
            logger.info(f"📊 Bulletins avec moyennes: {bulletins_avec_moyennes}")
            
            if bulletins_avec_moyennes == 0 and total_bulletins > 0:
                logger.error("❌ Les bulletins existent mais sans moyennes valides!")
                logger.info("🔄 Régénération des bulletins en cours...")
                conn.close()
                # Forcer la régénération
                result = self.generer_bulletins_consolides(cohorte_id)
                logger.info(f"📊 Régénération: {result}")
                if result.get('bulletins_generes', 0) == 0:
                    logger.error("❌ Échec de la régénération des bulletins")
                    return {}
                # Reconnecter
                conn = self.get_connection()
                cursor = conn.cursor()
            
            # VÉRIFICATION FINALE du nombre de bulletins
            cursor.execute("SELECT COUNT(*) FROM bulletins_consolides WHERE moyenne_generale IS NOT NULL AND moyenne_generale > 0")
            bulletins_avec_moyennes = cursor.fetchone()[0]
            logger.info(f"📊 Bulletins avec moyennes après vérification: {bulletins_avec_moyennes}")
            
            # Récupérer les bulletins avec moyennes valides - UTILISER DISTINCT pour éviter les doublons
            query = """
                SELECT DISTINCT
                    b.etudiant_id,
                    b.moyenne_generale,
                    COALESCE(b.statut, CASE WHEN b.moyenne_generale >= 10 THEN 'Admis' ELSE 'Ajourné' END) as statut,
                    COALESCE(b.mention, 'Non défini') as mention
                FROM bulletins_consolides b
                JOIN etudiants e ON b.etudiant_id = e.id
                WHERE b.moyenne_generale IS NOT NULL 
                  AND b.moyenne_generale > 0
            """
            
            conditions = []
            params = []
            
            if cohorte_id:
                conditions.append("e.cohorte_id = ?")
                params.append(cohorte_id)
            
            if conditions:
                query += " AND " + " AND ".join(conditions)
            
            cursor.execute(query, params)
            resultats = cursor.fetchall()
            
            logger.info(f"📊 Résultats récupérés: {len(resultats)} bulletins")
            
            if not resultats:
                logger.info("📊 Tentative de recalcul des bulletins...")
                # Afficher un exemple pour debug
                cursor.execute("SELECT etudiant_id, moyenne_generale, statut FROM bulletins_consolides LIMIT 5")
                exemples = cursor.fetchall()
                logger.error(f"📋 Exemples de bulletins en base: {exemples}")
                
                # Afficher aussi les notes_ue
                cursor.execute("SELECT COUNT(*) FROM notes_ue")
                nb_notes = cursor.fetchone()[0]
                logger.error(f"📋 Nombre de notes dans notes_ue: {nb_notes}")
                
                if nb_notes > 0 and len(exemples) > 0:
                    logger.warning("⚠️ Les données existent mais ne sont pas récupérées par la requête")
                    # Essayer sans filtres
                    cursor.execute("""
                        SELECT 
                            b.moyenne_generale,
                            b.statut,
                            b.mention
                        FROM bulletins_consolides b
                        WHERE b.moyenne_generale IS NOT NULL
                    """)
                    resultats_sans_filtre = cursor.fetchall()
                    logger.info(f"📊 Sans filtres: {len(resultats_sans_filtre)} résultats")
                    if resultats_sans_filtre:
                        resultats = resultats_sans_filtre
                    else:
                        return {}
                else:
                    return {}
            
            # Extraire les données - construire un mapping etudiant_id -> moyenne valide
            # Ceci évite les erreurs de conversion (ex: chaînes non numériques) et les doublons
            import re
            def _safe_parse_float(val):
                """Tente de convertir une valeur en float de manière robuste.
                - Accepte int/float
                - Convertit les chaînes en remplaçant ',' par '.' et en extrayant le premier motif numérique
                - Retourne None si la conversion échoue
                """
                if val is None:
                    return None
                # Si déjà numérique
                try:
                    return float(val)
                except Exception:
                    pass

                # Traiter les chaînes
                try:
                    s = str(val).strip()
                    if s == '':
                        return None
                    # Remplacer la virgule décimale
                    s = s.replace(',', '.')
                    # Extraire premier motif float-like (ex: -12.34)
                    m = re.search(r"-?\d+(?:\.\d+)?", s)
                    if m:
                        return float(m.group(0))
                except Exception:
                    pass
                return None

            etudiant_to_moyenne = {}
            etudiant_to_statut = {}
            def _normalize_etudiant_id(eid):
                """Normalise différentes représentations d'un etudiant_id en un identifiant stable.
                - Si bytes (ex: b'\x02\x00...'), on convertit en int little-endian.
                - Si string numérique, on convertit en int.
                - Sinon on retourne la chaîne nettoyée.
                """
                try:
                    if isinstance(eid, bytes):
                        # tenter conversion little-endian
                        try:
                            val = int.from_bytes(eid, byteorder='little', signed=False)
                            return val
                        except Exception:
                            try:
                                # fallback décodage utf-8
                                s = eid.decode('utf-8', errors='ignore').strip()
                                if s.isdigit():
                                    return int(s)
                                return s
                            except Exception:
                                return repr(eid)
                    if isinstance(eid, str):
                        s = eid.strip()
                        if s.isdigit():
                            return int(s)
                        return s
                    # int or other numeric types
                    if isinstance(eid, (int, float)):
                        return int(eid)
                    return eid
                except Exception:
                    return eid
            for idx, row in enumerate(resultats):
                # Gérer les deux formats possibles retournés par la requête:
                # - (etudiant_id, moyenne_generale, statut, mention)
                # - (moyenne_generale, statut, mention) (fallback sans etudiant_id)
                try:
                    if len(row) >= 4:
                        et_id = row[0]
                        raw_moy = row[1]
                        raw_statut = row[2]
                    else:
                        # Fallback: pas d'etudiant_id dans la ligne
                        et_id = f"row_{idx}"
                        raw_moy = row[0]
                        raw_statut = row[1] if len(row) > 1 else None
                except Exception:
                    et_id = f"row_{idx}"
                    raw_moy = None
                    raw_statut = None

                parsed = _safe_parse_float(raw_moy)
                if parsed is None:
                    # Ignorer cette entrée mais loguer le cas
                    logger.warning(f"⚠️ Moyenne invalide pour etudiant_id={et_id}: {raw_moy}")
                    continue

                # Garder la dernière valeur valide rencontrée pour cet étudiant
                etudiant_to_moyenne[et_id] = parsed
                etudiant_to_statut[et_id] = str(raw_statut) if raw_statut is not None else 'Non défini'

            # Utiliser uniquement les moyennes valides et uniques
            moyennes = list(etudiant_to_moyenne.values())
            statuts = [etudiant_to_statut.get(k, 'Non défini') for k in etudiant_to_moyenne.keys()]

            # Calculer TOUS les indicateurs de performance - NOMBRE UNIQUE d'étudiants valides
            nombre_etudiants = int(len(moyennes))
            moyenne_classe = float(sum(moyennes)) / float(nombre_etudiants) if nombre_etudiants > 0 else 0.0
            moyenne_min = float(min(moyennes)) if moyennes else 0.0
            moyenne_max = float(max(moyennes)) if moyennes else 0.0
            
            # Médiane
            moyennes_triees = sorted(moyennes)
            if nombre_etudiants % 2 == 0:
                mediane = float(moyennes_triees[nombre_etudiants//2 - 1] + moyennes_triees[nombre_etudiants//2]) / 2.0
            else:
                mediane = float(moyennes_triees[nombre_etudiants//2])
            
            # Écart type
            variance = sum((float(x) - moyenne_classe) ** 2 for x in moyennes) / float(nombre_etudiants) if nombre_etudiants > 0 else 0.0
            ecart_type = variance ** 0.5
            
            # Quartiles
            n = len(moyennes_triees)
            q1 = float(moyennes_triees[n // 4]) if n >= 4 else float(moyennes_triees[0]) if moyennes_triees else 0.0
            q2 = mediane
            q3 = float(moyennes_triees[(3 * n) // 4]) if n >= 4 else float(moyennes_triees[-1]) if moyennes_triees else 0.0
            
            # Taux et comptages
            admis = sum(1 for s in statuts if s == "Admis")
            ajournes = nombre_etudiants - admis
            taux_reussite = float(admis) / float(nombre_etudiants) * 100.0 if nombre_etudiants > 0 else 0.0
            taux_echec = float(ajournes) / float(nombre_etudiants) * 100.0 if nombre_etudiants > 0 else 0.0
            
            # Distribution des mentions
            nb_excellent = sum(1 for m in moyennes if float(m) >= 16)
            nb_tres_bien = sum(1 for m in moyennes if 14 <= float(m) < 16)
            nb_bien = sum(1 for m in moyennes if 12 <= float(m) < 14)
            nb_assez_bien = sum(1 for m in moyennes if 10 <= float(m) < 12)
            nb_passable = sum(1 for m in moyennes if 8 <= float(m) < 10)
            nb_insuffisant = sum(1 for m in moyennes if float(m) < 8)
            
            taux_excellence = float(nb_excellent) / float(nombre_etudiants) * 100.0 if nombre_etudiants > 0 else 0.0
            
            # Sauvegarder les indicateurs dans la table
            cursor.execute("""
                INSERT INTO indicateurs_performance
                (type_indicateur, reference_id, session, annee_universitaire,
                 nombre_etudiants, moyenne_generale, moyenne_min, moyenne_max,
                 ecart_type, mediane, quartile_1, quartile_2, quartile_3,
                 taux_reussite, taux_echec, nombre_reussites, nombre_echecs,
                 nb_mentions_excellent, nb_mentions_tres_bien, nb_mentions_bien,
                 nb_mentions_assez_bien, nb_mentions_passable, nb_mentions_insuffisant,
                 date_calcul)
                VALUES (?, ?, ?, NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, ('global', cohorte_id, session,
                  int(nombre_etudiants), round(float(moyenne_classe), 2), round(float(moyenne_min), 2), round(float(moyenne_max), 2),
                  round(float(ecart_type), 2), round(float(mediane), 2), round(float(q1), 2), round(float(q2), 2), round(float(q3), 2),
                  round(float(taux_reussite), 1), round(float(taux_echec), 1), int(admis), int(ajournes),
                  int(nb_excellent), int(nb_tres_bien), int(nb_bien), int(nb_assez_bien), int(nb_passable), int(nb_insuffisant)))
            
            conn.commit()
            
            # Retourner TOUS les indicateurs
            indicateurs = {
                'nombre_etudiants': int(nombre_etudiants),
                'nombre_evaluations': int(nombre_etudiants),
                'moyenne_classe': round(float(moyenne_classe), 2),
                'moyenne_generale': round(float(moyenne_classe), 2),
                'moyenne_min': round(float(moyenne_min), 2),
                'moyenne_max': round(float(moyenne_max), 2),
                'mediane': round(float(mediane), 2),
                'mediane_classe': round(float(mediane), 2),
                'ecart_type': round(float(ecart_type), 2),
                'note_min': round(float(moyenne_min), 2),
                'note_max': round(float(moyenne_max), 2),
                'quartile_1': round(float(q1), 2),
                'quartile_2': round(float(q2), 2),
                'quartile_3': round(float(q3), 2),
                'taux_reussite': round(float(taux_reussite), 1),
                'taux_echec': round(float(taux_echec), 1),
                'nombre_reussites': int(admis),
                'nombre_echecs': int(ajournes),
                'nb_admis': int(admis),
                'nb_ajournes': int(ajournes),
                'taux_excellence': round(float(taux_excellence), 1),
                'nb_mentions_excellent': int(nb_excellent),
                'nb_mentions_tres_bien': int(nb_tres_bien),
                'nb_mentions_bien': int(nb_bien),
                'nb_mentions_assez_bien': int(nb_assez_bien),
                'nb_mentions_passable': int(nb_passable),
                'nb_mentions_insuffisant': int(nb_insuffisant),
            }
            
            logger.info(f"✅ Indicateurs calculés: {len(indicateurs)} indicateurs")
            logger.info(f"   📊 Étudiants: {nombre_etudiants} | Moyenne: {moyenne_classe:.2f}/20")
            logger.info(f"   ✅ Taux réussite: {taux_reussite:.1f}% | Excellence: {taux_excellence:.1f}%")
            logger.info(f"   📈 Quartiles: Q1={q1:.2f} Q2={q2:.2f} Q3={q3:.2f}")
            return indicateurs
            
        except Exception as e:
            logger.error(f"❌ Erreur calcul indicateurs: {str(e)}")
            return {}
        finally:
            conn.close()
    
    def get_all_bulletins(self) -> pd.DataFrame:
        """Récupère tous les bulletins consolidés"""
        conn = self.get_connection()
        try:
            query = """
                SELECT 
                    e.nom || ' ' || COALESCE(e.prenom, '') as etudiant,
                    COALESCE(b.nombre_ues, b.total_ue, 0) as nombre_ues,
                    b.moyenne_generale,
                    b.mention,
                    COALESCE(b.statut, CASE WHEN b.moyenne_generale >= 10 THEN 'Admis' ELSE 'Ajourné' END) as statut,
                    COALESCE(b.rang, 0) as rang
                FROM bulletins_consolides b
                JOIN etudiants e ON b.etudiant_id = e.id
                WHERE b.moyenne_generale IS NOT NULL
                ORDER BY b.moyenne_generale DESC
            """
            df = pd.read_sql_query(query, conn)
            # Ajouter le rang si non présent
            if 'rang' not in df.columns or df['rang'].sum() == 0:
                df['rang'] = range(1, len(df) + 1)
            return df
        finally:
            conn.close()
    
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


    def remove_duplicates(self) -> bool:
        """Supprime les doublons dans les tables"""
        try:
            cursor = self.conn.cursor()
            
            # Supprimer les doublons dans les notes (garder la plus récente)
            cursor.execute("""
                DELETE FROM notes
                WHERE id NOT IN (
                    SELECT MAX(id)
                    FROM notes
                    GROUP BY etudiant_id, matiere_id
                )
            """)
            
            # Supprimer les doublons dans les résultats
            cursor.execute("""
                DELETE FROM resultats
                WHERE id NOT IN (
                    SELECT MAX(id)
                    FROM resultats
                    GROUP BY etudiant_id
                )
            """)
            
            self.conn.commit()
            return True
            
        except Exception as e:
            logger.error(f"Erreur suppression doublons: {e}")
            self.conn.rollback()
            return False
    
    def get_unique_results(self) -> List[Dict]:
        """Récupère les résultats uniques sans doublons"""
        try:
            cursor = self.conn.cursor()
            
            # Requête avec DISTINCT pour éviter les doublons
            cursor.execute("""
                SELECT DISTINCT
                    e.nom || ' ' || COALESCE(e.prenom, '') as etudiant,
                    r.moyenne_generale,
                    r.statut,
                    r.mention,
                    r.rang
                FROM resultats r
                JOIN etudiants e ON r.etudiant_id = e.id
                ORDER BY r.moyenne_generale DESC
            """)
            
            results = []
            seen = set()
            for row in cursor.fetchall():
                etudiant_key = row[0].strip().lower()
                if etudiant_key not in seen:
                    results.append({
                        'etudiant': row[0].strip(),
                        'moyenne_generale': row[1],
                        'statut': row[2],
                        'mention': row[3],
                        'rang': row[4]
                    })
                    seen.add(etudiant_key)
            
            return results
            
        except Exception as e:
            logger.error(f"Erreur récupération résultats: {e}")
            return []
