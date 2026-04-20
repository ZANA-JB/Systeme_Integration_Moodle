"""
Tableau de bord interactif multi-utilisateurs avec Streamlit
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import sys
import logging
from pathlib import Path
from datetime import datetime
from io import BytesIO

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Ajouter le dossier src au path pour les imports
src_dir = Path(__file__).parent / 'src'
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from extract import MoodleExtractor
from compute import PerformanceCalculator
from report import BulletinGenerator
from api_integration import render_api_config, get_data_source, show_api_status


def load_data_from_database(db_instance):
    """Charge les données depuis la base de données en mode production"""
    try:
        if db_instance is None:
            st.error("❌ Instance de base de données non disponible")
            return None, None, None, None
        
        # Récupérer toutes les données depuis la BD
        moyennes = db_instance.get_all_results()
        
        if moyennes is None or len(moyennes) == 0:
            st.warning("⚠️ Aucune donnée trouvée dans la base de données.")
            st.info("💡 Veuillez importer des données d'abord (mode admin)")
            return None, None, None, None
        
        # Récupérer les notes détaillées pour construire df_notes
        query_notes = '''
            SELECT 
                e.nom as etudiant,
                m.nom as matiere,
                n.note,
                m.coefficient
            FROM notes n
            JOIN etudiants e ON n.etudiant_id = e.id
            JOIN matieres m ON n.matiere_id = m.id
            ORDER BY e.nom, m.nom
        '''
        conn = db_instance.get_connection()
        try:
            df_notes = pd.read_sql_query(query_notes, conn)
        finally:
            conn.close()
        
        if df_notes is None or len(df_notes) == 0:
            st.warning("⚠️ Aucune note trouvée dans la base de données.")
            return None, None, None, None
        
        # Récupérer les indicateurs
        indicators = db_instance.get_latest_indicators()
        if not indicators:
            # Calculer les indicateurs si non disponibles
            calculator = PerformanceCalculator({})
            indicators = calculator.calculate_performance_indicators(df_notes)
        
        # Calculer les moyennes par matière
        subject_avg = db_instance.get_subject_statistics()
        
        return df_notes, moyennes, indicators, subject_avg
        
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement depuis la base de données: {str(e)}")
        import traceback
        st.code(traceback.format_exc())
        return None, None, None, None


def load_data(file_path):
    """Charge et traite les données depuis un fichier (rechargement complet à chaque appel)"""
    try:
        # Vérifier que le fichier existe
        if not Path(file_path).exists():
            st.error(f"❌ Le fichier n'existe pas: {file_path}")
            return None, None, None, None
        
        # Vérifier que le fichier n'est pas vide
        try:
            file_size = Path(file_path).stat().st_size
            if file_size == 0:
                st.error(f"❌ Le fichier est vide (0 octets): {Path(file_path).name}")
                st.info("💡 Assurez-vous que le fichier contient des données")
                return None, None, None, None
            
            # Afficher le nom du fichier en cours de traitement
            file_id = f"{Path(file_path).name}_{file_size}"
            st.info(f"📄 Traitement du fichier: {Path(file_path).name} ({file_size / 1024:.1f} Ko)")
        except Exception as e:
            st.error(f"❌ Erreur lors de la lecture du fichier: {str(e)}")
            return None, None, None, None
        
        # Extraire les données
        try:
            extractor = MoodleExtractor(file_path)
            df = extractor.extract_notes()
        except Exception as e:
            st.error(f"❌ Erreur lors de l'extraction des données: {str(e)}")
            st.info("💡 Le fichier n'est peut-être pas au bon format")
            with st.expander("Détails de l'erreur"):
                import traceback
                st.code(traceback.format_exc())
            return None, None, None, None
        
        if df is None or len(df) == 0:
            st.error("❌ Le fichier est vide ou n'a pas pu être lu correctement.")
            st.info("💡 Vérifiez que:")
            st.markdown("""
            - Le fichier contient des données (non vide)
            - Le format est correct (CSV, Excel)
            - Le séparateur CSV est standard (virgule, point-virgule, tabulation)
            - L'encodage est UTF-8 ou compatible
            """)
            st.info("🔧 Utilisez `python diagnose_csv.py` pour diagnostiquer le problème")
            return None, None, None, None
        
        st.success(f"✅ Fichier lu: {len(df)} lignes, {len(df.columns)} colonnes")
        
        # Nettoyer les données
        try:
            df_clean = extractor.clean_data(df)
        except Exception as e:
            st.error(f"❌ Erreur lors du nettoyage des données: {str(e)}")
            with st.expander("Détails de l'erreur"):
                import traceback
                st.code(traceback.format_exc())
            return None, None, None, None
        
        if df_clean is None or len(df_clean) == 0:
            st.error("❌ Aucune donnée valide après nettoyage.")
            st.info("💡 Vérifiez que le fichier contient:")
            st.markdown("""
            - Une colonne avec les noms des étudiants
            - Une colonne avec les notes (valeurs numériques entre 0 et 20)
            - Des lignes avec des données valides
            """)
            st.info("🔧 Utilisez `python diagnose_csv.py` pour diagnostiquer le problème")
            
            # Afficher les colonnes disponibles pour debug
            if df is not None and len(df.columns) > 0:
                with st.expander("🔍 Debug: Colonnes du fichier brut"):
                    st.write("Colonnes détectées:", list(df.columns))
                    st.write("Premières lignes:")
                    st.dataframe(df.head(3))
            
            return None, None, None, None
        
        st.success(f"✅ Données nettoyées: {len(df_clean)} lignes valides")

        # Ajouter la matière si absente
        if 'matiere' not in df_clean.columns:
            try:
                default_matiere = Path(file_path).stem
            except Exception:
                default_matiere = "Examen"
            df_clean['matiere'] = default_matiere
            st.info(f"💡 Matière ajoutée automatiquement: {default_matiere}")

        # Calculer les coefficients
        try:
            coefficients = {}
            for matiere in df_clean['matiere'].unique():
                coefficients[matiere] = st.session_state.get(f'coef_{matiere}', 1.0)
        except Exception as e:
            st.warning(f"⚠️ Erreur lors de la récupération des coefficients: {str(e)}")
            coefficients = {'Examen': 1.0}
        
        # Calculer les moyennes (NOUVEAU CALCUL POUR CE FICHIER)
        try:
            # Créer un nouveau calculateur pour ce fichier spécifiquement
            calculator = PerformanceCalculator(coefficients)
            
            # Calculer les moyennes à partir des données nettoyées
            moyennes = calculator.calculate_weighted_average(df_clean)
            
            if moyennes is None or len(moyennes) == 0:
                st.warning("⚠️ Impossible de calculer les moyennes des étudiants.")
                moyennes = pd.DataFrame(columns=['etudiant', 'moyenne_generale', 'statut', 'mention'])
            else:
                # IMPORTANT: Supprimer les doublons et créer un nouveau DataFrame
                moyennes = moyennes.drop_duplicates(subset=['etudiant'], keep='last').reset_index(drop=True).copy()
                st.success(f"✅ Moyennes calculées: {len(moyennes)} étudiants uniques")
        except Exception as e:
            st.error(f"❌ Erreur lors du calcul des moyennes: {str(e)}")
            with st.expander("Détails de l'erreur"):
                import traceback
                st.code(traceback.format_exc())
            moyennes = pd.DataFrame(columns=['etudiant', 'moyenne_generale', 'statut', 'mention'])
        
        # Calculer les indicateurs UNIQUEMENT A PARTIR DES MOYENNES
        try:
            # Créer les indicateurs UNIQUEMENT basés sur les moyennes calculées
            if len(moyennes) > 0 and 'moyenne_generale' in moyennes.columns:
                indicators = {
                    'nombre_etudiants': len(moyennes),
                    'moyenne_classe': float(moyennes['moyenne_generale'].mean()),
                    'taux_reussite': float((moyennes['moyenne_generale'] >= 10).sum() / len(moyennes) * 100),
                    'taux_excellence': float((moyennes['moyenne_generale'] >= 16).sum() / len(moyennes) * 100),
                    'mediane_classe': float(moyennes['moyenne_generale'].median()),
                    'ecart_type': float(moyennes['moyenne_generale'].std()),
                    'note_min': float(moyennes['moyenne_generale'].min()),
                    'note_max': float(moyennes['moyenne_generale'].max())
                }
                
                st.info(f"📊 Fichier traité: {indicators['nombre_etudiants']} étudiants • Moyenne: {indicators['moyenne_classe']:.2f}/20")
            else:
                # Fallback si pas de moyennes
                indicators = {
                    'nombre_etudiants': 0,
                    'moyenne_classe': 0.0,
                    'taux_reussite': 0.0,
                    'taux_excellence': 0.0,
                    'mediane_classe': 0.0,
                    'ecart_type': 0.0,
                    'note_min': 0.0,
                    'note_max': 0.0
                }
            
            # Calculer les moyennes par matière à partir de df_clean
            subject_avg = calculator.calculate_subject_averages(df_clean)
            
        except Exception as e:
            st.warning(f"⚠️ Erreur lors du calcul des indicateurs: {str(e)}")
            indicators = {
                'nombre_etudiants': len(moyennes) if len(moyennes) > 0 else 0,
                'moyenne_classe': float(moyennes['moyenne_generale'].mean()) if len(moyennes) > 0 else 0.0,
                'taux_reussite': float((moyennes['moyenne_generale'] >= 10).sum() / len(moyennes) * 100) if len(moyennes) > 0 else 0.0,
                'taux_excellence': float((moyennes['moyenne_generale'] >= 16).sum() / len(moyennes) * 100) if len(moyennes) > 0 else 0.0,
                'mediane_classe': float(moyennes['moyenne_generale'].median()) if len(moyennes) > 0 else 0.0,
                'ecart_type': float(moyennes['moyenne_generale'].std()) if len(moyennes) > 0 else 0.0,
                'note_min': float(moyennes['moyenne_generale'].min()) if len(moyennes) > 0 else 0.0,
                'note_max': float(moyennes['moyenne_generale'].max()) if len(moyennes) > 0 else 0.0
            }
            subject_avg = {}
        
        return df_clean, moyennes, indicators, subject_avg
        
    except Exception as e:
        st.error(f"❌ Erreur générale lors du chargement des données: {str(e)}")
        import traceback
        with st.expander("📋 Trace complète de l'erreur"):
            st.code(traceback.format_exc())
        return None, None, None, None


def initialize_file_selection():
    """Initialise la sélection de fichier SANS widget (juste dans session_state)"""
    if 'selected_file' in st.session_state and st.session_state['selected_file'] is not None:
        # Fichier déjà sélectionné
        return st.session_state['selected_file']
    
    cwd = Path(os.getcwd())
    script_dir = Path(__file__).resolve().parent
    project_root = script_dir.parent

    if cwd.name.lower() == "src":
        data_dirs = [cwd.parent / "data", cwd / "data", script_dir / "data", project_root / "data"]
    else:
        data_dirs = [cwd / "data", script_dir / "data", project_root / "data", cwd.parent / "data"]

    found_files = []
    for d in data_dirs:
        try:
            if d.exists() and d.is_dir():
                for f in d.iterdir():
                    if f.suffix.lower() in (".csv", ".xlsx", ".xls"):
                        found_files.append({"path": str(f.resolve()), "size": f.stat().st_size})
        except Exception:
            continue

    if not found_files:
        return None
    
    # Trier par taille (plus petit en premier)
    found_files.sort(key=lambda x: x["size"])
    
    # Chercher test_moodle.csv en priorité
    test_file = next((f for f in found_files if Path(f["path"]).name.lower() == "test_moodle.csv"), None)
    if test_file:
        selected = test_file["path"]
    else:
        # Sinon fichiers exam*
        exam_file = next((f for f in found_files if Path(f["path"]).name.lower().startswith("exam")), None)
        if exam_file:
            selected = exam_file["path"]
        else:
            # Sinon le plus petit
            selected = found_files[0]["path"]
    
    # Initialiser dans session_state
    st.session_state['selected_file'] = selected
    st.session_state['file_changed'] = True
    
    return selected


def get_file_path():
    """Récupère le chemin du fichier de données avec détection de changement"""
    cwd = Path(os.getcwd())
    script_dir = Path(__file__).resolve().parent
    project_root = script_dir.parent

    if cwd.name.lower() == "src":
        data_dirs = [cwd.parent / "data", cwd / "data", script_dir / "data", project_root / "data"]
    else:
        data_dirs = [cwd / "data", script_dir / "data", project_root / "data", cwd.parent / "data"]

    found_files = []
    for d in data_dirs:
        try:
            if d.exists() and d.is_dir():
                for f in d.iterdir():
                    if f.suffix.lower() in (".csv", ".xlsx", ".xls"):
                        try:
                            display = str(f.relative_to(cwd))
                        except Exception:
                            display = str(f)
                        found_files.append({"path": str(f.resolve()), "display": display, "size": f.stat().st_size})
        except Exception:
            continue

    if not found_files:
        # Aucun fichier trouvé - retourner None pour forcer l'erreur
        st.error("❌ Aucun fichier CSV/Excel trouvé dans le dossier data/")
        st.info("💡 Placez au moins un fichier CSV ou Excel dans le dossier data/")
        return None
    
    # Trier par taille (plus petit en premier)
    found_files.sort(key=lambda x: x["size"])
    
    # Dédupliquer
    seen = set()
    unique = []
    for it in found_files:
        if it["display"] not in seen:
            unique.append(it)
            seen.add(it["display"])

    default_index = 0
    
    # Récupérer le fichier précédemment sélectionné
    previous_file = st.session_state.get('selected_file', None)
    
    # Chercher test_moodle.csv en priorité, sinon fichier commençant par "exam"
    test_idx = next((i for i, it in enumerate(unique) if Path(it["path"]).name.lower() == "test_moodle.csv"), None)
    if test_idx is not None:
        default_index = test_idx
    else:
        exam_idx = next((i for i, it in enumerate(unique) if Path(it["path"]).name.lower().startswith("exam")), None)
        if exam_idx is not None:
            default_index = exam_idx
        else:
            # Prendre le PLUS PETIT fichier (premier dans la liste triée)
            default_index = 0
    
    # Si un fichier précédent existe, l'utiliser comme défaut
    if previous_file:
        for i, it in enumerate(unique):
            if it["path"] == previous_file:
                default_index = i
                break
    
    # TOUJOURS initialiser selected_file au démarrage
    if 'selected_file' not in st.session_state or st.session_state['selected_file'] is None:
        st.session_state['selected_file'] = unique[default_index]["path"]
        st.session_state['file_changed'] = True

    options = [it["display"] for it in unique]
    display_to_full = {it["display"]: it["path"] for it in unique}

    sel_display = st.selectbox(
        "Choisissez le fichier à charger", 
        options=options, 
        index=default_index,
        key="file_selector",
        help="Les données seront rechargées automatiquement lors du changement de fichier"
    )
    
    selected_path = display_to_full.get(sel_display, sel_display)
    
    # Détecter le changement de fichier
    if previous_file != selected_path:
        st.session_state['selected_file'] = selected_path
        st.session_state['file_changed'] = True
        st.info(f"🔄 Nouveau fichier sélectionné: {Path(selected_path).name}")
    else:
        st.session_state['file_changed'] = False
    
    return selected_path


def render_metric_card(title, value, icon, delta=None):
    """Affiche une carte métrique stylisée"""
    delta_html = ""
    if delta:
        color = "green" if delta > 0 else "red"
        delta_html = f'<div style="font-size: 14px; color: {color};">{"↑" if delta > 0 else "↓"} {abs(delta)}%</div>'
    
    st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 20px; border-radius: 10px; color: white; text-align: center;">
            <div style="font-size: 40px;">{icon}</div>
            <div style="font-size: 14px; opacity: 0.9; margin-top: 5px;">{title}</div>
            <div style="font-size: 32px; font-weight: bold; margin-top: 10px;">{value}</div>
            {delta_html}
        </div>
    """, unsafe_allow_html=True)


def render_welcome_page():
    """Page d'accueil avec explications des modes d'extraction"""
    st.title("🎓 Bienvenue sur le Tableau de Bord 2iE")
    st.markdown("### Système de Gestion des Notes et Bulletins")
    
    st.markdown("---")
    
    # Message principal très visible
    st.warning("""
    ⚠️ **AUCUNE DONNÉE IMPORTÉE**
    
    Le dashboard est vide car vous n'avez pas encore importé de données.
    """)
    
    st.info("""
    👋 **Pour commencer à utiliser le tableau de bord:**
    
    Utilisez l'une des **deux méthodes d'import** disponibles :
    
    1. **📥 Import Multi-Fichiers CSV** → Visible ci-dessous sur cette page ⬇️
    2. **🌐 API Moodle** → Configuration dans la barre latérale gauche ⬅️
    """)
    
    st.markdown("---")
    
    # Section des deux modes
    st.header("📊 Deux Modes d'Extraction et de Traitement des Données")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 25px; border-radius: 15px; color: white; height: 100%;">
            <h3>🌐 Mode 1 : API Moodle 5.0</h3>
            <p style="font-size: 16px; line-height: 1.6;">
            <strong>Extraction Automatique Directe</strong><br><br>
            ✅ Connexion directe à votre instance Moodle<br>
            ✅ Synchronisation en temps réel<br>
            ✅ Extraction automatique des notes<br>
            ✅ Filtrage par cours/UE et cohorte<br>
            ✅ Fusion automatique multi-cours<br>
            ✅ Calcul automatique des indicateurs<br>
            ✅ Génération automatique des bulletins complets<br><br>
            <strong>⚡ Méthode Recommandée</strong> pour une utilisation régulière
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                    padding: 25px; border-radius: 15px; color: white; height: 100%;">
            <h3>📥 Mode 2 : Import Multi-Fichiers CSV</h3>
            <p style="font-size: 16px; line-height: 1.6;">
            <strong>Import Manuel Local</strong><br><br>
            ✅ Import de plusieurs fichiers CSV simultanément<br>
            ✅ Format Moodle reconnu automatiquement<br>
            ✅ Nom du fichier = nom de la matière<br>
            ✅ Détection automatique des métadonnées<br>
            ✅ Fusion automatique des notes par étudiant<br>
            ✅ Calcul automatique des indicateurs<br>
            ✅ Génération des bulletins complets consolidés<br><br>
            <strong>💡 Idéal</strong> pour import ponctuel ou sans accès API
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Section "Comment démarrer"
    st.header("🚀 Comment Démarrer ?")
    
    st.markdown("""
    ### Option 1 : Utiliser l'API Moodle (Recommandé)
    
    **Prérequis :**
    1. Accès administrateur à votre instance Moodle 5.0
    2. Web Services activés dans Moodle
    3. Token d'authentification généré
    
    **Étapes :**
    1. Allez dans la **barre latérale gauche** ⬅️
    2. Trouvez la section "🌐 Extraction via API Moodle 5.0"
    3. Entrez l'URL de votre Moodle et votre token
    4. Testez la connexion
    5. Cliquez sur "Extraire et Importer"
    
    ✨ **Les données seront automatiquement importées et le dashboard s'affichera !**
    
    ---
    
    ### Option 2 : Import Multi-Fichiers CSV
    
    **Format des fichiers :**
    - **Nom du fichier** : `TypeEval_CodeUE_NomUE_Session_notes.csv`
    - **Exemple** : `Examen_UE3_GestionEntreprise_Juin2025_notes.csv`
    - Le système extrait automatiquement les métadonnées
    
    **Étapes :**
    1. Exportez vos notes depuis Moodle au format CSV
    2. Faites défiler vers le bas pour trouver la section **"📥 Import Multi-Fichiers CSV"**
    3. Cliquez sur "Sélectionnez les fichiers CSV à importer"
    4. Sélectionnez tous vos fichiers CSV en une seule fois
    5. (Optionnel) Entrez le nom de la cohorte/promotion
    6. Cliquez sur "🚀 Lancer l'Import Multi-Fichiers"
    
    ✨ **Les données seront fusionnées, consolidées et le dashboard s'affichera !**
    
    ---
    
    ### ⚙️ Mode de Fonctionnement Actuel
    """)
    
    production_mode = st.session_state.get('production_mode', False)
    
    if production_mode:
        st.success("""
        🚀 **Mode PRODUCTION Activé**
        
        - Les données sont sauvegardées dans la base de données SQLite
        - Les données sont partagées entre tous les utilisateurs
        - Les bulletins et indicateurs sont persistants
        - Rechargement automatique après import
        """)
    else:
        st.warning("""
        🔧 **Mode DÉVELOPPEMENT Activé**
        
        - Les données sont temporaires
        - Import dans le dossier local `data/`
        - Nécessite un rechargement manuel après import
        - Idéal pour les tests
        """)
    
    st.markdown("---")
    
    # Section avantages du système
    st.header("✨ Ce Que Fait le Système Automatiquement")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **📊 Consolidation des Notes**
        - Fusion automatique de tous les fichiers
        - Regroupement par étudiant
        - Détection des doublons
        - Nettoyage des données
        """)
    
    with col2:
        st.markdown("""
        **🎯 Calcul des Indicateurs**
        - Moyennes pondérées par coefficient
        - Taux de réussite et d'excellence
        - Mentions automatiques
        - Statistiques par matière
        """)
    
    with col3:
        st.markdown("""
        **📄 Génération des Bulletins**
        - Bulletins individuels complets
        - Toutes les matières incluses
        - Export PDF professionnel
        - Téléchargement instantané
        """)
    
    st.markdown("---")
    
    # Aide et support
    with st.expander("❓ Besoin d'Aide ?"):
        st.markdown("""
        **Questions Fréquentes :**
        
        **Q : Quel mode choisir ?**
        R : Si vous avez accès à l'API Moodle, utilisez le Mode 1 (API). Sinon, le Mode 2 (CSV) fonctionne parfaitement.
        
        **Q : Puis-je mélanger les deux modes ?**
        R : Oui ! Vous pouvez importer via API puis ajouter des fichiers CSV supplémentaires.
        
        **Q : Combien de fichiers puis-je importer en même temps ?**
        R : Autant que vous voulez ! Le système les traite tous simultanément.
        
        **Q : Les données sont-elles sécurisées ?**
        R : Oui, en mode production, tout est stocké dans une base de données SQLite locale et sécurisée.
        
        **Q : Que se passe-t-il si j'importe deux fois le même fichier ?**
        R : Le système détecte les doublons et remplace les anciennes notes par les nouvelles.
        """)
    
    st.markdown("---")
    
    # Section d'import pour Admin
    if st.session_state.get('role') == "Administrateur":
        st.markdown("---")
        
        # SECTION IMPORT MULTI-CSV - DIRECTEMENT ICI SUR LA PAGE D'ACCUEIL
        st.markdown("""
        <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                    padding: 30px; border-radius: 15px; color: white; margin: 20px 0;">
            <h1 style="color: white; margin: 0;">📥 IMPORT MULTI-FICHIERS CSV</h1>
            <p style="font-size: 20px; margin-top: 10px;">
            Sélectionnez plusieurs fichiers CSV en même temps !
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.success("""
        ✨ **VOUS ÊTES AU BON ENDROIT !**
        
        👇 Utilisez le formulaire ci-dessous pour importer vos fichiers CSV.
        
        **Formats acceptés :**
        - Format Moodle : `TypeEval_CodeUE_NomUE_Session_notes.csv`
        - Format simple : `NomMatiere.csv`
        
        **Avantages :**
        - ✅ Import de plusieurs fichiers simultanément
        - ✅ Fusion automatique des notes par étudiant
        - ✅ Calcul automatique des indicateurs
        - ✅ Génération automatique des bulletins complets
        """)
        
        # Formulaire d'upload DIRECTEMENT VISIBLE
        st.markdown("### 📂 Sélection des Fichiers")
        
        # Upload multiple files
        uploaded_files = st.file_uploader(
            "📁 Cliquez ici pour sélectionner vos fichiers CSV ou Excel",
            type=['csv', 'xlsx', 'xls'],
            accept_multiple_files=True,
            key="welcome_multi_csv_upload",
            help="Formats acceptés: .csv, .xlsx, .xls - Vous pouvez sélectionner plusieurs fichiers en même temps !"
        )
        
        if uploaded_files:
            st.write(f"**{len(uploaded_files)} fichier(s) sélectionné(s)**")
            
            # Afficher les fichiers sélectionnés
            fichiers_valides = []
            for i, file in enumerate(uploaded_files, 1):
                extension = Path(file.name).suffix.lower()
                if extension in ['.csv', '.xlsx', '.xls']:
                    st.success(f"{i}. ✅ {file.name} ({file.size / 1024:.1f} Ko)")
                    fichiers_valides.append(file)
                else:
                    st.error(f"{i}. ❌ {file.name} - Format non accepté")
            
            if len(fichiers_valides) == 0:
                st.warning("⚠️ Aucun fichier valide sélectionné.")
            else:
                col1, col2 = st.columns(2)
                
                with col1:
                    cohorte_name = st.text_input(
                        "Cohorte/Promotion (optionnel)",
                        placeholder="ex: L3-INFO-2025",
                        key="welcome_cohorte"
                    )
                
                with col2:
                    st.write("")
                
                if st.button("🚀 Lancer l'Import Multi-Fichiers", type="primary", key="welcome_launch_import"):
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    try:
                        status_text.text("📥 Préparation des fichiers...")
                        import sys
                        sys.path.insert(0, str(Path(__file__).parent / 'src'))
                        from csv_import_manager import CSVImportManager
                        
                        production_mode = st.session_state.get('production_mode', False)
                        db_instance = st.session_state.get('db_instance')
                        
                        # Sauvegarder les fichiers
                        temp_files = []
                        data_folder = Path("data")
                        data_folder.mkdir(exist_ok=True)
                        
                        for i, uploaded_file in enumerate(fichiers_valides):
                            progress_bar.progress((i + 1) / (len(fichiers_valides) + 3))
                            status_text.text(f"💾 Sauvegarde de {uploaded_file.name}...")
                            temp_path = data_folder / uploaded_file.name
                            with open(temp_path, 'wb') as f:
                                f.write(uploaded_file.getbuffer())
                            temp_files.append(str(temp_path))
                        
                        if production_mode and db_instance:
                            progress_bar.progress(0.5)
                            status_text.text("🔄 Import des notes dans la base de données...")
                            
                            importer = CSVImportManager(db_instance)
                            user_id = st.session_state.get('user_id')
                            
                            stats = importer.import_multiple_csv(
                                file_paths=temp_files,
                                cohorte_id=None,
                                importe_par=user_id
                            )
                            
                            st.write("**Statistiques d'import:**")
                            st.write(f"- Fichiers traités: {stats['total_files']}")
                            st.write(f"- Réussis: {stats['success']}")
                            st.write(f"- Notes importées: {stats['total_notes']}")
                            st.write(f"- UEs: {', '.join(stats['ues_imported'])}")
                            
                            if stats['total_notes'] > 0:
                                progress_bar.progress(0.7)
                                status_text.text("📊 Génération des bulletins consolidés...")
                                bulletin_stats = db_instance.generer_bulletins_consolides()
                                
                                progress_bar.progress(0.9)
                                status_text.text("📈 Calcul des indicateurs de performance...")
                                indicators = db_instance.calculer_indicateurs_performance()
                                
                                # Forcer le rechargement immédiat des données
                                st.session_state['force_db_reload'] = True
                                
                                progress_bar.progress(1.0)
                                status_text.text("✅ Import terminé !")
                                
                                if bulletin_stats.get('bulletins_generes', 0) > 0 and indicators:
                                    # Afficher les résultats IMMÉDIATEMENT dans un encadré visible
                                    st.markdown("""
                                    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                                                padding: 30px; border-radius: 15px; color: white; margin: 20px 0;">
                                        <h2 style="color: white; margin: 0;">✅ IMPORT RÉUSSI !</h2>
                                    </div>
                                    """, unsafe_allow_html=True)
                                    
                                    col1, col2, col3 = st.columns(3)
                                    with col1:
                                        st.metric("📝 Notes Importées", stats['total_notes'])
                                        st.metric("📋 Bulletins Générés", bulletin_stats['bulletins_generes'])
                                    with col2:
                                        st.metric("📊 Moyenne Classe", f"{indicators.get('moyenne_classe', 0):.2f}/20")
                                        st.metric("👥 Étudiants", indicators.get('nombre_etudiants', 0))
                                    with col3:
                                        st.metric("✅ Taux Réussite", f"{indicators.get('taux_reussite', 0):.1f}%")
                                        st.metric("🏆 Taux Excellence", f"{indicators.get('taux_excellence', 0):.1f}%")
                                    
                                    st.balloons()
                                    
                                    # MARQUER QUE DES DONNÉES SONT DISPONIBLES
                                    st.session_state['has_data'] = True
                                    st.session_state['data_loaded'] = True
                                    st.session_state['force_db_reload'] = True
                                    
                                    # NE PAS nettoyer les caches - gardons les données
                                    # Les données doivent persister après le rechargement
                                    
                                    st.success("✅ Import terminé avec succès!")
                                    st.info("🔄 Rechargement du dashboard...")
                                    
                                    # FORCER LE RECHARGEMENT IMMÉDIAT sans délai
                                    # La page d'accueil va disparaître et le dashboard admin s'affichera
                                    st.rerun()
                                elif bulletin_stats.get('bulletins_generes', 0) == 0:
                                    st.warning("⚠️ Les bulletins n'ont pas pu être générés - Vérifiez les logs")
                                else:
                                    st.warning("⚠️ Les indicateurs n'ont pas pu être calculés")
                            else:
                                st.error(f"""
                                ❌ **Aucune note n'a été importée**
                                
                                Vérifiez que vos fichiers CSV contiennent:
                                - Une colonne avec les noms des étudiants
                                - Une colonne avec les notes
                                
                                Fichiers tentés: {stats['total_files']}
                                Réussis: {stats['success']}
                                """)
                        else:
                            st.success(f"✅ {len(temp_files)} fichier(s) sauvegardé(s) dans data/")
                            st.info("🔄 Rechargez la page pour voir les données")
                            if st.button("🔄 Recharger", key="reload_welcome"):
                                st.rerun()
                    except Exception as e:
                        progress_bar.progress(0)
                        status_text.text("❌ Erreur lors de l'import")
                        st.error(f"❌ Erreur: {str(e)}")
                        
                        with st.expander("📋 Détails de l'erreur"):
                            import traceback
                            st.code(traceback.format_exc())
                        
                        with st.expander("🔍 Diagnostic des fichiers"):
                            for file in fichiers_valides:
                                st.write(f"**Fichier: {file.name}**")
                                try:
                                    import pandas as pd
                                    df = pd.read_csv(file, nrows=5)
                                    st.write("Aperçu des données:")
                                    st.dataframe(df)
                                    st.write(f"Colonnes détectées: {list(df.columns)}")
                                except Exception as diag_error:
                                    st.error(f"Impossible de lire: {str(diag_error)}")
        else:
            st.info("👆 Sélectionnez un ou plusieurs fichiers CSV pour commencer")
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        with col1:
            st.info("👈 **Alternative : API Moodle** dans la barre latérale gauche")
        with col2:
            st.info("ℹ️ L'import CSV est recommandé pour un usage ponctuel")


def dashboard_admin(df_notes, moyennes, indicators, subject_avg):
    """Tableau de bord administrateur - Vue globale complète"""
    col_header1, col_header2 = st.columns([4, 1])
    with col_header1:
        st.title("👨‍💼 Tableau de Bord Administrateur")
        st.markdown("### Suivi global des performances")
    with col_header2:
        if st.button("🔄 Rafraîchir les données", key="admin_refresh", help="Recharge les données depuis la base de données"):
            # Nettoyer SEULEMENT le cache de données pour forcer le rechargement
            if 'data_cache' in st.session_state:
                del st.session_state['data_cache']
            st.session_state['force_db_reload'] = True
            st.rerun()
    st.markdown("---")
    
    # ========== SECTION: GESTION DES FICHIERS ET MODES D'EXTRACTION ==========
    st.header("📁 Gestion des Fichiers et Modes d'Extraction")
    
    # Configuration du mode d'extraction
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("⚙️ Mode d'Extraction Global")
        
        current_extraction_mode = st.session_state.get('extraction_mode', 'fichiers')
        
        extraction_mode = st.radio(
            "Choisir la source de données pour toute l'application",
            options=["📁 Fichiers Locaux (Manuel)", "🌐 API Moodle (Automatique)"],
            index=0 if current_extraction_mode == 'fichiers' else 1,
            help="Ce paramètre définit la source des données pour tous les utilisateurs",
            key="admin_extraction_mode_radio"
        )
        
        if st.button("💾 Appliquer ce Mode", type="primary", key="admin_apply_mode"):
            mode = 'fichiers' if '📁' in extraction_mode else 'api'
            st.session_state['extraction_mode'] = mode
            st.success(f"✅ Mode d'extraction défini : {extraction_mode}")
            st.info("Ce mode sera utilisé par tous les enseignants et étudiants")
            st.rerun()
    
    with col2:
        st.subheader("📊 Mode Actuellement Actif")
        current_mode = st.session_state.get('extraction_mode', 'fichiers')
        
        if current_mode == 'api':
            st.info("🌐 **Mode API Moodle Actif**")
            st.markdown("✓ Extraction automatique depuis Moodle")
            st.markdown("✓ Mise à jour programmable")
            st.markdown("✓ Configuration dans la section API ci-dessus")
        else:
            st.info("📁 **Mode Fichiers Locaux Actif**")
            st.markdown("✓ Import manuel depuis CSV/Excel")
            st.markdown("✓ Fichiers stockés dans `data/`")
            st.markdown("✓ Gérez vos fichiers ci-dessous")
    
    st.markdown("---")
    
    # ========== FIN SECTION MODE D'EXTRACTION ==========
    
    # TOUT calculé à partir des paramètres passés (pas de variables locales)
    taux_excellence = indicators.get('taux_excellence', 0.0)
    
    # Taux échec calculé UNIQUEMENT à partir de moyennes passé en paramètre
    taux_echec = 0.0
    nb_echec = 0
    if len(moyennes) > 0 and 'moyenne_generale' in moyennes.columns:
        nb_echec = int((moyennes['moyenne_generale'] < 10).sum())
        taux_echec = float(nb_echec / len(moyennes) * 100) if len(moyennes) > 0 else 0.0
    
    st.header("📊 Indicateurs Clés")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        render_metric_card("Étudiants", indicators['nombre_etudiants'], "👥")
    with col2:
        render_metric_card("Moyenne Classe", f"{indicators['moyenne_classe']:.2f}/20", "📈")
    with col3:
        render_metric_card("Taux Réussite", f"{indicators['taux_reussite']:.1f}%", "✅")
    with col4:
        render_metric_card("Taux Excellence", f"{taux_excellence:.1f}%", "🏆")
    with col5:
        render_metric_card("Taux Échec", f"{taux_echec:.1f}%", "❌")
    
    st.markdown("---")
    
    st.header("📊 Statistiques Détaillées")
    col1, col2, col3 = st.columns(3)
    
    # TOUT calculé à partir de moyennes passé en paramètre
    with col1:
        if len(moyennes) > 0 and 'moyenne_generale' in moyennes.columns:
            note_max = float(moyennes['moyenne_generale'].max())
            note_min = float(moyennes['moyenne_generale'].min())
            st.metric("Note Maximale", f"{note_max:.2f}/20")
            st.metric("Note Minimale", f"{note_min:.2f}/20")
    with col2:
        if len(moyennes) > 0 and 'moyenne_generale' in moyennes.columns:
            mediane = float(moyennes['moyenne_generale'].median())
            ecart_type = float(moyennes['moyenne_generale'].std())
            st.metric("Médiane", f"{mediane:.2f}/20")
            st.metric("Écart-type", f"{ecart_type:.2f}")
    with col3:
        if len(moyennes) > 0 and 'moyenne_generale' in moyennes.columns:
            q1 = float(moyennes['moyenne_generale'].quantile(0.25))
            q3 = float(moyennes['moyenne_generale'].quantile(0.75))
            st.metric("1er Quartile", f"{q1:.2f}/20")
            st.metric("3e Quartile", f"{q3:.2f}/20")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Distribution des Moyennes")
        if len(moyennes) > 0 and 'moyenne_generale' in moyennes.columns:
            # FORCER l'utilisation des données actuelles du paramètre moyennes
            moyennes_data = moyennes.copy()
            moyennes_array = moyennes_data['moyenne_generale'].values
            
            fig_hist = go.Figure()
            fig_hist.add_trace(go.Histogram(
                x=moyennes_array, 
                nbinsx=20, 
                name='Distribution', 
                marker_color='#667eea',
                showlegend=False
            ))
            fig_hist.add_vline(x=10, line_dash="dash", line_color="red", annotation_text="Seuil réussite (10/20)")
            fig_hist.add_vline(x=16, line_dash="dash", line_color="gold", annotation_text="Excellence (16/20)")
            fig_hist.update_layout(
                title=f"Distribution des moyennes générales ({len(moyennes_data)} étudiants)", 
                xaxis_title="Moyenne", 
                yaxis_title="Nombre d'étudiants", 
                showlegend=False
            )
            st.plotly_chart(fig_hist, use_container_width=True, key=f"hist_{len(moyennes_data)}_{moyennes_data['moyenne_generale'].mean():.2f}")
    
    with col2:
        st.subheader("🏆 Répartition des Mentions")
        if len(moyennes) > 0 and 'mention' in moyennes.columns:
            # FORCER l'utilisation des données actuelles
            moyennes_data = moyennes.copy()
            mention_counts = moyennes_data['mention'].value_counts()
            
            colors = {
                'Très Bien': '#FFD700', 
                'Bien': '#C0C0C0', 
                'Assez Bien': '#CD7F32', 
                'Passable': '#87CEEB', 
                'Échec': '#FF6B6B'
            }
            
            fig_pie = go.Figure(data=[go.Pie(
                labels=mention_counts.index, 
                values=mention_counts.values, 
                hole=0.4, 
                marker_colors=[colors.get(m, '#667eea') for m in mention_counts.index],
                showlegend=True
            )])
            fig_pie.update_layout(title=f"Répartition par mention ({len(moyennes_data)} étudiants)")
            st.plotly_chart(fig_pie, use_container_width=True, key=f"pie_{len(moyennes_data)}")
    
    st.markdown("---")
    
    st.subheader("📚 Performance par Matière")
    if len(df_notes) > 0 and 'matiere' in df_notes.columns and 'note' in df_notes.columns:
        col1, col2 = st.columns(2)
        
        with col1:
            subject_means = df_notes.groupby('matiere')['note'].mean().sort_values(ascending=False)
            fig_bar = go.Figure(data=[go.Bar(x=subject_means.index, y=subject_means.values, marker_color=subject_means.values, marker_colorscale='Blues', text=[f"{v:.2f}" for v in subject_means.values], textposition='outside')])
            fig_bar.add_hline(y=10, line_dash="dash", line_color="red")
            fig_bar.update_layout(title="Moyenne de classe par matière", xaxis_title="Matière", yaxis_title="Moyenne", showlegend=False)
            st.plotly_chart(fig_bar, use_container_width=True)
        
        with col2:
            subject_success = df_notes.groupby('matiere').apply(lambda x: (x['note'] >= 10).sum() / len(x) * 100).sort_values(ascending=False)
            fig_success = go.Figure(data=[go.Bar(x=subject_success.index, y=subject_success.values, marker_color='lightgreen', text=[f"{v:.1f}%" for v in subject_success.values], textposition='outside')])
            fig_success.update_layout(title="Taux de réussite par matière", xaxis_title="Matière", yaxis_title="Taux de réussite (%)", showlegend=False)
            st.plotly_chart(fig_success, use_container_width=True)
    
    st.markdown("---")
    
    st.subheader("📦 Distribution des Notes par Matière")
    if len(df_notes) > 0 and 'matiere' in df_notes.columns and 'note' in df_notes.columns:
        fig_box = go.Figure()
        for matiere in df_notes['matiere'].unique():
            data_matiere = df_notes[df_notes['matiere'] == matiere]['note']
            fig_box.add_trace(go.Box(y=data_matiere, name=matiere, boxmean='sd'))
        fig_box.update_layout(title="Distribution des notes par matière (avec moyenne et écart-type)", yaxis_title="Note", showlegend=True)
        st.plotly_chart(fig_box, use_container_width=True)
    
    st.markdown("---")
    
    st.subheader("📋 Résultats Détaillés")
    
    if len(moyennes) > 0:
        col1, col2, col3 = st.columns(3)
        
        # Utiliser UNIQUEMENT moyennes passé en paramètre
        moyennes_data = moyennes.copy()
        
        with col1:
            statut_options = moyennes_data['statut'].unique() if 'statut' in moyennes_data.columns else []
            statut_filter = st.multiselect(
                "Filtrer par statut", 
                options=statut_options, 
                default=statut_options,
                key=f"statut_filter_{len(moyennes_data)}"
            )
        with col2:
            mention_options = moyennes_data['mention'].unique() if 'mention' in moyennes_data.columns else []
            mention_filter = st.multiselect(
                "Filtrer par mention", 
                options=mention_options, 
                default=mention_options,
                key=f"mention_filter_{len(moyennes_data)}"
            )
        with col3:
            search_student = st.text_input("🔍 Rechercher un étudiant", "", key=f"search_{len(moyennes_data)}")
        
        # Créer une copie pour le filtrage
        moyennes_filtered = moyennes_data.copy()
        
        if statut_filter and 'statut' in moyennes_data.columns:
            moyennes_filtered = moyennes_filtered[moyennes_filtered['statut'].isin(statut_filter)]
        if mention_filter and 'mention' in moyennes_data.columns:
            moyennes_filtered = moyennes_filtered[moyennes_filtered['mention'].isin(mention_filter)]
        if search_student:
            moyennes_filtered = moyennes_filtered[moyennes_filtered['etudiant'].str.contains(search_student, case=False, na=False)]
        
        # Afficher le DataFrame filtré avec les données ACTUELLES
        if len(moyennes_filtered) > 0:
            st.dataframe(
                moyennes_filtered.sort_values('moyenne_generale', ascending=False).style.background_gradient(
                    subset=['moyenne_generale'], 
                    cmap='RdYlGn', 
                    vmin=0, 
                    vmax=20
                ), 
                use_container_width=True, 
                hide_index=True,
                key=f"results_{len(moyennes_filtered)}"
            )
            st.info(f"📊 {len(moyennes_filtered)} résultat(s) affiché(s) sur {len(moyennes_data)} total")
        else:
            st.warning("Aucun résultat ne correspond aux filtres sélectionnés")
    
    st.markdown("---")
    
    st.subheader("📄 Génération des Bulletins PDF")
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.info("💡 Générez les bulletins PDF pour tous les étudiants")
    with col2:
        if len(moyennes) > 0 and st.button("🎯 Générer tous les bulletins", type="primary"):
            with st.spinner("Génération en cours..."):
                generator = BulletinGenerator()
                coefficients = {matiere: 1.0 for matiere in df_notes['matiere'].unique()}
                df_notes_copy = df_notes.copy()
                df_notes_copy['coefficient'] = df_notes_copy['matiere'].map(coefficients)
                files = generator.generate_all_bulletins(df_notes_copy, moyennes, indicators)

                if not files:
                    st.error("❌ Aucun bulletin généré.")
                else:
                    st.success(f"✅ {len(files)} bulletin(s) généré(s) avec succès!")
                    st.balloons()

                    for fp in files:
                        try:
                            fp_path = Path(fp)
                            with open(fp_path, "rb") as f:
                                pdf_bytes = f.read()
                            filename = fp_path.name
                            st.download_button(label=f"📥 Télécharger {filename}", data=pdf_bytes, file_name=filename, mime="application/pdf", key=f"download_{filename}")
                        except Exception as e:
                            st.error(f"Erreur lors du téléchargement de {fp}: {e}")
    
    st.markdown("---")
    
    st.subheader("💾 Export des Résultats Globaux")
    st.info("💡 **Pour l'extraction via API Moodle**, utilisez la barre latérale gauche ⬅️")
    
    if len(moyennes) > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            csv = moyennes.to_csv(index=False, encoding='utf-8-sig').encode('utf-8-sig')
            st.download_button(
                label="📥 Exporter CSV (UTF-8)",
                data=csv,
                file_name=f"resultats_etudiants_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                help="Format CSV compatible avec Excel (encodage UTF-8 avec BOM)",
                key="admin_export_csv_main"
            )
        
        with col2:
            try:
                buffer = BytesIO()
                with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                    moyennes.to_excel(writer, index=False, sheet_name='Résultats')
                    if len(df_notes) > 0:
                        df_notes.to_excel(writer, index=False, sheet_name='Notes Détaillées')
                    stats_df = pd.DataFrame({
                        'Indicateur': [
                            'Nombre d\'étudiants',
                            'Moyenne classe',
                            'Taux réussite (%)',
                            'Taux excellence (%)',
                            'Note max',
                            'Note min'
                        ],
                        'Valeur': [
                            indicators['nombre_etudiants'],
                            f"{indicators['moyenne_classe']:.2f}",
                            f"{indicators['taux_reussite']:.1f}",
                            f"{taux_excellence:.1f}",
                            f"{moyennes['moyenne_generale'].max():.2f}",
                            f"{moyennes['moyenne_generale'].min():.2f}"
                        ]
                    })
                    stats_df.to_excel(writer, index=False, sheet_name='Statistiques')
                buffer.seek(0)
                st.download_button(
                    label="📥 Exporter Excel (complet)",
                    data=buffer.getvalue(),
                    file_name=f"resultats_complets_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    help="Fichier Excel avec résultats détaillés + statistiques",
                    key="admin_export_excel_main"
                )
            except Exception as e:
                st.error(f"❌ Erreur export Excel: {str(e)}")
    else:
        st.warning("Aucune donnée à exporter")
    
    # Section Gestion des Utilisateurs
    st.markdown("---")
    render_user_management()
    
    # Section Mise à Jour Automatique (Mode Production seulement)
    if st.session_state.get('production_mode', False):
        st.markdown("---")
        render_auto_update_section()


def render_auto_update_section():
    """Interface de gestion des mises à jour automatiques"""
    st.header("🔄 Mise à Jour Automatique des Notes")
    
    production_mode = st.session_state.get('production_mode', False)
    if not production_mode:
        st.warning("⚠️ Fonctionnalité disponible uniquement en mode Production")
        return
    
    # Initialiser le gestionnaire si nécessaire
    if 'auto_update_manager' not in st.session_state:
        try:
            import sys
            sys.path.insert(0, str(Path(__file__).parent / 'src'))
            from auto_update import AutoUpdateManager
            st.session_state['auto_update_manager'] = AutoUpdateManager()
        except Exception as e:
            st.error(f"❌ Erreur d'initialisation: {str(e)}")
            return
    
    manager = st.session_state['auto_update_manager']
    
    # Tabs pour organiser
    tab1, tab2, tab3 = st.tabs(["⚙️ Configuration", "📊 Statut", "📜 Historique"])
    
    with tab1:
        st.subheader("Configuration de la Synchronisation Automatique")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Paramètres Moodle**")
            
            auto_url = st.text_input(
                "URL Moodle",
                value=st.session_state.get('moodle_url', 'https://moodle.example.com'),
                key="auto_moodle_url"
            )
            
            auto_token = st.text_input(
                "Token d'authentification",
                type="password",
                value=st.session_state.get('moodle_token', ''),
                key="auto_moodle_token"
            )
            
            auto_courses = st.text_input(
                "IDs des cours/UE",
                placeholder="123, 456, 789",
                help="Séparez les IDs par des virgules",
                key="auto_courses"
            )
            
            auto_cohort = st.text_input(
                "Cohorte (optionnel)",
                placeholder="L3-INFO-2024",
                key="auto_cohort"
            )
        
        with col2:
            st.markdown("**Paramètres de Synchronisation**")
            
            update_interval = st.selectbox(
                "Fréquence de mise à jour",
                options=[30, 60, 120, 240, 480, 720, 1440],
                format_func=lambda x: f"Toutes les {x} minutes" if x < 60 else f"Toutes les {x//60} heures",
                index=1,  # Par défaut 60 minutes
                key="update_interval"
            )
            
            auto_enabled = st.checkbox(
                "Activer la mise à jour automatique",
                value=st.session_state.get('auto_update_enabled', False),
                key="auto_enabled_check"
            )
            
            if st.button("💾 Sauvegarder la Configuration", type="primary"):
                # Parser les IDs de cours
                course_ids = None
                if auto_courses.strip():
                    try:
                        course_ids = [int(x.strip()) for x in auto_courses.split(',')]
                    except:
                        st.error("❌ Format invalide pour les IDs de cours")
                        return
                
                # Configurer le gestionnaire
                success = manager.configure_moodle(
                    auto_url,
                    auto_token,
                    course_ids,
                    auto_cohort if auto_cohort.strip() else None
                )
                
                if success:
                    st.session_state['moodle_url'] = auto_url
                    st.session_state['moodle_token'] = auto_token
                    st.session_state['auto_update_enabled'] = auto_enabled
                    st.success("✅ Configuration sauvegardée!")
                    
                    if auto_enabled:
                        # Programmer les mises à jour
                        manager.schedule_updates(update_interval)
                        st.info(f"🔄 Mises à jour programmées toutes les {update_interval} minutes")
                else:
                    st.error("❌ Échec de la configuration")
            
            st.markdown("---")
            
            if st.button("🔄 Mettre à Jour Maintenant", type="secondary"):
                with st.spinner("Mise à jour en cours..."):
                    user_id = st.session_state.get('user_id')
                    result = manager.fetch_and_update(user_id)
                    
                    if result['success']:
                        st.success(f"✅ Mise à jour réussie!")
                        st.metric("Notes importées", result['notes_count'])
                        st.metric("Étudiants traités", result['students_count'])
                        st.metric("Durée", f"{result['duration']:.2f}s")
                        st.rerun()
                    else:
                        st.error(f"❌ Échec: {result.get('error', 'Erreur inconnue')}")
    
    with tab2:
        st.subheader("Statut de la Synchronisation")
        
        last_update = manager.get_last_update_time()
        
        if last_update:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Dernière Mise à Jour", last_update.strftime("%d/%m/%Y"))
                st.caption(last_update.strftime("%H:%M:%S"))
            
            with col2:
                auto_enabled = st.session_state.get('auto_update_enabled', False)
                status = "🟢 Activé" if auto_enabled else "🔴 Désactivé"
                st.metric("Statut Auto-Update", status)
            
            with col3:
                history = manager.get_update_history(1)
                if history:
                    st.metric("Dernière Durée", f"{history[0]['duration']:.2f}s")
            
            # Graphique de l'historique
            history = manager.get_update_history(20)
            if history:
                df_history = pd.DataFrame(history)
                
                st.markdown("#### 📈 Évolution des Mises à Jour")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # Graphique du nombre de notes
                    import plotly.express as px
                    fig1 = px.line(
                        df_history,
                        x='timestamp',
                        y='notes_count',
                        title="Nombre de notes par mise à jour",
                        markers=True
                    )
                    st.plotly_chart(fig1, use_container_width=True)
                
                with col2:
                    # Graphique de la durée
                    fig2 = px.line(
                        df_history,
                        x='timestamp',
                        y='duration',
                        title="Durée des mises à jour (secondes)",
                        markers=True
                    )
                    st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("ℹ️ Aucune mise à jour effectuée pour le moment")
            st.markdown("""
            **Pour démarrer:**
            1. Configurez les paramètres Moodle dans l'onglet Configuration
            2. Testez la connexion
            3. Lancez une première mise à jour manuelle
            4. Activez la mise à jour automatique si souhaité
            """)
    
    with tab3:
        st.subheader("Historique des Mises à Jour")
        
        history = manager.get_update_history(50)
        
        if history:
            df_history = pd.DataFrame(history)
            
            # Formater pour l'affichage
            df_display = df_history.copy()
            df_display['timestamp'] = pd.to_datetime(df_display['timestamp']).dt.strftime('%d/%m/%Y %H:%M:%S')
            df_display['duration'] = df_display['duration'].apply(lambda x: f"{x:.2f}s")
            df_display = df_display.rename(columns={
                'timestamp': 'Date/Heure',
                'notes_count': 'Notes',
                'students_count': 'Étudiants',
                'courses_count': 'Cours/UE',
                'duration': 'Durée',
                'success': 'Succès'
            })
            
            st.dataframe(df_display, use_container_width=True, hide_index=True)
            
            # Bouton d'export
            if st.button("📥 Exporter l'Historique (CSV)"):
                if manager.export_update_log():
                    st.success("✅ Historique exporté vers data/update_log.csv")
                else:
                    st.error("❌ Erreur lors de l'export")
        else:
            st.info("ℹ️ Aucune mise à jour dans l'historique")


def render_user_management():
    """Interface de gestion des utilisateurs pour l'administrateur"""
    st.header("👥 Gestion des Utilisateurs")
    
    production_mode = st.session_state.get('production_mode', False)
    db_instance = st.session_state.get('db_instance')
    
    # Afficher le mode actuel
    if production_mode:
        st.info("🚀 Mode Production - Base de données SQLite")
    else:
        st.info("🔧 Mode Développement - Authentification mémoire")
    
    # En mode développement, utiliser auth_manager au lieu de db_instance
    if not production_mode:
        # Importer l'auth_manager depuis main.py
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent / 'src'))
        try:
            from auth import AuthManager
            auth_manager = AuthManager()
        except:
            st.error("❌ Impossible de charger le gestionnaire d'authentification")
            return
    else:
        auth_manager = None
        if not db_instance:
            st.warning("⚠️ Base de données non disponible")
            return
    
    # Tabs pour organiser la gestion
    tab1, tab2, tab3 = st.tabs(["📋 Liste des Utilisateurs", "➕ Ajouter un Utilisateur", "📊 Statistiques"])
    
    with tab1:
        st.subheader("Liste des Utilisateurs Enregistrés")
        
        # Filtres
        col1, col2, col3 = st.columns(3)
        with col1:
            filter_role = st.selectbox("Filtrer par rôle", ["Tous", "Administrateur", "Enseignant", "Étudiant"])
        with col2:
            if production_mode:
                filter_status = st.selectbox("Filtrer par statut", ["Tous", "Actif", "Inactif"])
            else:
                filter_status = "Tous"  # Pas de statut en mode dev
        with col3:
            search_user = st.text_input("🔍 Rechercher un utilisateur", "")
        
        # Récupérer tous les utilisateurs
        try:
            all_users = []
            
            if production_mode:
                # Mode Production - SQLite
                role_map = {
                    "Administrateur": "admin",
                    "Enseignant": "enseignant",
                    "Étudiant": "etudiant"
                }
                
                if filter_role == "Tous":
                    for role in ["admin", "enseignant", "etudiant"]:
                        users = db_instance.list_users_by_role(role)
                        all_users.extend(users)
                else:
                    all_users = db_instance.list_users_by_role(role_map[filter_role])
            else:
                # Mode Développement - AuthManager
                if filter_role == "Tous":
                    for role in ["Administrateur", "Enseignant", "Étudiant"]:
                        users = auth_manager.list_users_by_role(role)
                        # Ajouter un ID fictif pour la compatibilité
                        for i, u in enumerate(users):
                            u['id'] = i + 1
                            u['actif'] = True  # Tous actifs en mode dev
                            u['date_creation'] = '-'
                        all_users.extend(users)
                else:
                    users = auth_manager.list_users_by_role(filter_role)
                    for i, u in enumerate(users):
                        u['id'] = i + 1
                        u['actif'] = True
                        u['date_creation'] = '-'
                    all_users = users
            
            if all_users:
                # Créer un DataFrame pour l'affichage
                users_data = []
                for user in all_users:
                    # Gérer les deux formats de rôle (production vs dev)
                    user_role = user.get('role', 'etudiant')
                    if production_mode:
                        role_display = {
                            'admin': '👨‍💼 Administrateur',
                            'enseignant': '👨‍🏫 Enseignant',
                            'etudiant': '🎓 Étudiant'
                        }.get(user_role, '🎓 Étudiant')
                    else:
                        role_display = {
                            'Administrateur': '👨‍💼 Administrateur',
                            'Enseignant': '👨‍🏫 Enseignant',
                            'Étudiant': '🎓 Étudiant'
                        }.get(user_role, '🎓 Étudiant')
                    
                    user_data = {
                        'ID': user.get('id', 0),
                        'Nom d\'utilisateur': user['username'],
                        'Nom': user['nom'],
                        'Prénom': user.get('prenom', '-'),
                        'Email': user.get('email', '-'),
                        'Rôle': role_display
                    }
                    
                    # Ajouter statut et date seulement en production
                    if production_mode:
                        user_data['Statut'] = '✅ Actif' if user.get('actif', True) else '❌ Inactif'
                        date_creation = user.get('date_creation', '-')
                        user_data['Date création'] = date_creation[:10] if date_creation and date_creation != '-' else '-'
                    
                    users_data.append(user_data)
                
                df_users = pd.DataFrame(users_data)
                
                # Appliquer les filtres (seulement en mode production)
                if production_mode:
                    if filter_status == "Actif":
                        df_users = df_users[df_users['Statut'] == '✅ Actif']
                    elif filter_status == "Inactif":
                        df_users = df_users[df_users['Statut'] == '❌ Inactif']
                
                if search_user:
                    mask = df_users.apply(lambda row: search_user.lower() in str(row).lower(), axis=1)
                    df_users = df_users[mask]
                
                # Afficher le tableau
                st.dataframe(df_users, use_container_width=True, hide_index=True)
                st.info(f"📊 {len(df_users)} utilisateur(s) affiché(s) sur {len(users_data)} total")
                
                # Actions sur les utilisateurs
                st.markdown("#### Statistiques par Rôle")
                col1, col2, col3 = st.columns(3)
                
                if production_mode:
                    with col1:
                        st.metric("👨‍💼 Administrateurs", len([u for u in all_users if u.get('role') == 'admin']))
                    with col2:
                        st.metric("👨‍🏫 Enseignants", len([u for u in all_users if u.get('role') == 'enseignant']))
                    with col3:
                        st.metric("🎓 Étudiants", len([u for u in all_users if u.get('role') == 'etudiant']))
                else:
                    with col1:
                        st.metric("👨‍💼 Administrateurs", len([u for u in all_users if u.get('role') == 'Administrateur']))
                    with col2:
                        st.metric("👨‍🏫 Enseignants", len([u for u in all_users if u.get('role') == 'Enseignant']))
                    with col3:
                        st.metric("🎓 Étudiants", len([u for u in all_users if u.get('role') == 'Étudiant']))
            else:
                st.warning("⚠️ Aucun utilisateur trouvé")
                
        except Exception as e:
            st.error(f"❌ Erreur lors du chargement des utilisateurs: {str(e)}")
    
    with tab2:
        col_title1, col_title2 = st.columns([1, 1])
        with col_title1:
            st.subheader("Ajouter un Nouvel Utilisateur")
        with col_title2:
            st.subheader("Supprimer un Utilisateur")
        
        if not production_mode:
            st.warning("⚠️ En mode développement, les utilisateurs ajoutés ne sont pas persistants. Ils seront perdus au redémarrage de l'application.")
        
        col_add, col_delete = st.columns([1, 1])
        
        with col_add:
            with st.form("add_user_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    new_username = st.text_input("Nom d'utilisateur *", placeholder="ex: jdupont")
                    new_nom = st.text_input("Nom *", placeholder="ex: Dupont")
                    new_prenom = st.text_input("Prénom", placeholder="ex: Jean")
                
                with col2:
                    new_email = st.text_input("Email", placeholder="ex: jean.dupont@ecole.fr")
                    new_role = st.selectbox("Rôle *", ["Étudiant", "Enseignant", "Administrateur"])
                    new_password = st.text_input("Mot de passe *", type="password", placeholder="Min 6 caractères")
                
                if production_mode:
                    new_actif = st.checkbox("Compte actif", value=True)
                else:
                    new_actif = True  # Toujours actif en mode dev
                
                submitted = st.form_submit_button("➕ Créer l'utilisateur", type="primary")
                
                if submitted:
                    # Validation
                    errors = []
                    if not new_username or len(new_username) < 3:
                        errors.append("Le nom d'utilisateur doit faire au moins 3 caractères")
                    if not new_nom:
                        errors.append("Le nom est obligatoire")
                    if not new_password or len(new_password) < 6:
                        errors.append("Le mot de passe doit faire au moins 6 caractères")
                    
                    if errors:
                        for error in errors:
                            st.error(f"❌ {error}")
                    else:
                        try:
                            if production_mode:
                                # Mode Production - SQLite avec hash
                                import hashlib
                                password_hash = hashlib.sha256(new_password.encode()).hexdigest()
                                
                                role_value = {
                                    "Administrateur": "admin",
                                    "Enseignant": "enseignant",
                                    "Étudiant": "etudiant"
                                }[new_role]
                                
                                success = db_instance.add_user(
                                    username=new_username,
                                    password_hash=password_hash,
                                    nom=new_nom,
                                    prenom=new_prenom,
                                    email=new_email,
                                    role=role_value,
                                    actif=new_actif
                                )
                            else:
                                # Mode Développement - AuthManager sans hash
                                success = auth_manager.add_user(
                                    username=new_username,
                                    password=new_password,  # Pas de hash en dev
                                    role=new_role,
                                    nom=new_nom,
                                    prenom=new_prenom,
                                    email=new_email
                                )
                            
                            if success:
                                st.success(f"✅ Utilisateur {new_username} créé avec succès!")
                                st.balloons()
                                st.info("💡 L'utilisateur peut maintenant se connecter avec ses identifiants")
                                st.info("🔄 Rafraîchissez la page (F5) pour voir les mises à jour dans les statistiques")
                            else:
                                st.error("❌ Cet utilisateur existe déjà")
                        except Exception as e:
                            st.error(f"❌ Erreur lors de la création: {str(e)}")
        
        with col_delete:
            with st.form("delete_user_form"):
                # Récupérer la liste des utilisateurs pour la sélection
                try:
                    delete_users_list = []
                    if production_mode:
                        for role in ["admin", "enseignant", "etudiant"]:
                            users = db_instance.list_users_by_role(role)
                            if users:
                                delete_users_list.extend(users)
                    else:
                        for role in ["Administrateur", "Enseignant", "Étudiant"]:
                            users = auth_manager.list_users_by_role(role)
                            if users:
                                delete_users_list.extend(users)
                    
                    if delete_users_list:
                        user_options = {f"{u.get('username')} ({u.get('nom')})": u.get('username') for u in delete_users_list}
                        selected_user_display = st.selectbox("Sélectionner l'utilisateur à supprimer", options=list(user_options.keys()))
                        selected_username = user_options[selected_user_display]
                        
                        delete_confirm = st.checkbox("Je confirme la suppression")
                        delete_submitted = st.form_submit_button("🗑️ Supprimer l'utilisateur", type="secondary")
                        
                        if delete_submitted:
                            if delete_confirm:
                                try:
                                    if production_mode:
                                        success = db_instance.delete_user(selected_username)
                                    else:
                                        success = auth_manager.delete_user(selected_username)
                                    
                                    if success:
                                        st.success(f"✅ Utilisateur {selected_username} supprimé avec succès!")
                                        st.info("🔄 Rafraîchissez la page pour voir les changements")
                                        if not production_mode:
                                            st.warning("⚠️ En mode développement, la suppression n'est pas persistante")
                                    else:
                                        st.error("❌ Erreur lors de la suppression")
                                except Exception as e:
                                    st.error(f"❌ Erreur: {str(e)}")
                            else:
                                st.error("❌ Veuillez cocher la case de confirmation")
                    else:
                        st.info("Aucun utilisateur à supprimer")
                        st.form_submit_button("🗑️ Supprimer", disabled=True)
                except Exception as e:
                    st.error(f"❌ Erreur: {str(e)}")
                    st.form_submit_button("🗑️ Supprimer", disabled=True)
        
        st.markdown("---")
        st.info("""
        **ℹ️ Informations importantes:**
        - Les champs marqués d'un * sont obligatoires
        - Le nom d'utilisateur doit être unique
        - Le mot de passe doit faire au moins 6 caractères
        - Les étudiants doivent avoir un nom correspondant aux données importées
        """)
    
    with tab3:
        col_header1, col_header2 = st.columns([3, 1])
        with col_header1:
            st.subheader("📊 Statistiques des Utilisateurs")
        with col_header2:
            if st.button("🔄 Rafraîchir", key="refresh_stats"):
                st.rerun()
        
        try:
            # Récupérer tous les utilisateurs pour les stats
            all_users = []
            
            if production_mode:
                try:
                    for role in ["admin", "enseignant", "etudiant"]:
                        users = db_instance.list_users_by_role(role)
                        if users:
                            all_users.extend(users)
                except Exception as e:
                    st.error(f"❌ Erreur lors de la récupération des utilisateurs en production: {str(e)}")
                    return
            else:
                try:
                    for role in ["Administrateur", "Enseignant", "Étudiant"]:
                        users = auth_manager.list_users_by_role(role)
                        if users:
                            # Ajouter des infos de compatibilité
                            for u in users:
                                u['actif'] = True
                            all_users.extend(users)
                except Exception as e:
                    st.error(f"❌ Erreur lors de la récupération des utilisateurs en développement: {str(e)}")
                    return
            
            if all_users and len(all_users) > 0:
                col1, col2, col3 = st.columns(3)
                
                # Compter les rôles selon le mode avec gestion d'erreur
                try:
                    if production_mode:
                        nb_admins = len([u for u in all_users if u.get('role') == 'admin'])
                        nb_enseignants = len([u for u in all_users if u.get('role') == 'enseignant'])
                        nb_etudiants = len([u for u in all_users if u.get('role') == 'etudiant'])
                        nb_actifs = len([u for u in all_users if u.get('actif', True)])
                        nb_inactifs = len([u for u in all_users if not u.get('actif', True)])
                        
                        # Debug : Afficher tous les rôles uniques
                        unique_roles = set([u.get('role', 'N/A') for u in all_users])
                        if 'N/A' in unique_roles or len(unique_roles) == 1:
                            st.warning(f"⚠️ Rôles détectés dans la base: {unique_roles}")
                    else:
                        nb_admins = len([u for u in all_users if u.get('role') == 'Administrateur'])
                        nb_enseignants = len([u for u in all_users if u.get('role') == 'Enseignant'])
                        nb_etudiants = len([u for u in all_users if u.get('role') == 'Étudiant'])
                        nb_actifs = len(all_users)  # Tous actifs en mode dev
                        nb_inactifs = 0
                except Exception as e:
                    st.error(f"❌ Erreur lors du comptage des rôles: {str(e)}")
                    st.write("Debug - Exemple d'utilisateur:", all_users[0] if all_users else "Aucun")
                    return
                
                with col1:
                    st.metric("Total Utilisateurs", len(all_users))
                    st.metric("Utilisateurs Actifs", nb_actifs)
                
                with col2:
                    st.metric("Administrateurs", nb_admins)
                    st.metric("Enseignants", nb_enseignants)
                
                with col3:
                    st.metric("Étudiants", nb_etudiants)
                    if production_mode:
                        st.metric("Utilisateurs Inactifs", nb_inactifs)
                
                # Dernières créations (seulement en production)
                try:
                    if production_mode:
                        st.markdown("#### 👤 Derniers Utilisateurs Créés")
                        recent_users = sorted(all_users, key=lambda x: x.get('date_creation', ''), reverse=True)[:5]
                        if recent_users:
                            for user in recent_users:
                                role_icon = {'admin': '👨‍💼', 'enseignant': '👨‍🏫', 'etudiant': '🎓'}.get(user.get('role'), '👤')
                                date_str = user.get('date_creation', 'Date inconnue')
                                if date_str and date_str != 'Date inconnue':
                                    date_str = date_str[:10] if len(date_str) >= 10 else date_str
                                st.write(f"{role_icon} **{user.get('nom', 'Inconnu')}** (@{user.get('username', 'N/A')}) - {date_str}")
                        else:
                            st.info("Aucun utilisateur récent à afficher")
                    else:
                        st.markdown("#### 👥 Tous les Utilisateurs")
                        display_users = all_users[:10]  # Afficher les 10 premiers
                        if display_users:
                            for user in display_users:
                                role_icon = {'Administrateur': '👨‍💼', 'Enseignant': '👨‍🏫', 'Étudiant': '🎓'}.get(user.get('role'), '👤')
                                st.write(f"{role_icon} **{user.get('nom', 'Inconnu')}** (@{user.get('username', 'N/A')})")
                        else:
                            st.info("Aucun utilisateur à afficher")
                except Exception as e:
                    st.warning(f"⚠️ Erreur lors de l'affichage de la liste des utilisateurs: {str(e)}")
            else:
                st.info("Aucun utilisateur dans la base de données")
                
        except Exception as e:
            st.error(f"❌ Erreur lors du chargement des statistiques: {str(e)}")
            import traceback
            st.code(traceback.format_exc())


def dashboard_enseignant(df_notes, moyennes, indicators, subject_avg, enseignant_id=None):
    """Tableau de bord enseignant - Vue de tous les étudiants"""
    col_header1, col_header2 = st.columns([4, 1])
    with col_header1:
        st.title("👨‍🏫 Tableau de Bord Enseignant")
        st.markdown(f"### Bienvenue, {enseignant_id or 'Enseignant'}")
    with col_header2:
        if st.button("🔄 Rafraîchir", key="teacher_refresh", help="Recharge les données depuis la base de données"):
            st.session_state['force_db_reload'] = True
            st.rerun()
    
    # Afficher et gérer le mode d'extraction configuré par l'admin
    extraction_mode = st.session_state.get('extraction_mode', 'fichiers')
    
    st.markdown("---")
    
    col_mode1, col_mode2 = st.columns([2, 1])
    with col_mode1:
        if extraction_mode == 'api':
            st.info("🌐 **Mode API Moodle** : Données extraites automatiquement depuis Moodle")
            st.caption("_Configuration gérée par l'administrateur_")
        else:
            st.info("📁 **Mode Fichiers Locaux** : Données chargées depuis fichiers CSV/Excel")
            st.caption("_Fichiers disponibles configurés par l'administrateur_")
    
    with col_mode2:
        # Option de sélection de fichier en mode fichiers locaux
        if extraction_mode == 'fichiers':
            with st.expander("📂 Changer de Fichier"):
                data_folder = Path("data")
                if data_folder.exists():
                    files = list(data_folder.glob("*.csv")) + list(data_folder.glob("*.xlsx"))
                    
                    if files:
                        selected_file = st.selectbox(
                            "Fichier",
                            options=[f.name for f in files],
                            key="teacher_file_select"
                        )
                        
                        if st.button("📥 Charger", key="teacher_load"):
                            st.session_state['teacher_selected_file'] = str(data_folder / selected_file)
                            st.success(f"✅ {selected_file} sélectionné")
                            st.info("Rafraîchissez la page pour voir les nouvelles données")
                    else:
                        st.warning("Aucun fichier disponible")
                else:
                    st.error("Dossier data/ non accessible")
    
    st.markdown("---")
    
    
    # Calcul du taux d'excellence
    taux_excellence = 0
    nb_difficulte = 0
    if len(moyennes) > 0 and 'moyenne_generale' in moyennes.columns:
        nb_excellence = len(moyennes[moyennes['moyenne_generale'] >= 16])
        taux_excellence = (nb_excellence / len(moyennes) * 100) if len(moyennes) > 0 else 0
        nb_difficulte = len(moyennes[moyennes['moyenne_generale'] < 10])
    
    st.header("📊 Vue d'Ensemble de la Classe")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        render_metric_card("Mes Étudiants", indicators['nombre_etudiants'], "👥")
    with col2:
        render_metric_card("Moyenne Classe", f"{indicators['moyenne_classe']:.2f}/20", "📈")
    with col3:
        render_metric_card("Taux Réussite", f"{indicators['taux_reussite']:.1f}%", "✅")
    with col4:
        render_metric_card("Taux Excellence", f"{taux_excellence:.1f}%", "🏆")
    with col5:
        render_metric_card("En Difficulté", nb_difficulte, "⚠")
    
    st.markdown("---")
    
    st.header("📈 Statistiques Complémentaires")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if len(moyennes) > 0 and 'moyenne_generale' in moyennes.columns:
            st.metric("Note Maximale", f"{moyennes['moyenne_generale'].max():.2f}/20")
    with col2:
        if len(moyennes) > 0 and 'moyenne_generale' in moyennes.columns:
            st.metric("Note Minimale", f"{moyennes['moyenne_generale'].min():.2f}/20")
    with col3:
        if len(moyennes) > 0 and 'moyenne_generale' in moyennes.columns:
            st.metric("Médiane", f"{moyennes['moyenne_generale'].median():.2f}/20")
    with col4:
        if len(moyennes) > 0 and 'moyenne_generale' in moyennes.columns:
            st.metric("Écart-type", f"{moyennes['moyenne_generale'].std():.2f}")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Distribution des Notes")
        if len(moyennes) > 0 and 'moyenne_generale' in moyennes.columns:
            fig = px.histogram(moyennes, x='moyenne_generale', nbins=20, color_discrete_sequence=['#667eea'])
            fig.add_vline(x=10, line_dash="dash", line_color="red")
            fig.update_layout(xaxis_title="Moyenne", yaxis_title="Nombre d'étudiants", showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🎯 Progression par Mention")
        if len(moyennes) > 0 and 'mention' in moyennes.columns:
            mention_counts = moyennes['mention'].value_counts()
            fig = px.bar(x=mention_counts.index, y=mention_counts.values, color=mention_counts.values, color_continuous_scale='Blues')
            fig.update_layout(xaxis_title="Mention", yaxis_title="Nombre d'étudiants", showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    st.subheader("📚 Performance par Matière")
    if len(df_notes) > 0 and 'matiere' in df_notes.columns:
        subject_means = df_notes.groupby('matiere')['note'].mean().sort_values(ascending=False)
        fig = go.Figure(data=[go.Bar(x=subject_means.index, y=subject_means.values, marker_color=subject_means.values, marker_colorscale='Viridis', text=[f"{v:.2f}" for v in subject_means.values], textposition='outside')])
        fig.add_hline(y=10, line_dash="dash", line_color="red", annotation_text="Seuil de réussite")
        fig.update_layout(xaxis_title="Matière", yaxis_title="Moyenne", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    st.subheader("📋 Liste des Étudiants")
    if len(moyennes) > 0:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            sort_by = st.selectbox("Trier par", ["Moyenne (décroissant)", "Moyenne (croissant)", "Nom (A-Z)", "Nom (Z-A)"])
        with col2:
            filter_status = st.multiselect("Filtrer par statut", options=moyennes['statut'].unique() if 'statut' in moyennes.columns else [], default=moyennes['statut'].unique() if 'statut' in moyennes.columns else [])
        with col3:
            search = st.text_input("🔍 Rechercher", "")
        
        moyennes_filtered = moyennes.copy()
        if filter_status and 'statut' in moyennes.columns:
            moyennes_filtered = moyennes_filtered[moyennes_filtered['statut'].isin(filter_status)]
        if search:
            moyennes_filtered = moyennes_filtered[moyennes_filtered['etudiant'].str.contains(search, case=False, na=False)]
        
        if "Moyenne (décroissant)" in sort_by:
            moyennes_filtered = moyennes_filtered.sort_values('moyenne_generale', ascending=False)
        elif "Moyenne (croissant)" in sort_by:
            moyennes_filtered = moyennes_filtered.sort_values('moyenne_generale', ascending=True)
        elif "Nom (A-Z)" in sort_by:
            moyennes_filtered = moyennes_filtered.sort_values('etudiant', ascending=True)
        else:
            moyennes_filtered = moyennes_filtered.sort_values('etudiant', ascending=False)
        
        st.dataframe(moyennes_filtered.style.background_gradient(subset=['moyenne_generale'], cmap='RdYlGn', vmin=0, vmax=20), use_container_width=True, hide_index=True)
        st.info(f"📊 {len(moyennes_filtered)} étudiant(s) affiché(s)")
    
    st.markdown("---")
    
    st.subheader("⚠ Étudiants Nécessitant une Attention")
    if len(moyennes) > 0 and 'moyenne_generale' in moyennes.columns:
        etudiants_difficulte = moyennes[moyennes['moyenne_generale'] < 10].sort_values('moyenne_generale')
        if len(etudiants_difficulte) > 0:
            st.warning(f"🚨 {len(etudiants_difficulte)} étudiant(s) en dessous de la moyenne")
            st.dataframe(etudiants_difficulte[['etudiant', 'moyenne_generale', 'statut']], use_container_width=True, hide_index=True)
        else:
            st.success("✅ Tous les étudiants ont la moyenne !")
    
    st.markdown("---")
    
    st.subheader("💾 Export des Résultats")
    if len(moyennes) > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            csv = moyennes.to_csv(index=False, encoding='utf-8-sig').encode('utf-8-sig')
            st.download_button(label="📥 Exporter CSV", data=csv, file_name=f"resultats_classe_{datetime.now().strftime('%Y%m%d')}.csv", mime="text/csv")
        
        with col2:
            try:
                buffer = BytesIO()
                with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                    moyennes.to_excel(writer, index=False, sheet_name='Résultats')
                st.download_button(label="📥 Exporter Excel", data=buffer.getvalue(), file_name=f"resultats_classe_{datetime.now().strftime('%Y%m%d')}.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
            except Exception as e:
                st.error(f"❌ Erreur export Excel: {str(e)}")
    
    st.markdown("---")
    
    # Section génération de bulletins PDF pour enseignants
    st.subheader("📄 Génération des Bulletins PDF")
    st.info("💡 Générez les bulletins PDF pour tous vos étudiants")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown("**Bulletins Globaux** : Créez les bulletins pour toute la classe en un clic")
    with col2:
        if st.button("🎯 Générer Tous les Bulletins", type="primary", key="teacher_gen_bulletins"):
            with st.spinner("Génération des bulletins en cours..."):
                try:
                    generator = BulletinGenerator()
                    coefficients = {matiere: 1.0 for matiere in df_notes['matiere'].unique()}
                    df_notes_copy = df_notes.copy()
                    df_notes_copy['coefficient'] = df_notes_copy['matiere'].map(coefficients)
                    files = generator.generate_all_bulletins(df_notes_copy, moyennes, indicators)
                    
                    if not files:
                        st.error("❌ Aucun bulletin généré.")
                    else:
                        st.success(f"✅ {len(files)} bulletin(s) généré(s) avec succès!")
                        st.balloons()
                        
                        # Afficher les bulletins pour téléchargement
                        st.markdown("#### 📥 Télécharger les Bulletins")
                        for i, fp in enumerate(files[:10]):  # Limiter l'affichage à 10
                            try:
                                fp_path = Path(fp)
                                with open(fp_path, "rb") as f:
                                    pdf_bytes = f.read()
                                filename = fp_path.name
                                st.download_button(
                                    label=f"📥 {filename}", 
                                    data=pdf_bytes, 
                                    file_name=filename, 
                                    mime="application/pdf", 
                                    key=f"teacher_download_{i}_{filename}"
                                )
                            except Exception as e:
                                st.error(f"Erreur téléchargement {fp}: {e}")
                        
                        if len(files) > 10:
                            st.info(f"💡 {len(files) - 10} autres bulletins disponibles dans le dossier output/")
                except Exception as e:
                    st.error(f"❌ Erreur: {str(e)}")
                    import traceback
                    with st.expander("Détails de l'erreur"):
                        st.code(traceback.format_exc())

def dashboard_etudiant(df_notes, moyennes, indicators, etudiant_nom):
    """Tableau de bord étudiant - Vue personnelle"""
    
    # Contenu principal
    col_header1, col_header2 = st.columns([4, 1])
    with col_header1:
        st.title("🎓 Mon Espace Étudiant")
        st.markdown(f"### Bienvenue, {etudiant_nom}")
    with col_header2:
        if st.button("🔄 Rafraîchir", key="student_refresh", help="Actualise vos données depuis la base de données"):
            st.session_state['force_db_reload'] = True
            st.rerun()
    
    st.markdown("---")
    
    # Recherche flexible de l'étudiant (nom complet ou partiel)
    etudiant_data = moyennes[moyennes['etudiant'].str.contains(etudiant_nom, case=False, na=False)]
    
    if len(etudiant_data) == 0:
        # Essayer une recherche plus large
        nom_parts = etudiant_nom.split()
        for part in nom_parts:
            if len(part) > 2:  # Au moins 3 caractères
                etudiant_data = moyennes[moyennes['etudiant'].str.contains(part, case=False, na=False)]
                if len(etudiant_data) > 0:
                    break
    
    if len(etudiant_data) == 0:
        st.error(f"❌ Aucune correspondance trouvée pour: {etudiant_nom}")
        st.warning("⚠️ Votre nom n'a pas été trouvé automatiquement dans les données")
        st.info("💡 **Solutions possibles:**")
        st.markdown("""
        - Vérifiez que des données ont été importées par l'administrateur
        - Votre nom doit correspondre exactement aux données importées
        - Contactez l'administrateur pour associer votre compte aux données
        """)
        
        # Afficher les étudiants disponibles pour debug
        if len(moyennes) > 0:
            with st.expander("🔍 Liste des étudiants dans le système"):
                st.dataframe(moyennes[['etudiant', 'moyenne_generale', 'mention']].head(10))
        return
    
    etudiant_info = etudiant_data.iloc[0]
    notes_etudiant = df_notes[df_notes['etudiant'] == etudiant_nom]
    
    st.header("📋 Mon Profil")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        render_metric_card("Ma Moyenne", f"{etudiant_info['moyenne_generale']:.2f}/20", "📊")
    with col2:
        render_metric_card("Mon Statut", etudiant_info['statut'], "✅" if etudiant_info['statut'] == "Admis" else "❌")
    with col3:
        render_metric_card("Ma Mention", etudiant_info['mention'], "🏆")
    with col4:
        rang = (moyennes['moyenne_generale'] > etudiant_info['moyenne_generale']).sum() + 1
        render_metric_card("Mon Classement", f"{rang}/{len(moyennes)}", "🎯")
    
    st.markdown("---")
    
    st.header("📊 Ma Performance vs Classe")
    col1, col2 = st.columns(2)
    
    with col1:
        comparison_data = pd.DataFrame({'Catégorie': ['Ma Moyenne', 'Moyenne Classe'], 'Note': [etudiant_info['moyenne_generale'], indicators['moyenne_classe']]})
        fig = go.Figure(data=[go.Bar(x=comparison_data['Catégorie'], y=comparison_data['Note'], marker_color=['#667eea', '#764ba2'], text=[f"{v:.2f}" for v in comparison_data['Note']], textposition='outside')])
        fig.add_hline(y=10, line_dash="dash", line_color="red", annotation_text="Seuil de réussite")
        fig.update_layout(title="Comparaison de ma moyenne", yaxis_title="Note", showlegend=False, yaxis=dict(range=[0, 20]))
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = go.Figure()
        fig.add_trace(go.Histogram(x=moyennes['moyenne_generale'], nbinsx=20, name='Distribution classe', marker_color='lightblue', opacity=0.7))
        fig.add_vline(x=etudiant_info['moyenne_generale'], line_dash="solid", line_color="red", line_width=3, annotation_text="Ma position")
        fig.update_layout(title="Ma position dans la classe", xaxis_title="Moyenne", yaxis_title="Nombre d'étudiants")
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    st.header("📚 Mes Notes par Matière")
    if len(notes_etudiant) > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            fig = go.Figure(data=[go.Bar(x=notes_etudiant['matiere'], y=notes_etudiant['note'], marker_color=notes_etudiant['note'], marker_colorscale='RdYlGn', marker_cmin=0, marker_cmax=20, text=[f"{v:.2f}" for v in notes_etudiant['note']], textposition='outside')])
            fig.add_hline(y=10, line_dash="dash", line_color="red")
            fig.update_layout(title="Mes notes par matière", xaxis_title="Matière", yaxis_title="Note", showlegend=False, yaxis=dict(range=[0, 22]))
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            categories = notes_etudiant['matiere'].tolist()
            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(r=notes_etudiant['note'].tolist(), theta=categories, fill='toself', name='Mes notes', line_color='#667eea'))
            moyennes_matieres = []
            for matiere in categories:
                moy = df_notes[df_notes['matiere'] == matiere]['note'].mean()
                moyennes_matieres.append(moy)
            fig.add_trace(go.Scatterpolar(r=moyennes_matieres, theta=categories, fill='toself', name='Moyenne classe', line_color='#764ba2', opacity=0.6))
            fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 20])), title="Comparaison de mes performances", showlegend=True)
            st.plotly_chart(fig, use_container_width=True)
        
        st.subheader("📋 Détail de Mes Notes")
        notes_detail = notes_etudiant.copy()
        notes_detail['Moyenne Classe'] = notes_detail['matiere'].apply(lambda m: df_notes[df_notes['matiere'] == m]['note'].mean())
        notes_detail['Écart'] = notes_detail['note'] - notes_detail['Moyenne Classe']
        notes_detail['Performance'] = notes_detail['Écart'].apply(lambda x: '🔥 Au-dessus' if x > 0 else ('📉 En-dessous' if x < 0 else '➡ Égale'))
        display_cols = {'matiere': 'Matière', 'note': 'Ma Note', 'Moyenne Classe': 'Moy. Classe', 'Écart': 'Écart', 'Performance': 'Position'}
        notes_display = notes_detail[list(display_cols.keys())].rename(columns=display_cols)
        notes_display['Ma Note'] = notes_display['Ma Note'].apply(lambda x: f"{x:.2f}")
        notes_display['Moy. Classe'] = notes_display['Moy. Classe'].apply(lambda x: f"{x:.2f}")
        notes_display['Écart'] = notes_display['Écart'].apply(lambda x: f"+{x:.2f}" if x > 0 else f"{x:.2f}")
        st.dataframe(notes_display.style.apply(lambda row: ['background-color: #90EE90; color: #000000; font-weight: bold' if 'Au-dessus' in str(row['Position']) else 'background-color: #FFB6C1; color: #000000; font-weight: bold' if 'En-dessous' in str(row['Position']) else '' for _ in row], axis=1), use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    st.header("💪 Analyse de Mes Performances")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("✅ Mes Points Forts")
        notes_au_dessus = notes_detail[notes_detail['Écart'] > 0].sort_values('Écart', ascending=False)
        if len(notes_au_dessus) > 0:
            for idx, row in notes_au_dessus.iterrows():
                st.success(f"{row['matiere']}: {row['note']:.2f}/20 (+{row['Écart']:.2f} vs classe)")
        else:
            st.info("Continuez vos efforts pour dépasser les moyennes de classe !")
    
    with col2:
        st.subheader("📈 Axes d'Amélioration")
        notes_en_dessous = notes_detail[notes_detail['Écart'] < 0].sort_values('Écart')
        if len(notes_en_dessous) > 0:
            for idx, row in notes_en_dessous.iterrows():
                st.warning(f"{row['matiere']}: {row['note']:.2f}/20 ({row['Écart']:.2f} vs classe)")
        else:
            st.success("🎉 Excellent ! Vous êtes au-dessus ou égal à la moyenne dans toutes les matières !")
    
    st.markdown("---")
    
    st.header("📊 Mes Statistiques")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Meilleure Note", f"{notes_etudiant['note'].max():.2f}/20")
    with col2:
        st.metric("Note la Plus Faible", f"{notes_etudiant['note'].min():.2f}/20")
    with col3:
        nb_au_dessus_10 = len(notes_etudiant[notes_etudiant['note'] >= 10])
        st.metric("Matières Réussies", f"{nb_au_dessus_10}/{len(notes_etudiant)}")
    with col4:
        nb_au_dessus_16 = len(notes_etudiant[notes_etudiant['note'] >= 16])
        st.metric("Notes d'Excellence", nb_au_dessus_16)
    
    st.markdown("---")
    
    st.header("📄 Mon Bulletin")
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.info("💡 Téléchargez votre bulletin individuel au format PDF")
    with col2:
        if st.button("📥 Télécharger Mon Bulletin", type="primary"):
            with st.spinner("Génération de votre bulletin..."):
                try:
                    generator = BulletinGenerator()
                    coefficients = {matiere: 1.0 for matiere in df_notes['matiere'].unique()}
                    df_notes_copy = df_notes.copy()
                    df_notes_copy['coefficient'] = df_notes_copy['matiere'].map(coefficients)
                    
                    filename_pdf = generator.generate_bulletin(
                        etudiant=etudiant_nom,
                        notes_detail=df_notes_copy[df_notes_copy['etudiant'] == etudiant_nom],
                        moyenne_generale=float(etudiant_info['moyenne_generale']),
                        mention=str(etudiant_info['mention']),
                        statut=str(etudiant_info['statut']),
                        rang=None,
                        indicators=indicators
                    )
                    
                    if filename_pdf and Path(filename_pdf).exists():
                        with open(filename_pdf, "rb") as f:
                            pdf_bytes = f.read()
                        st.download_button(label=f"📥 {Path(filename_pdf).name}", data=pdf_bytes, file_name=Path(filename_pdf).name, mime="application/pdf", key=f"download_bulletin_{etudiant_nom}")
                        st.success("✅ Bulletin généré avec succès !")
                        st.balloons()
                    else:
                        st.error("❌ Erreur lors de la génération du bulletin")
                except Exception as e:
                    st.error(f"❌ Erreur: {str(e)}")
                    import traceback
                    st.code(traceback.format_exc())
    
    st.markdown("---")
    
    st.header("💡 Conseils Personnalisés")
    moyenne = etudiant_info['moyenne_generale']
    
    if moyenne >= 16:
        st.success("""
        🌟 **Excellente performance !**
        - Continuez sur cette lancée
        - Vous êtes un exemple pour la classe
        - Pensez à aider vos camarades en difficulté
        """)
    elif moyenne >= 14:
        st.info("""
        👍 **Très bonne performance !**
        - Vous êtes sur la bonne voie
        - Visez l'excellence dans vos matières fortes
        - Consolidez vos acquis
        """)
    elif moyenne >= 12:
        st.info("""
        ✅ **Bonne performance !**
        - Résultat satisfaisant
        - Identifiez vos points faibles et travaillez-les
        - Vous pouvez viser encore plus haut
        """)
    elif moyenne >= 10:
        st.warning("""
        ⚠ **Performance moyenne**
        - Vous avez la moyenne, c'est bien
        - Il y a une marge de progression importante
        - Concentrez-vous sur vos matières faibles
        - N'hésitez pas à demander de l'aide
        """)
    else:
        st.error("""
        🚨 **Attention - Résultats insuffisants**
        - Votre moyenne est en dessous du seuil de réussite
        - Consultez rapidement votre enseignant
        - Mettez en place un plan de rattrapage
        - Identifiez les matières prioritaires
        - Organisez vos révisions avec méthode
        """)


def main():
    """Point d'entrée principal de l'application"""
    
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'role' not in st.session_state:
        st.session_state.role = None
    if 'username' not in st.session_state:
        st.session_state.username = None
    
    if not st.session_state.logged_in:
        st.warning("⚠️ Vous devez vous connecter pour accéder au tableau de bord")
        st.info("💡 Veuillez retourner à la page de connexion")
        if st.button("🔐 Retour à la connexion"):
            st.session_state.clear()
            st.rerun()
        return
    
    st.set_page_config(page_title=f"Tableau de bord - {st.session_state.role}", page_icon="📊", layout="wide")
    
    with st.sidebar:
        # Header avec rôle utilisateur
        st.markdown(f"""
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        padding: 1rem; border-radius: 10px; color: white; text-align: center;">
                <h3>👤 {st.session_state.role}</h3>
                <p>{st.session_state.username}</p>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Mode actuel
        production_mode = st.session_state.get('production_mode', False)
        
        st.markdown("### 📊 Source des Données")
        if production_mode:
            st.success("🚀 Mode PRODUCTION")
            st.info("📦 Base de données SQLite")
            st.caption("Les données sont partagées entre tous les utilisateurs")
        else:
            st.info("🔧 Mode DÉVELOPPEMENT")
            st.warning("📁 Fichiers locaux")
            st.caption("Les données changent selon le fichier sélectionné")
        
        st.markdown("---")
        st.markdown("### ⚙ Configuration")
        
        # Initialiser les variables de sortie
        use_api = False
        file_path = None
        
        # Mode production: Afficher interface API Moodle
        if production_mode and st.session_state.role == "Administrateur":
            st.markdown("### 🌐 Extraction via API Moodle 5.0")
            st.info("💡 Connectez-vous à votre instance Moodle pour extraire les notes automatiquement")
            
            # Utiliser render_api_config depuis api_integration
            use_api = render_api_config(force_show=True)
            
            # Afficher le statut
            if st.session_state.get('moodle_url') and st.session_state.get('moodle_token'):
                show_api_status()
        
        # Mode développement: Afficher interface fichiers ET API optionnelle
        elif not production_mode:
            if st.session_state.role in ["Administrateur", "Enseignant"]:
                use_api = render_api_config()
                if st.session_state.get('moodle_url') and st.session_state.get('moodle_token'):
                    show_api_status()
            
            # Sélection du fichier depuis la source API ou localement
            api_file = get_data_source(use_api)
            if api_file:
                file_path = api_file
                st.sidebar.success(f"📡 Données API: {Path(api_file).name}")
            else:
                # Afficher le selectbox de fichier LOCAL
                file_path = get_file_path()
        
        st.markdown("---")
        
        if st.button("🚪 Déconnexion", type="secondary", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.authenticated = False
            st.session_state.role = None
            st.session_state.username = None
            st.session_state.user = None
            st.session_state.user_fullname = None
            st.success("✅ Déconnexion réussie!")
            st.rerun()
        
        st.markdown("---")
        st.caption(f"📅 {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    
    # Chargement des données selon le mode
    production_mode = st.session_state.get('production_mode', False)
    
    # ========== LOGIQUE DE DÉTECTION DE CHANGEMENT DE MODE ==========
    # Vérifier si le mode d'extraction a changé et forcer un rerun si c'est le cas
    current_extraction_mode = st.session_state.get('extraction_mode', 'fichiers')
    last_extraction_mode = st.session_state.get('last_extraction_mode', 'fichiers')
    
    if current_extraction_mode != last_extraction_mode:
        st.session_state['last_extraction_mode'] = current_extraction_mode
        st.session_state['force_db_reload'] = True
        # Nettoyer les caches pour forcer le rechargement
        for key in list(st.session_state.keys()):
            if 'cache' in key.lower() or 'data_cache' in key or 'data' in key.lower():
                if key not in ['data_cache_timestamp', 'force_db_reload', 'extraction_mode', 'last_extraction_mode']:
                    try:
                        del st.session_state[key]
                    except:
                        pass
        st.info(f"🔄 Mode d'extraction changé vers: {current_extraction_mode}")
        st.rerun()
    # ========== FIN LOGIQUE DÉTECTION CHANGEMENT DE MODE ==========
    
    # Variables pour stocker les données
    df_notes = None
    moyennes = None
    indicators = None
    subject_avg = None
    
    # Charger les données depuis la base de données en mode production
    if production_mode:
        db_instance = st.session_state.get('db_instance')
        if db_instance:
            try:
                # VÉRIFIER LE FLAG DE RAFRAÎCHISSEMENT AUTOMATIQUE
                flag_file = Path("data") / ".refresh_dashboard"
                if flag_file.exists():
                    try:
                        with open(flag_file, 'r') as f:
                            last_update = f.read().strip()
                        # Vérifier si c'est une nouvelle mise à jour
                        if st.session_state.get('last_dashboard_update') != last_update:
                            st.session_state['last_dashboard_update'] = last_update
                            st.session_state['force_db_reload'] = True
                            # Nettoyer tous les caches
                            for key in list(st.session_state.keys()):
                                if 'cache' in key.lower() or 'data_cache' in key:
                                    del st.session_state[key]
                            st.info(f"🔄 Nouvelles données détectées (import à {last_update}) - Rechargement automatique...")
                            # Forcer un rerun immédiat
                            st.rerun()
                    except:
                        pass
                
                # Forcer le rechargement si demandé - SANS nettoyer les données
                if st.session_state.get('force_db_reload', False):
                    st.session_state['force_db_reload'] = False
                    # NE PAS nettoyer les caches - les données doivent persister
                
                df_notes, moyennes, indicators, subject_avg = load_data_from_database(db_instance)
                
                # DIAGNOSTIC COMPLET si pas d'indicateurs
                if not indicators or indicators.get('nombre_etudiants', 0) == 0:
                    # Vérifier les données en base
                    conn = db_instance.get_connection()
                    cursor = conn.cursor()
                    
                    cursor.execute("SELECT COUNT(*) FROM notes_ue")
                    nb_notes = cursor.fetchone()[0]
                    
                    cursor.execute("SELECT COUNT(*) FROM bulletins_consolides")
                    nb_bulletins = cursor.fetchone()[0]
                    
                    conn.close()
                    
                    if nb_notes == 0:
                        st.warning("⚠️ Aucune note en base de données")
                        st.info("💡 Importez d'abord des fichiers CSV ou utilisez l'extraction API Moodle")
                    elif nb_bulletins == 0:
                        st.info("📊 Génération des bulletins et calcul des indicateurs en cours...")
                        # Recalculer depuis le début
                        bulletin_result = db_instance.generer_bulletins_consolides()
                        if bulletin_result.get('bulletins_generes', 0) > 0:
                            indicators = db_instance.calculer_indicateurs_performance()
                            if indicators and indicators.get('nombre_etudiants', 0) > 0:
                                st.success(f"✅ Indicateurs calculés: {indicators['nombre_etudiants']} étudiants, moyenne {indicators.get('moyenne_classe', 0):.2f}/20")
                                # Forcer le rechargement
                                st.rerun()
                            else:
                                st.error("❌ Erreur lors du calcul des indicateurs")
                        else:
                            st.error("❌ Erreur lors de la génération des bulletins")
                    elif moyennes is not None and len(moyennes) > 0:
                        st.info("📊 Recalcul des indicateurs à partir des bulletins existants...")
                        # Recalculer les indicateurs
                        try:
                            indicators = db_instance.calculer_indicateurs_performance()
                            logger.info(f"Résultat calculer_indicateurs_performance: {indicators}")
                            if indicators and indicators.get('nombre_etudiants', 0) > 0:
                                st.success(f"✅ Indicateurs calculés: {indicators['nombre_etudiants']} étudiants, moyenne {indicators.get('moyenne_classe', 0):.2f}/20")
                                st.rerun()
                            else:
                                st.error("❌ Impossible de calculer les indicateurs")
                                st.info(f"💡 Résultat brut: {indicators}")
                                st.info(f"💡 Bulletins disponibles: {len(moyennes)}")
                        except Exception as calc_err:
                            st.error(f"❌ Erreur calcul indicateurs: {str(calc_err)}")
                            import traceback
                            st.code(traceback.format_exc())
                    
            except Exception as e:
                st.error(f"❌ Erreur de chargement: {str(e)}")
                df_notes, moyennes, indicators, subject_avg = None, None, None, None
        else:
            st.error("❌ Instance de base de données non disponible")
    
    # ============================================================================
    # LOGIQUE ORIGINALE: CHARGER ET AFFICHER LES DONNÉES SI ELLES EXISTENT
    # ============================================================================
    # 
    # Le système charge TOUJOURS les données depuis la BD en mode production
    # Si des données existent, elles sont affichées directement selon le rôle
    # Si aucune donnée, un message invite l'admin à en importer
    
    # Afficher le dashboard selon le rôle et les données disponibles
    # CONDITION ASSOUPLIE: Vérifier df_notes en priorité (plus fiable que moyennes)
    # Les moyennes peuvent être vides temporairement pendant la génération
    has_notes_data = df_notes is not None and not df_notes.empty and len(df_notes) > 0
    has_moyennes_data = moyennes is not None and not moyennes.empty and len(moyennes) > 0
    
    # Accepter si on a des notes OU des moyennes
    has_valid_data = has_notes_data or has_moyennes_data
    
    # Si on a des notes mais pas de moyennes, générer les bulletins
    if has_notes_data and not has_moyennes_data:
        logger.info("Notes présentes mais moyennes vides - Génération des bulletins...")
        try:
            result = db_instance.generer_bulletins_consolides()
            if result.get('bulletins_generes', 0) > 0:
                # Recharger les moyennes
                conn = db_instance.get_connection()
                query_bulletins = """
                    SELECT 
                        e.nom || ' ' || COALESCE(e.prenom, '') as etudiant,
                        COALESCE(b.nombre_ues, b.total_ue, 0) as nombre_ues,
                        COALESCE(b.moyenne_generale, 0) as moyenne_generale,
                        COALESCE(b.mention, 'Non défini') as mention,
                        COALESCE(b.statut, 'Non défini') as statut
                    FROM bulletins_consolides b
                    JOIN etudiants e ON b.etudiant_id = e.id
                    ORDER BY b.moyenne_generale DESC
                """
                moyennes = pd.read_sql_query(query_bulletins, conn)
                moyennes = moyennes[moyennes['moyenne_generale'] > 0].copy()
                if len(moyennes) > 0:
                    moyennes['rang'] = range(1, len(moyennes) + 1)
                    has_moyennes_data = True
                    has_valid_data = True
                conn.close()
        except Exception as e:
            logger.error(f"Erreur génération bulletins: {e}")
    
    # Si on a des moyennes mais pas d'indicateurs, les calculer
    if has_moyennes_data and (indicators is None or indicators.get('nombre_etudiants', 0) == 0):
        logger.warning("⚠️ Moyennes présentes mais indicateurs vides - Calcul de secours")
        try:
            # Calculer les indicateurs à partir des moyennes directement
            indicators = {
                'nombre_etudiants': len(moyennes),
                'moyenne_classe': float(moyennes['moyenne_generale'].mean()),
                'moyenne_generale': float(moyennes['moyenne_generale'].mean()),
                'note_min': float(moyennes['moyenne_generale'].min()),
                'note_max': float(moyennes['moyenne_generale'].max()),
                'ecart_type': float(moyennes['moyenne_generale'].std()),
                'mediane_classe': float(moyennes['moyenne_generale'].median()),
                'taux_reussite': float((moyennes['moyenne_generale'] >= 10).sum() / len(moyennes) * 100),
                'taux_excellence': float((moyennes['moyenne_generale'] >= 16).sum() / len(moyennes) * 100),
                'nb_admis': int((moyennes['moyenne_generale'] >= 10).sum()),
                'nb_ajournes': int((moyennes['moyenne_generale'] < 10).sum())
            }
            logger.info(f"✅ Indicateurs calculés en mode secours: {indicators['nombre_etudiants']} étudiants")
        except Exception as e:
            logger.error(f"❌ Erreur calcul secours: {e}")
            # Continuer quand même avec des indicateurs par défaut
            indicators = {
                'nombre_etudiants': len(moyennes) if moyennes is not None and not moyennes.empty else 0,
                'moyenne_classe': 0.0,
                'taux_reussite': 0.0,
                'taux_excellence': 0.0
            }
    
    # Log pour debug
    logger.info(f"État des données - Notes: {has_notes_data}, Moyennes: {has_moyennes_data}, Valid: {has_valid_data}")
    if has_valid_data:
        logger.info(f"Données OK - {len(df_notes) if df_notes is not None else 0} notes, {len(moyennes) if moyennes is not None else 0} moyennes")
    
    if has_valid_data:
        # ✅ MODE DASHBOARD COMPLET: Données chargées avec succès
        # La page d'accueil NE DOIT PLUS ÊTRE AFFICHÉE
        # Seul le dashboard spécifique au rôle est visible
        
        # S'assurer que les indicateurs ont au moins des valeurs par défaut
        if indicators is None or not isinstance(indicators, dict):
            indicators = {
                'nombre_etudiants': 0,
                'moyenne_classe': 0.0,
                'taux_reussite': 0.0,
                'taux_excellence': 0.0
            }
        
        # S'assurer que moyennes a les colonnes nécessaires
        if moyennes is None or moyennes.empty:
            # Si pas de moyennes mais des notes, créer un DataFrame vide avec les colonnes
            moyennes = pd.DataFrame(columns=['etudiant', 'moyenne_generale', 'mention', 'statut', 'rang'])
        
        if st.session_state.role == "Administrateur":
            dashboard_admin(df_notes, moyennes, indicators, subject_avg)
        elif st.session_state.role == "Enseignant":
            dashboard_enseignant(df_notes, moyennes, indicators, subject_avg, st.session_state.username)
        elif st.session_state.role == "Étudiant":
            etudiant_nom = st.session_state.get('user_fullname', st.session_state.username)
            
            # Vérifier et rechercher le nom de l'étudiant
            if moyennes is not None and len(moyennes) > 0:
                # Nettoyer le nom recherché
                etudiant_nom_clean = etudiant_nom.strip()
                
                if etudiant_nom_clean not in moyennes['etudiant'].values:
                    # Recherche intelligente du nom
                    possible_names = sorted(moyennes['etudiant'].unique().tolist())
                    
                    # Essayer plusieurs stratégies de matching
                    matching_names = []
                    
                    # 1. Correspondance exacte (insensible à la casse)
                    for name in possible_names:
                        if etudiant_nom_clean.lower() == name.lower():
                            matching_names = [name]
                            break
                    
                    # 2. Correspondance partielle intelligente
                    if not matching_names:
                        etudiant_parts = [p.lower() for p in etudiant_nom_clean.split() if len(p) > 2]
                        for name in possible_names:
                            name_lower = name.lower()
                            # Compter combien de parties du nom correspondent
                            matches = sum(1 for part in etudiant_parts if part in name_lower)
                            # Si au moins 50% des mots correspondent
                            if matches >= max(1, len(etudiant_parts) // 2):
                                matching_names.append(name)
                    
                    # 3. Afficher les résultats
                    if len(matching_names) == 1:
                        # Correspondance unique trouvée
                        etudiant_nom = matching_names[0]
                        st.success(f"✅ Correspondance automatique trouvée: **{etudiant_nom}**")
                        st.session_state.user_fullname = etudiant_nom
                    elif len(matching_names) > 1:
                        # Plusieurs correspondances
                        st.info(f"💡 Plusieurs noms correspondent à: **{etudiant_nom_clean}**")
                        st.write("Sélectionnez votre nom exact dans la liste:")
                        etudiant_nom = st.selectbox(
                            "Votre nom:", 
                            options=matching_names, 
                            index=0,
                            key="student_name_select"
                        )
                        if st.button("✅ Confirmer", key="confirm_name"):
                            st.session_state.user_fullname = etudiant_nom
                            st.success(f"✅ Nom confirmé: {etudiant_nom}")
                            st.rerun()
                    else:
                        # Aucune correspondance automatique
                        st.warning(f"⚠️ Le nom **'{etudiant_nom_clean}'** n'a pas été trouvé automatiquement dans les données")
                        st.info("💡 Cela peut arriver si:")
                        st.write("- Votre nom d'utilisateur diffère de votre nom dans les fichiers importés")
                        st.write("- Les données n'ont pas encore été importées par l'administrateur")
                        st.write("- Votre nom est orthographié différemment")
                        st.markdown("---")
                        st.write(f"**Sélectionnez manuellement votre nom dans la liste des {len(possible_names)} étudiants:**")
                        etudiant_nom = st.selectbox(
                            "Cherchez et sélectionnez votre nom:", 
                            options=possible_names,
                            key="student_name_manual"
                        )
                        if st.button("✅ Confirmer ma sélection", key="confirm_manual_name"):
                            st.session_state.user_fullname = etudiant_nom
                            st.success(f"✅ Nom enregistré: {etudiant_nom}")
                            st.rerun()
                else:
                    # Correspondance directe trouvée
                    etudiant_nom = etudiant_nom_clean
            else:
                st.error("❌ Aucune donnée d'étudiant disponible dans le système")
                st.warning("⚠️ L'administrateur doit d'abord importer des données avant que vous puissiez consulter vos résultats")
                st.info("""
                **L'administrateur peut importer les données via:**
                - 📥 Import Multi-Fichiers CSV (visible sur la page d'accueil admin)
                - 🌐 API Moodle (disponible dans la barre latérale gauche)
                """)
                return
            
            dashboard_etudiant(df_notes, moyennes, indicators, etudiant_nom)
    else:
        # 📄 MODE PAGE D'ACCUEIL UNIQUEMENT: Pas de données importées
        # Cette page disparaît complètement dès qu'un fichier est chargé avec succès
        render_welcome_page()


dashboard_main = main

if __name__ == "__main__":
    main()