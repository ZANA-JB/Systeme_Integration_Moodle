# -*- coding: utf-8 -*-
"""
Point d'entree principal avec systeme d'authentification
"""
import streamlit as st
import sys
from pathlib import Path

# Ajouter le dossier src au path
sys.path.insert(0, str(Path(__file__).parent))

import os
import hashlib
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ========== MODE DE PRODUCTION ==========
# Changez cette variable pour basculer entre mode développement et production
# True = Mode Production (Base de données SQLite)
# False = Mode Développement (Fichiers locaux)
PRODUCTION_MODE = os.getenv('PRODUCTION_MODE', 'True').lower() == 'true'

# Variables globales pour partager les instances
auth_manager = None
db_instance = None

try:
    if PRODUCTION_MODE:
        # Mode Production: Utilise database.py avec SQLite
        try:
            from database import ResultsDatabase
            auth_manager = ResultsDatabase()
            db_instance = auth_manager  # Partager la même instance
            print("Mode PRODUCTION activé - Utilisation de database.py")
        except Exception as e:
            print(f"ERREUR chargement database.py: {str(e)}")
            print("Basculement automatique en mode développement")
            PRODUCTION_MODE = False
            from auth import AuthManager
            auth_manager = AuthManager()
            db_instance = None
            print("Mode DÉVELOPPEMENT activé (fallback)")
    else:
        # Mode Développement: Utilise auth.py avec dictionnaire
        from auth import AuthManager
        auth_manager = AuthManager()
        db_instance = None
        print("Mode DÉVELOPPEMENT activé - Utilisation de auth.py")
except Exception as e:
    print(f"ERREUR CRITIQUE lors du chargement des modules d'authentification: {str(e)}")
    import traceback
    traceback.print_exc()
    # Forcer le mode développement en cas d'erreur
    PRODUCTION_MODE = False
    from auth import AuthManager
    auth_manager = AuthManager()
    db_instance = None
    print("Mode DÉVELOPPEMENT activé (erreur critique)")


def main():
    """Point d'entrée principal"""
    
    # Initialiser l'état de session pour l'authentification via auth.py
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'production_mode' not in st.session_state:
        st.session_state.production_mode = PRODUCTION_MODE
    if 'db_instance' not in st.session_state:
        st.session_state.db_instance = db_instance
    if 'extraction_mode' not in st.session_state:
        st.session_state.extraction_mode = None  # Doit être choisi par l'administrateur après connexion

    # Par défaut, afficher l'interface de fichiers pour l'administrateur afin d'éviter une page vide
    if st.session_state.get('role') == 'Administrateur' and not st.session_state.get('extraction_mode'):
        st.session_state['extraction_mode'] = 'fichiers'
    
    # IMPORTANT: Initialiser TOUJOURS les variables du dashboard pour eviter les erreurs
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'role' not in st.session_state:
        st.session_state.role = None
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'user_fullname' not in st.session_state:
        st.session_state.user_fullname = None
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    
    # Mapper les données d'authentification vers le format dashboard
    if st.session_state.authenticated and st.session_state.user:
        user = st.session_state.user
        
        # Synchroniser avec les variables de session du dashboard
        st.session_state.logged_in = True
        st.session_state.username = user.get('username', user.get('nom', 'Utilisateur'))
        
        # Mapper les rôles de la base de données vers les rôles du dashboard
        # Accepter plusieurs formats (anglais/français, capitalisés ou non)
        user_role = str(user.get('role', 'etudiant')).lower()
        if 'admin' in user_role or 'administr' in user_role:
            st.session_state.role = 'Administrateur'
        elif 'enseign' in user_role or 'teacher' in user_role:
            st.session_state.role = 'Enseignant'
        elif 'etudi' in user_role or 'student' in user_role:
            st.session_state.role = 'Étudiant'
        else:
            # Par défaut, traiter comme étudiant pour limiter les droits
            st.session_state.role = 'Étudiant'
        
        # Pour les étudiants, s'assurer d'avoir le nom complet
        if st.session_state.role == 'Étudiant':
            st.session_state.user_fullname = user.get('nom', st.session_state.username)
            # En production, essayer de récupérer le nom de l'étudiant lié
            if PRODUCTION_MODE and db_instance:
                student_name = db_instance.get_student_by_user(user.get('id'))
                if student_name:
                    st.session_state.user_fullname = student_name
        
        # Stocker l'ID utilisateur pour les requêtes
        st.session_state.user_id = user.get('id')
        # Autoriser l'utilisation des fichiers de démonstration uniquement pour comptes démo
        demo_usernames = {'admin', 'prof1', 'enseignant', 'etudiant1', 'etudiant2', 'etudiant3'}
        st.session_state['allow_demo_files'] = str(st.session_state.username) in demo_usernames
    
    # Vérifier l'authentification
    # Si on est en mode production et que la base est vide, créer des comptes démo non interactifs
    if st.session_state.production_mode and st.session_state.db_instance:
        try:
            # vérifier si l'admin existe
            admin_exists = st.session_state.db_instance.get_user_by_username('admin')
            if not admin_exists:
                # créer comptes par défaut (admin + démo)
                pw_admin = hashlib.sha256('admin123'.encode()).hexdigest()
                # Supprimer les comptes existants pour éviter les doublons ou mauvais hash
                for username in ['admin', 'prof1', 'enseignant', 'etudiant1', 'etudiant2', 'etudiant3']:
                    try:
                        st.session_state.db_instance.delete_user(username)
                    except Exception:
                        pass
                # Créer les comptes avec le bon hash SHA256
                st.session_state.db_instance.add_user('admin', hashlib.sha256('admin123'.encode()).hexdigest(), nom='Administrateur', prenom='', email='admin@school.com', role='admin')
                st.session_state.db_instance.add_user('prof1', hashlib.sha256('prof123'.encode()).hexdigest(), nom='Martin', prenom='Jean', email='j.martin@school.com', role='enseignant')
                st.session_state.db_instance.add_user('enseignant', hashlib.sha256('prof123'.encode()).hexdigest(), nom='Dubois', prenom='Marie', email='m.dubois@school.com', role='enseignant')
                st.session_state.db_instance.add_user('etudiant1', hashlib.sha256('etud123'.encode()).hexdigest(), nom='Dupont', prenom='Jean', email='jean.dupont@student.com', role='etudiant')
                st.session_state.db_instance.add_user('etudiant2', hashlib.sha256('etud123'.encode()).hexdigest(), nom='Martin', prenom='Marie', email='marie.martin@student.com', role='etudiant')
                st.session_state.db_instance.add_user('etudiant3', hashlib.sha256('etud123'.encode()).hexdigest(), nom='Bernard', prenom='Sophie', email='sophie.bernard@student.com', role='etudiant')
                st.info('✅ Comptes par défaut créés en base (admin/prof1/etudiant1)')
        except Exception:
            # ne pas bloquer l'app si l'initialisation échoue
            pass

    if not st.session_state.authenticated:
        login_page()
    else:
        # Importer le dashboard seulement si authentifié
        # dashboard.py est à la racine du projet, pas dans src/
        
        # Ajouter le dossier parent au path pour importer dashboard
        parent_dir = Path(__file__).parent.parent
        if str(parent_dir) not in sys.path:
            sys.path.insert(0, str(parent_dir))
        
        # Importer le dashboard principal. Préférer `src/dashboard.py` (version correcte)
        # et utiliser `dashboard.py` à la racine uniquement en fallback.
        import importlib.util
        dashboard_in_src = Path(__file__).parent / 'dashboard.py'
        dashboard_in_root = parent_dir / 'dashboard.py'

        # Utiliser le dashboard à la racine du projet (version "réelle") en priorité
        chosen_path = None
        if dashboard_in_root.exists():
            chosen_path = dashboard_in_root
        elif dashboard_in_src.exists():
            chosen_path = dashboard_in_src

        if chosen_path is None:
            st.error("❌ Aucun fichier `dashboard.py` trouvé ni dans `src/` ni à la racine du projet")
            return

        spec = importlib.util.spec_from_file_location("dashboard_main_module", chosen_path)
        dashboard_module = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(dashboard_module)
            if hasattr(dashboard_module, 'main'):
                dashboard_module.main()
            else:
                st.error(f"❌ La fonction main() n'a pas été trouvée dans {chosen_path}")
        except Exception as e:
            st.error(f"❌ Erreur lors de l'exécution du dashboard ({chosen_path}): {str(e)}")
            import traceback
            st.code(traceback.format_exc())


def login_page():
    """Page de connexion"""
    st.set_page_config(
        page_title="Connexion - Gestion Notes Moodle",
        page_icon="🔐",
        layout="centered"
    )
    
    # Style CSS
    st.markdown("""
    <style>
        .login-container {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 2rem;
            border-radius: 1rem;
            color: white;
            text-align: center;
            margin-bottom: 2rem;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        .login-container h1 {
            margin: 0;
            font-size: 2rem;
        }
        .login-container p {
            margin: 0.5rem 0 0 0;
            opacity: 0.9;
        }
        .stButton>button {
            width: 100%;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            font-weight: bold;
            padding: 0.75rem;
            border-radius: 0.5rem;
            border: none;
            transition: all 0.3s ease;
        }
        .stButton>button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
        }
        .info-box {
            background-color: #ffffff;
            padding: 1.5rem;
            border-radius: 0.5rem;
            border-left: 4px solid #667eea;
            margin-top: 1rem;
            color: #333333;
        }
        .info-box h4 {
            color: #667eea;
            margin-top: 0;
        }
        .info-box p {
            color: #555555;
            margin: 0.5rem 0;
        }
        .info-box strong {
            color: #333333;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # En-tête
    st.markdown("""
    <div class="login-container">
        <h1>🎓 Système de Gestion des Notes Moodle</h1>
        <p>Automatisation du traitement et génération de bulletins</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Formulaire de connexion
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### 🔐 Connexion")
        
        with st.form("login_form"):
            username = st.text_input(
                "👤 Nom d'utilisateur",
                placeholder="Entrez votre nom d'utilisateur"
            )
            password = st.text_input(
                "🔑 Mot de passe",
                type="password",
                placeholder="Entrez votre mot de passe"
            )
            
            submit = st.form_submit_button("🚀 Se connecter", use_container_width=True)
            
            if submit:
                if username and password:
                    try:
                        # Authentification selon le mode
                        if PRODUCTION_MODE:
                            # Mode production: hasher le mot de passe
                            try:
                                password_hash = hashlib.sha256(password.encode()).hexdigest()
                            except Exception as e:
                                st.error(f"❌ Erreur encodage mot de passe: {str(e)}")
                                logger.error(f"Erreur hash: {e}")
                                password_hash = None
                            
                            if password_hash:
                                user = auth_manager.authenticate(username, password_hash)
                            else:
                                user = None
                        else:
                            # Mode développement: mot de passe en clair
                            user = auth_manager.authenticate(username, password)
                        
                        if user:
                            st.session_state.authenticated = True
                            st.session_state.user = user
                            
                            # Adapter le format selon le mode
                            if PRODUCTION_MODE:
                                user_display = f"{user.get('prenom', '')} {user['nom']}".strip() or user['nom']
                            else:
                                user_display = user['nom']
                            
                            st.success(f"✅ Connexion réussie! Bienvenue {user_display}")
                            st.balloons()
                            st.rerun()
                        else:
                            st.error("❌ Identifiants incorrects. Veuillez réessayer.")
                    except Exception as e:
                        st.error(f"❌ Erreur lors de l'authentification: {str(e)}")
                        logger.error(f"Erreur authentification: {e}")
                        import traceback
                        traceback.print_exc()
                else:
                    st.warning("⚠️ Veuillez remplir tous les champs")
        
        st.markdown("---")
        
        # Informations de test (afficher seulement en mode développement)
        with st.expander("ℹ️ Comptes de démonstration", expanded=True):
            st.markdown("""
            <div class="info-box">
            
            <h4>👨‍💼 Administrateur:</h4>
            <p><strong>Nom d'utilisateur:</strong> admin</p>
            <p><strong>Mot de passe:</strong> admin123</p>
            <p><strong>Accès:</strong> Vue globale, génération bulletins, exports</p>
            
            <hr style="border-color: #ddd; margin: 1rem 0;">
            
            <h4>👨‍🏫 Enseignant:</h4>
            <p><strong>Nom d'utilisateur:</strong> enseignant</p>
            <p><strong>Mot de passe:</strong> prof123</p>
            <p><strong>Accès:</strong> Résultats de la classe, exports</p>
            
            <hr style="border-color: #ddd; margin: 1rem 0;">
            
            <h4>🎓 Étudiant:</h4>
            <p><strong>Nom d'utilisateur:</strong> etudiant1</p>
            <p><strong>Mot de passe:</strong> etud123</p>
            <p><strong>Accès:</strong> Résultats personnels, bulletin PDF</p>
            
            </div>
            """, unsafe_allow_html=True)
        
        
        # Besoin d'aide - Section avec expander
        with st.expander("❓ Besoin d'aide ?"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("""
**📧 Email Support**  
support@2ie.bf  
Réponse: 2 heures
                """)
            
            with col2:
                st.markdown("""
**🐛 Signaler un Bug**  
bugs@2ie.bf  
Réponse: 4 heures
                """)


if __name__ == "__main__":
    main()