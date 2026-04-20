"""
Script d'initialisation des données de production
Importe les données depuis un fichier CSV/Excel dans la base de données SQLite
"""
import sys
from pathlib import Path
import pandas as pd
import hashlib

# Ajouter le dossier src au path
sys.path.insert(0, str(Path(__file__).parent))

from database import ResultsDatabase
from extract import MoodleExtractor
from compute import PerformanceCalculator


def hash_password(password: str) -> str:
    """Hash un mot de passe avec SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()


def create_default_users(db: ResultsDatabase):
    """Crée les utilisateurs par défaut"""
    print("\n=== Création des utilisateurs par défaut ===")
    
    users = [
        {
            'username': 'admin',
            'password': 'admin123',
            'nom': 'Administrateur',
            'prenom': 'Super',
            'email': 'admin@moodle.local',
            'role': 'admin'
        },
        {
            'username': 'prof1',
            'password': 'prof123',
            'nom': 'Professeur',
            'prenom': 'Jean',
            'email': 'prof1@moodle.local',
            'role': 'enseignant'
        },
        {
            'username': 'enseignant',
            'password': 'prof123',
            'nom': 'Enseignant',
            'prenom': 'Marie',
            'email': 'enseignant@moodle.local',
            'role': 'enseignant'
        },
        {
            'username': 'etudiant1',
            'password': 'etud123',
            'nom': 'Étudiant',
            'prenom': 'Test',
            'email': 'etudiant1@moodle.local',
            'role': 'etudiant'
        }
    ]
    
    for user_data in users:
        password_hash = hash_password(user_data['password'])
        success = db.add_user(
            username=user_data['username'],
            password_hash=password_hash,
            nom=user_data['nom'],
            prenom=user_data['prenom'],
            email=user_data['email'],
            role=user_data['role']
        )
        if success:
            print(f"✓ Utilisateur créé: {user_data['username']} ({user_data['role']})")
        else:
            print(f"⚠ Utilisateur existe déjà: {user_data['username']}")


def import_data_from_file(db: ResultsDatabase, file_path: str, user_id: int = None):
    """Importe les données depuis un fichier CSV/Excel"""
    print(f"\n=== Import des données depuis {file_path} ===")
    
    try:
        # Extraire les notes
        extractor = MoodleExtractor(file_path)
        df = extractor.extract_notes()
        
        if df is None or len(df) == 0:
            print("❌ Le fichier est vide ou invalide")
            return False
        
        df_clean = extractor.clean_data(df)
        
        if df_clean is None or len(df_clean) == 0:
            print("❌ Aucune donnée valide après nettoyage")
            return False
        
        # Ajouter la colonne matière si manquante
        if 'matiere' not in df_clean.columns:
            df_clean['matiere'] = Path(file_path).stem
        
        # Ajouter les coefficients par défaut
        if 'coefficient' not in df_clean.columns:
            df_clean['coefficient'] = 1.0
        
        print(f"✓ {len(df_clean)} notes extraites du fichier")
        
        # Consolider dans la base de données
        success = db.consolidate_notes(df_clean, user_id)
        
        if not success:
            print("❌ Erreur lors de la consolidation des notes")
            return False
        
        print("✓ Notes consolidées dans la base de données")
        
        # Calculer les moyennes
        coefficients = {matiere: coef for matiere, coef in 
                       zip(df_clean['matiere'].unique(), df_clean['coefficient'].unique())}
        
        calculator = PerformanceCalculator(coefficients)
        moyennes = calculator.calculate_weighted_average(df_clean)
        
        if moyennes is None or len(moyennes) == 0:
            print("⚠ Impossible de calculer les moyennes")
            return False
        
        # Sauvegarder les résultats
        success = db.save_results(moyennes)
        if not success:
            print("❌ Erreur lors de la sauvegarde des résultats")
            return False
        
        print(f"✓ Résultats de {len(moyennes)} étudiants sauvegardés")
        
        # Calculer et sauvegarder les indicateurs
        indicators = calculator.calculate_performance_indicators(df_clean)
        success = db.save_indicators(indicators)
        
        if success:
            print("✓ Indicateurs globaux sauvegardés")
        
        # Logger l'import
        db.log_import(file_path, len(df_clean), "SUCCESS", user_id)
        
        print("\n✅ Import terminé avec succès!")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de l'import: {str(e)}")
        import traceback
        traceback.print_exc()
        db.log_import(file_path, 0, "ERROR", user_id)
        return False


def main():
    """Fonction principale"""
    print("=" * 60)
    print("   INITIALISATION DES DONNÉES DE PRODUCTION")
    print("=" * 60)
    
    # Initialiser la base de données
    db_path = Path(__file__).parent.parent / "data" / "resultats.db"
    print(f"\n📁 Base de données: {db_path}")
    
    db = ResultsDatabase(str(db_path))
    
    # Créer les utilisateurs par défaut
    create_default_users(db)
    
    # Rechercher un fichier de données à importer
    data_dir = Path(__file__).parent.parent / "data"
    
    if not data_dir.exists():
        print(f"\n⚠️ Le dossier {data_dir} n'existe pas")
        print("Création du dossier...")
        data_dir.mkdir(parents=True, exist_ok=True)
    
    # Chercher des fichiers CSV ou Excel
    data_files = list(data_dir.glob("*.csv")) + list(data_dir.glob("*.xlsx")) + list(data_dir.glob("*.xls"))
    
    if not data_files:
        print(f"\n⚠️ Aucun fichier de données trouvé dans {data_dir}")
        print("💡 Placez un fichier CSV ou Excel dans le dossier data/ pour l'importer")
    else:
        print(f"\n📊 Fichiers de données trouvés:")
        for i, f in enumerate(data_files, 1):
            print(f"   {i}. {f.name}")
        
        # Importer le premier fichier trouvé (ou celui qui contient "exam")
        exam_file = next((f for f in data_files if "exam" in f.name.lower()), None)
        file_to_import = exam_file if exam_file else data_files[0]
        
        print(f"\n📥 Import du fichier: {file_to_import.name}")
        
        # Récupérer l'ID de l'admin pour logger l'import
        admin_user = db.get_user_by_username('admin')
        admin_id = admin_user['id'] if admin_user else None
        
        import_data_from_file(db, str(file_to_import), admin_id)
    
    # Afficher un résumé
    print("\n" + "=" * 60)
    print("   RÉSUMÉ DE LA BASE DE DONNÉES")
    print("=" * 60)
    
    # Statistiques
    stats = db.get_stats_dashboard('admin', 1)
    print(f"\n📊 Statistiques:")
    for key, value in stats.items():
        print(f"   - {key}: {value}")
    
    # Lister les utilisateurs
    print("\n👥 Utilisateurs créés:")
    for role in ['admin', 'enseignant', 'etudiant']:
        users = db.list_users_by_role(role)
        for user in users:
            print(f"   - {user['username']} ({role}): {user['nom']} {user['prenom'] or ''}")
    
    print("\n" + "=" * 60)
    print("✅ Initialisation terminée!")
    print("💡 Vous pouvez maintenant démarrer l'application en mode production")
    print("   Définissez PRODUCTION_MODE=true dans votre environnement")
    print("=" * 60)
    
    db.close()


if __name__ == "__main__":
    main()
