"""
Module de mise à jour automatique des notes depuis Moodle
Compatible Moodle 5.0
"""
import schedule
import time
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List
import pandas as pd
from moodle_api import MoodleAPI
from compute import PerformanceCalculator
from database import ResultsDatabase

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AutoUpdateManager:
    """Gestionnaire de mise à jour automatique des notes"""
    
    def __init__(self, db_path: str = "data/resultats.db"):
        """
        Initialise le gestionnaire de mise à jour
        
        Args:
            db_path: Chemin vers la base de données
        """
        self.db = ResultsDatabase(db_path)
        self.moodle_api = None
        self.config = {}
        self.last_update = None
        self.update_history = []
    
    def configure_moodle(self, url: str, token: str, course_ids: List[int] = None, 
                        cohort_filter: str = None):
        """
        Configure la connexion à Moodle
        
        Args:
            url: URL de l'instance Moodle
            token: Token d'authentification
            course_ids: Liste des IDs de cours à synchroniser
            cohort_filter: Filtre de cohorte (optionnel)
        """
        try:
            self.moodle_api = MoodleAPI(url, token)
            
            # Tester la connexion
            if not self.moodle_api.test_connection():
                logger.error("Échec de connexion à Moodle")
                return False
            
            self.config = {
                'url': url,
                'token': token,
                'course_ids': course_ids,
                'cohort_filter': cohort_filter
            }
            
            logger.info("✓ Configuration Moodle réussie")
            return True
            
        except Exception as e:
            logger.error(f"Erreur configuration Moodle: {str(e)}")
            return False
    
    def fetch_and_update(self, user_id: Optional[int] = None) -> Dict:
        """
        Récupère les notes depuis Moodle et met à jour la base de données
        
        Args:
            user_id: ID de l'utilisateur effectuant la mise à jour
            
        Returns:
            Dictionnaire avec le statut et les statistiques
        """
        if not self.moodle_api:
            return {
                'success': False,
                'error': 'API Moodle non configurée'
            }
        
        try:
            start_time = datetime.now()
            logger.info("🔄 Début de la mise à jour automatique...")
            
            # Extraire les notes depuis Moodle
            course_ids = self.config.get('course_ids')
            cohort_filter = self.config.get('cohort_filter')
            
            df_grades = self.moodle_api.get_all_grades(course_ids, cohort_filter)
            
            if df_grades.empty:
                return {
                    'success': False,
                    'error': 'Aucune note extraite de Moodle'
                }
            
            # Calculer les moyennes et indicateurs
            coefficients = {}
            for matiere in df_grades['matiere'].unique():
                coef = df_grades[df_grades['matiere'] == matiere]['coefficient'].iloc[0]
                coefficients[matiere] = coef
            
            calculator = PerformanceCalculator(coefficients)
            moyennes = calculator.calculate_weighted_average(df_grades)
            indicators = calculator.calculate_performance_indicators(df_grades)
            
            # Sauvegarder dans la base de données
            self.db.consolidate_notes(df_grades, user_id)
            self.db.save_results(moyennes)
            self.db.save_indicators(indicators)
            
            # Mettre à jour l'historique
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            update_info = {
                'timestamp': end_time,
                'notes_count': len(df_grades),
                'students_count': len(moyennes),
                'courses_count': len(course_ids) if course_ids else 'Tous',
                'duration': duration,
                'success': True
            }
            
            self.update_history.append(update_info)
            self.last_update = end_time
            
            logger.info(f"✅ Mise à jour réussie: {len(df_grades)} notes, {len(moyennes)} étudiants")
            logger.info(f"⏱ Durée: {duration:.2f}s")
            
            return {
                'success': True,
                **update_info
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la mise à jour: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def schedule_updates(self, interval_minutes: int = 60):
        """
        Programme des mises à jour automatiques
        
        Args:
            interval_minutes: Intervalle entre les mises à jour (en minutes)
        """
        schedule.every(interval_minutes).minutes.do(self.fetch_and_update)
        logger.info(f"✓ Mises à jour programmées toutes les {interval_minutes} minutes")
    
    def run_scheduler(self):
        """
        Lance le scheduler (boucle infinie)
        À utiliser dans un thread séparé
        """
        logger.info("🚀 Démarrage du scheduler de mises à jour automatiques")
        
        while True:
            try:
                schedule.run_pending()
                time.sleep(60)  # Vérifier toutes les minutes
            except Exception as e:
                logger.error(f"Erreur dans le scheduler: {str(e)}")
                time.sleep(60)
    
    def get_update_history(self, limit: int = 10) -> List[Dict]:
        """
        Récupère l'historique des mises à jour
        
        Args:
            limit: Nombre maximum d'entrées à retourner
            
        Returns:
            Liste des mises à jour récentes
        """
        return self.update_history[-limit:]
    
    def get_last_update_time(self) -> Optional[datetime]:
        """
        Retourne la date de la dernière mise à jour
        
        Returns:
            Datetime de la dernière mise à jour ou None
        """
        return self.last_update
    
    def export_update_log(self, output_path: str = "data/update_log.csv"):
        """
        Exporte l'historique des mises à jour en CSV
        
        Args:
            output_path: Chemin du fichier de sortie
        """
        try:
            if not self.update_history:
                logger.warning("Aucune mise à jour dans l'historique")
                return False
            
            df = pd.DataFrame(self.update_history)
            df.to_csv(output_path, index=False, encoding='utf-8-sig')
            logger.info(f"✓ Log des mises à jour exporté: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Erreur export log: {str(e)}")
            return False


def main():
    """Fonction de test du module de mise à jour automatique"""
    import sys
    
    print("\n=== Test du Module de Mise à Jour Automatique ===\n")
    
    if len(sys.argv) < 3:
        print("Usage: python auto_update.py <url_moodle> <token> [course_ids]")
        print("\nExemple:")
        print("  python auto_update.py https://moodle.example.com votre_token 123,456")
        sys.exit(1)
    
    url = sys.argv[1]
    token = sys.argv[2]
    course_ids = None
    
    if len(sys.argv) >= 4:
        course_ids = [int(x.strip()) for x in sys.argv[3].split(',')]
    
    # Créer le gestionnaire
    manager = AutoUpdateManager()
    
    # Configurer Moodle
    if not manager.configure_moodle(url, token, course_ids):
        print("❌ Échec de configuration")
        sys.exit(1)
    
    # Effectuer une mise à jour manuelle
    print("\n🔄 Test de mise à jour manuelle...")
    result = manager.fetch_and_update()
    
    if result['success']:
        print(f"\n✅ Mise à jour réussie!")
        print(f"   - Notes: {result['notes_count']}")
        print(f"   - Étudiants: {result['students_count']}")
        print(f"   - Durée: {result['duration']:.2f}s")
        
        # Exporter le log
        manager.export_update_log()
    else:
        print(f"\n❌ Échec: {result.get('error', 'Erreur inconnue')}")
    
    print("\n💡 Pour programmer des mises à jour automatiques:")
    print("   manager.schedule_updates(interval_minutes=60)")
    print("   manager.run_scheduler()")


if __name__ == "__main__":
    main()
