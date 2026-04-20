# Configuration de l'API Moodle
# 
# IMPORTANT: Ne pas commiter ce fichier avec des vraies valeurs
# Dupliquer en moodle_config.py et y mettre vos vraies valeurs

MOODLE_CONFIG = {
    # URL de votre instance Moodle
    'url': 'https://votre-moodle.example.com',
    
    # Token d'authentification Web Services
    # Pour obtenir un token:
    # 1. Aller dans Administration du site > Plugins > Services web > Gérer les jetons
    # 2. Créer un nouveau token pour votre utilisateur
    'token': 'votre_token_ici_1234567890abcdef',
    
    # IDs des cours à extraire (optionnel, None = tous les cours)
    # Exemple: [123, 456, 789]
    'course_ids': None,
    
    # Répertoire de sauvegarde des exports
    'export_dir': 'data/exports_api'
}

# Instructions pour activer les Web Services sur Moodle:
#
# 1. Activer les Web Services:
#    Administration du site > Fonctions avancées > Cocher "Activer les web services"
#
# 2. Activer le protocole REST:
#    Administration du site > Plugins > Web services > Gérer les protocoles
#    Activer "REST protocol"
#
# 3. Créer un rôle avec permissions:
#    - moodle/webservice:createtoken
#    - moodle/course:view
#    - moodle/grade:view
#    - moodle/user:viewalldetails
#
# 4. Créer un service externe:
#    Administration du site > Plugins > Web services > Services externes
#    Ajouter les fonctions:
#    - core_webservice_get_site_info
#    - core_course_get_courses
#    - core_enrol_get_enrolled_users
#    - core_grades_get_grades
#
# 5. Générer un token pour un utilisateur ayant le bon rôle
