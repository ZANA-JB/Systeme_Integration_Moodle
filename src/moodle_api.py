"""
Module d'extraction des notes via les Web Services Moodle
"""
import requests
import pandas as pd
import logging
from typing import Dict, List, Optional
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MoodleAPI:
    """Classe pour interagir avec l'API Moodle via Web Services"""
    
    def __init__(self, base_url: str, token: str):
        """
        Initialise la connexion à l'API Moodle
        
        Args:
            base_url: URL de base de Moodle (ex: https://moodle.example.com)
            token: Token d'authentification des Web Services
        """
        self.base_url = base_url.rstrip('/')
        self.token = token
        self.api_url = f"{self.base_url}/webservice/rest/server.php"
        
    def _call_api(self, function: str, params: Dict = None) -> Dict:
        """
        Effectue un appel à l'API Moodle
        
        Args:
            function: Nom de la fonction Moodle à appeler
            params: Paramètres de la fonction
            
        Returns:
            Réponse JSON de l'API
        """
        if params is None:
            params = {}
            
        data = {
            'wstoken': self.token,
            'wsfunction': function,
            'moodlewsrestformat': 'json',
            **params
        }
        
        try:
            response = requests.post(self.api_url, data=data, timeout=30)
            response.raise_for_status()
            result = response.json()
            
            # Vérifier les erreurs Moodle
            if isinstance(result, dict) and 'exception' in result:
                logger.error(f"Erreur Moodle API: {result.get('message', 'Erreur inconnue')}")
                return None
                
            return result
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Erreur de connexion à l'API Moodle: {e}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"Erreur de décodage JSON: {e}")
            return None
    
    def test_connection(self) -> bool:
        """
        Teste la connexion à l'API Moodle
        
        Returns:
            True si la connexion est réussie, False sinon
        """
        result = self._call_api('core_webservice_get_site_info')
        
        if result:
            logger.info(f"✓ Connexion réussie à Moodle: {result.get('sitename', 'Site Moodle')}")
            logger.info(f"  Version: {result.get('release', 'N/A')}")
            return True
        else:
            logger.error("✗ Échec de connexion à l'API Moodle")
            return False
    
    def get_courses(self) -> List[Dict]:
        """
        Récupère la liste des cours
        
        Returns:
            Liste des cours avec leurs informations
        """
        result = self._call_api('core_course_get_courses')
        
        if result:
            logger.info(f"✓ {len(result)} cours récupérés")
            return result
        return []
    
    def get_course_users(self, course_id: int) -> List[Dict]:
        """
        Récupère les utilisateurs inscrits dans un cours
        
        Args:
            course_id: ID du cours
            
        Returns:
            Liste des utilisateurs
        """
        result = self._call_api(
            'core_enrol_get_enrolled_users',
            {'courseid': course_id}
        )
        
        if result:
            logger.info(f"✓ {len(result)} utilisateurs trouvés dans le cours {course_id}")
            return result
        return []
    
    def get_cohorts(self) -> List[Dict]:
        """
        Récupère la liste des cohortes
        
        Returns:
            Liste des cohortes disponibles
        """
        result = self._call_api('core_cohort_get_cohorts')
        
        if result:
            logger.info(f"✓ {len(result)} cohortes récupérées")
            return result
        return []
    
    def get_cohort_members(self, cohort_id: int) -> List[int]:
        """
        Récupère les membres d'une cohorte
        
        Args:
            cohort_id: ID de la cohorte
            
        Returns:
            Liste des IDs d'utilisateurs
        """
        result = self._call_api(
            'core_cohort_get_cohort_members',
            {'cohortids[0]': cohort_id}
        )
        
        if result:
            members = []
            for item in result:
                if 'userids' in item:
                    members.extend(item['userids'])
            logger.info(f"✓ {len(members)} membres dans la cohorte {cohort_id}")
            return members
        return []
    
    def get_course_grades(self, course_id: int, cohort_filter: str = None) -> pd.DataFrame:
        """
        Récupère les notes d'un cours (compatible Moodle 5.0)
        
        Args:
            course_id: ID du cours/UE
            cohort_filter: Nom de cohorte pour filtrer (optionnel)
            
        Returns:
            DataFrame avec les notes (colonnes: etudiant, matiere, note, coefficient, cohort)
        """
        # Récupérer les utilisateurs inscrits
        users = self.get_course_users(course_id)
        user_dict = {u['id']: {
            'fullname': f"{u.get('firstname', '')} {u.get('lastname', '')}",
            'email': u.get('email', ''),
            'cohorts': []
        } for u in users}
        
        # Si filtre cohorte, récupérer les membres
        cohort_user_ids = None
        if cohort_filter:
            cohorts = self.get_cohorts()
            matching_cohorts = [c for c in cohorts if cohort_filter.lower() in c.get('name', '').lower()]
            if matching_cohorts:
                cohort_user_ids = []
                for cohort in matching_cohorts:
                    members = self.get_cohort_members(cohort['id'])
                    cohort_user_ids.extend(members)
                logger.info(f"✓ Filtre cohorte: {len(cohort_user_ids)} étudiants")
        
        # Essayer d'abord gradereport_user_get_grade_items (Moodle 5.0)
        notes_list = []
        
        for user_id in user_dict.keys():
            # Appliquer le filtre cohorte si nécessaire
            if cohort_user_ids is not None and user_id not in cohort_user_ids:
                continue
            
            grade_items = self._call_api(
                'gradereport_user_get_grade_items',
                {
                    'courseid': course_id,
                    'userid': user_id
                }
            )
            
            if grade_items and 'usergrades' in grade_items:
                user_name = user_dict[user_id]['fullname']
                
                for grade_item in grade_items['usergrades']:
                    if 'gradeitems' in grade_item:
                        for item in grade_item['gradeitems']:
                            item_name = item.get('itemname', 'Sans nom')
                            grade_raw = item.get('graderaw')
                            grade_max = item.get('grademax', 100)
                            weight = item.get('weightraw', 1.0)
                            
                            if grade_raw is not None and grade_max > 0:
                                # Normaliser sur 20
                                note_sur_20 = (float(grade_raw) / float(grade_max)) * 20
                                
                                notes_list.append({
                                    'etudiant': user_name,
                                    'matiere': item_name,
                                    'note': round(note_sur_20, 2),
                                    'coefficient': float(weight) if weight else 1.0,
                                    'cohort': cohort_filter if cohort_filter else 'Tous'
                                })
        
        # Si méthode Moodle 5.0 échoue, essayer core_grades_get_grades (ancienne méthode)
        if not notes_list:
            logger.info("Tentative avec core_grades_get_grades...")
            grade_items = self._call_api(
                'core_grades_get_grades',
                {'courseid': course_id}
            )
            
            if grade_items and isinstance(grade_items, dict) and 'usergrades' in grade_items:
                for user_grade in grade_items['usergrades']:
                    user_id = user_grade.get('userid')
                    
                    # Appliquer le filtre cohorte
                    if cohort_user_ids is not None and user_id not in cohort_user_ids:
                        continue
                    
                    user_name = user_dict.get(user_id, {}).get('fullname', f"User {user_id}")
                    
                    if 'gradeitems' in user_grade:
                        for item in user_grade['gradeitems']:
                            if item.get('gradetype') == 1:  # Type "valeur"
                                note_raw = item.get('graderaw')
                                note_max = item.get('grademax', 20)
                                item_name = item.get('itemname', 'Sans nom')
                                
                                if note_raw is not None:
                                    note_sur_20 = (float(note_raw) / float(note_max)) * 20
                                    
                                    notes_list.append({
                                        'etudiant': user_name,
                                        'matiere': item_name,
                                        'note': round(note_sur_20, 2),
                                        'coefficient': 1.0,
                                        'cohort': cohort_filter if cohort_filter else 'Tous'
                                    })
        
        df = pd.DataFrame(notes_list)
        
        if not df.empty:
            logger.info(f"✓ {len(df)} notes extraites du cours {course_id}")
        else:
            logger.warning(f"Aucune note trouvée pour le cours {course_id}")
        
        return df
    
    def get_all_grades(self, course_ids: List[int] = None, cohort_filter: str = None) -> pd.DataFrame:
        """
        Récupère les notes de plusieurs cours/UE avec support des cohortes
        
        Args:
            course_ids: Liste des IDs de cours (None = tous les cours)
            cohort_filter: Nom de cohorte pour filtrer (optionnel)
            
        Returns:
            DataFrame consolidé avec toutes les notes
        """
        if course_ids is None:
            courses = self.get_courses()
            course_ids = [c['id'] for c in courses]
        
        all_grades = []
        
        for course_id in course_ids:
            logger.info(f"Extraction des notes du cours/UE {course_id}...")
            df_course = self.get_course_grades(course_id, cohort_filter)
            
            if not df_course.empty:
                # Ajouter l'ID du cours pour référence
                df_course['cours_id'] = course_id
                all_grades.append(df_course)
        
        if all_grades:
            df_final = pd.concat(all_grades, ignore_index=True)
            logger.info(f"✓ Total: {len(df_final)} notes extraites de {len(course_ids)} cours/UE")
            return df_final
        else:
            logger.warning("Aucune note extraite")
            return pd.DataFrame()
    
    def export_to_csv(self, df: pd.DataFrame, output_path: str) -> bool:
        """
        Exporte les notes dans un fichier CSV (UTF-8 avec BOM)
        
        Args:
            df: DataFrame des notes
            output_path: Chemin du fichier de sortie
            
        Returns:
            True si l'export est réussi
        """
        try:
            df.to_csv(output_path, index=False, encoding='utf-8-sig')
            logger.info(f"✓ Notes exportées vers: {output_path}")
            return True
        except Exception as e:
            logger.error(f"Erreur lors de l'export CSV: {e}")
            return False
    
    def export_to_excel(self, df: pd.DataFrame, output_path: str) -> bool:
        """
        Exporte les notes dans un fichier Excel avec statistiques
        
        Args:
            df: DataFrame des notes
            output_path: Chemin du fichier de sortie
            
        Returns:
            True si l'export est réussi
        """
        try:
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                # Feuille principale avec notes
                df.to_excel(writer, index=False, sheet_name='Notes')
                
                # Feuille statistiques par matière
                if 'matiere' in df.columns and 'note' in df.columns:
                    stats = df.groupby('matiere')['note'].agg([
                        ('Moyenne', 'mean'),
                        ('Médiane', 'median'),
                        ('Min', 'min'),
                        ('Max', 'max'),
                        ('Écart-type', 'std'),
                        ('Nombre', 'count')
                    ]).round(2)
                    stats.to_excel(writer, sheet_name='Statistiques par UE')
                
                # Statistiques par cohorte si disponible
                if 'cohort' in df.columns:
                    cohort_stats = df.groupby('cohort')['note'].agg([
                        ('Moyenne', 'mean'),
                        ('Médiane', 'median'),
                        ('Nombre étudiants', lambda x: df[df['cohort'] == x.name]['etudiant'].nunique())
                    ]).round(2)
                    cohort_stats.to_excel(writer, sheet_name='Statistiques par Cohorte')
            
            logger.info(f"✓ Notes exportées vers Excel: {output_path}")
            return True
        except Exception as e:
            logger.error(f"Erreur lors de l'export Excel: {e}")
            return False


def main():
    """Fonction de test de l'API Moodle"""
    import sys
    
    print("\n=== Test de l'API Moodle ===\n")
    
    # Configuration (à adapter)
    if len(sys.argv) >= 3:
        base_url = sys.argv[1]
        token = sys.argv[2]
    else:
        print("Usage: python moodle_api.py <url_moodle> <token>")
        print("\nExemple:")
        print("  python moodle_api.py https://moodle.example.com votre_token_ici")
        sys.exit(1)
    
    # Créer l'instance API
    api = MoodleAPI(base_url, token)
    
    # Tester la connexion
    if not api.test_connection():
        print("✗ Impossible de se connecter à Moodle")
        sys.exit(1)
    
    # Récupérer les cours
    print("\nRécupération des cours...")
    courses = api.get_courses()
    
    if courses:
        print(f"\n{len(courses)} cours disponibles:")
        for course in courses[:10]:  # Afficher les 10 premiers
            print(f"  - [{course['id']}] {course.get('fullname', 'Sans nom')}")
        
        # Extraire les notes du premier cours
        if len(courses) > 0:
            first_course_id = courses[0]['id']
            print(f"\nExtraction des notes du cours {first_course_id}...")
            df_grades = api.get_course_grades(first_course_id)
            
            if not df_grades.empty:
                print(f"\n{len(df_grades)} notes extraites:")
                print(df_grades.head(10))
                
                # Exporter
                output_file = "data/notes_moodle_api.csv"
                api.export_to_csv(df_grades, output_file)
            else:
                print("Aucune note trouvée")
    else:
        print("Aucun cours trouvé")


if __name__ == "__main__":
    main()
