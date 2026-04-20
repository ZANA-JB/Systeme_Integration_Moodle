"""
Script de lancement du système de gestion des notes Moodle
"""
import os
import sys
import subprocess
from pathlib import Path


def create_directories():
    """Crée les dossiers nécessaires"""
    directories = [
        "data",
        "data/temp",
        "output",
        "output/bulletins",
        "logs"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Dossier créé/vérifié: {directory}")


def check_dependencies():
    """Vérifie les dépendances"""
    try:
        import streamlit
        import pandas
        import plotly
        import reportlab
        print("✓ Toutes les dépendances sont installées")
        return True
    except ImportError as e:
        print(f"❌ Dépendance manquante: {e}")
        print("Installation des dépendances...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        return True


def initialize_database():
    """Initialise la base de données"""
    try:
        # Ajouter le dossier src au path si nécessaire
        script_dir = Path(__file__).parent
        if script_dir.name == "src":
            sys.path.insert(0, str(script_dir))
        else:
            sys.path.insert(0, str(script_dir / "src"))
        
        from auth import AuthManager
        from database import ResultsDatabase
        
        print("\n=== Initialisation de la base de données ===")
        
        # Créer la base avec les utilisateurs par défaut
        auth = AuthManager()
        print("✓ Système d'authentification initialisé")
        
        db = ResultsDatabase()
        db.close()
        print("✓ Base de données initialisée")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur initialisation DB: {str(e)}")
        return False


def display_info():
    """Affiche les informations de connexion"""
    print("\n" + "="*60)
    print("🎓 SYSTÈME DE GESTION DES NOTES MOODLE")
    print("="*60)
    print("\n📋 Comptes de test disponibles:\n")
    
    print("👨‍💼 ADMINISTRATEUR:")
    print("   Username: admin")
    print("   Password: admin123")
    print("   Droits: Tous les accès\n")
    
    print("👨‍🏫 ENSEIGNANT:")
    print("   Username: prof1")
    print("   Password: prof123")
    print("   Droits: Consultation des résultats\n")
    
    print("🎓 ÉTUDIANT:")
    print("   Username: etudiant1")
    print("   Password: etud123")
    print("   Droits: Consultation de ses résultats\n")
    
    print("="*60)
    print("📊 L'application va s'ouvrir dans votre navigateur...")
    print("   URL: http://localhost:8501")
    print("="*60 + "\n")


def run_streamlit():
    """Lance l'application Streamlit"""
    # Déterminer le chemin du fichier main.py
    script_dir = Path(__file__).parent
    
    # Si run.py est dans src/, main.py est dans le même dossier
    if script_dir.name == "src":
        main_file = script_dir / "main.py"
    else:
        # Sinon, main.py est dans src/
        main_file = script_dir / "src" / "main.py"
    
    if not main_file.exists():
        print(f"❌ Fichier principal non trouvé: {main_file}")
        return False
    
    try:
        subprocess.run([
            "streamlit", 
            "run", 
            str(main_file),
            "--server.port=8501",
            "--server.headless=true"
        ])
        return True
    except KeyboardInterrupt:
        print("\n\n✓ Application arrêtée par l'utilisateur")
        return True
    except Exception as e:
        print(f"❌ Erreur lors du lancement: {str(e)}")
        return False


def main():
    """Point d'entrée principal"""
    print("\n🚀 Démarrage du système de gestion des notes...\n")
    
    # 1. Créer les dossiers
    print("📁 Création des dossiers...")
    create_directories()
    
    # 2. Vérifier les dépendances
    print("\n📦 Vérification des dépendances...")
    if not check_dependencies():
        print("❌ Erreur lors de la vérification des dépendances")
        return
    
    # 3. Initialiser la base de données
    if not initialize_database():
        print("❌ Erreur lors de l'initialisation de la base de données")
        return
    
    # 4. Afficher les infos
    display_info()
    
    # 5. Lancer l'application
    print("🎯 Lancement de l'application Streamlit...\n")
    run_streamlit()


if __name__ == "__main__":
    main()