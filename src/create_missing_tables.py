"""
Script pour créer les tables manquantes : bulletins_consolides et indicateurs_performance
"""
import sqlite3
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_missing_tables():
    """Crée les tables bulletins_consolides et indicateurs_performance"""
    
    db_path = "data/resultats.db"
    
    if not os.path.exists(db_path):
        logger.error(f"❌ Base de données introuvable: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # ==========================================
        # TABLE BULLETINS CONSOLIDÉS
        # ==========================================
        logger.info("Création de la table 'bulletins_consolides'...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bulletins_consolides (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                etudiant_id INTEGER NOT NULL,
                cohorte_id INTEGER,
                session TEXT NOT NULL,
                annee_universitaire TEXT,
                
                -- Moyennes
                moyenne_generale REAL,
                moyenne_session REAL,
                
                -- Statistiques
                nombre_ues INTEGER DEFAULT 0,
                total_ue INTEGER DEFAULT 0,
                ue_validees INTEGER DEFAULT 0,
                ue_echouees INTEGER DEFAULT 0,
                total_credits REAL DEFAULT 0,
                credits_obtenus REAL DEFAULT 0,
                
                -- Classement
                rang INTEGER,
                total_etudiants INTEGER,
                
                -- Mentions et décisions
                mention TEXT,
                decision TEXT,
                observation TEXT,
                statut TEXT,
                
                -- Traçabilité
                date_generation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                genere_par INTEGER,
                derniere_modification TIMESTAMP,
                
                -- Métadonnées
                metadata TEXT,
                
                FOREIGN KEY (etudiant_id) REFERENCES etudiants (id) ON DELETE CASCADE,
                FOREIGN KEY (cohorte_id) REFERENCES cohortes (id),
                FOREIGN KEY (genere_par) REFERENCES utilisateurs (id),
                UNIQUE(etudiant_id, session, annee_universitaire)
            )
        ''')
        logger.info("✅ Table 'bulletins_consolides' créée")
        
        # ==========================================
        # TABLE INDICATEURS DE PERFORMANCE
        # ==========================================
        logger.info("Création de la table 'indicateurs_performance'...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS indicateurs_performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                
                -- Portée de l'indicateur
                type_indicateur TEXT NOT NULL CHECK(type_indicateur IN ('global', 'cohorte', 'ue', 'etudiant', 'enseignant')),
                reference_id INTEGER,
                session TEXT,
                annee_universitaire TEXT,
                
                -- Indicateurs généraux
                nombre_etudiants INTEGER DEFAULT 0,
                nombre_evaluations INTEGER DEFAULT 0,
                
                -- Moyennes
                moyenne_generale REAL,
                moyenne_min REAL,
                moyenne_max REAL,
                ecart_type REAL,
                mediane REAL,
                
                -- Taux de réussite
                taux_reussite REAL,
                taux_echec REAL,
                nombre_reussites INTEGER DEFAULT 0,
                nombre_echecs INTEGER DEFAULT 0,
                
                -- Distributions
                nb_mentions_excellent INTEGER DEFAULT 0,
                nb_mentions_tres_bien INTEGER DEFAULT 0,
                nb_mentions_bien INTEGER DEFAULT 0,
                nb_mentions_assez_bien INTEGER DEFAULT 0,
                nb_mentions_passable INTEGER DEFAULT 0,
                nb_mentions_insuffisant INTEGER DEFAULT 0,
                
                -- Quartiles
                quartile_1 REAL,
                quartile_2 REAL,
                quartile_3 REAL,
                
                -- Indicateurs spécifiques UE
                ue_code TEXT,
                ue_nom TEXT,
                coefficient REAL,
                enseignant_id INTEGER,
                
                -- Indicateurs spécifiques étudiant
                etudiant_id INTEGER,
                rang INTEGER,
                total_credits REAL,
                credits_obtenus REAL,
                progression REAL,
                
                -- Comparaisons
                comparaison_session_precedente REAL,
                tendance TEXT,
                
                -- Traçabilité
                date_calcul TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                calcule_par INTEGER,
                
                -- Métadonnées
                metadata TEXT,
                
                FOREIGN KEY (enseignant_id) REFERENCES utilisateurs (id),
                FOREIGN KEY (etudiant_id) REFERENCES etudiants (id) ON DELETE CASCADE,
                FOREIGN KEY (calcule_par) REFERENCES utilisateurs (id)
            )
        ''')
        logger.info("✅ Table 'indicateurs_performance' créée")
        
        # ==========================================
        # INDEXES POUR PERFORMANCE
        # ==========================================
        logger.info("Création des indexes...")
        
        # Indexes pour bulletins_consolides
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_bulletins_etudiant ON bulletins_consolides(etudiant_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_bulletins_session ON bulletins_consolides(session)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_bulletins_cohorte ON bulletins_consolides(cohorte_id)')
        
        # Indexes pour indicateurs_performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_indicateurs_type ON indicateurs_performance(type_indicateur)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_indicateurs_reference ON indicateurs_performance(reference_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_indicateurs_session ON indicateurs_performance(session)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_indicateurs_etudiant ON indicateurs_performance(etudiant_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_indicateurs_enseignant ON indicateurs_performance(enseignant_id)')
        
        logger.info("✅ Indexes créés")
        
        # ==========================================
        # VÉRIFICATION
        # ==========================================
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tables = cursor.fetchall()
        
        conn.commit()
        conn.close()
        
        logger.info("\n" + "="*60)
        logger.info("✅ TABLES CRÉÉES AVEC SUCCÈS")
        logger.info("="*60)
        logger.info("\nTables disponibles dans la base de données:")
        for table in tables:
            logger.info(f"  ✓ {table[0]}")
        
        return True
        
    except sqlite3.Error as e:
        logger.error(f"❌ Erreur lors de la création des tables: {str(e)}")
        return False

if __name__ == "__main__":
    print("\n" + "="*60)
    print("CRÉATION DES TABLES MANQUANTES")
    print("="*60 + "\n")
    
    success = create_missing_tables()
    
    if success:
        print("\n✅ Tables créées avec succès!")
        print("\nTables créées:")
        print("  1. bulletins_consolides - Pour la génération de bulletins")
        print("  2. indicateurs_performance - Pour le calcul des indicateurs")
        print("\nVous pouvez maintenant utiliser ces fonctionnalités.")
    else:
        print("\n❌ Erreur lors de la création des tables")
        print("Vérifiez que la base de données existe dans data/resultats.db")
