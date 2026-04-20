"""
Tableau de bord interactif multi-utilisateurs avec Streamlit
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import sys
from pathlib import Path
from datetime import datetime
from io import BytesIO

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
                e.nom || ' ' || COALESCE(e.prenom, '') as etudiant,
                m.nom as matiere,
                n.note,
                m.coefficient
            FROM notes n
            JOIN etudiants e ON n.etudiant_id = e.id
            JOIN matieres m ON n.matiere_id = m.id
            ORDER BY e.nom, COALESCE(e.prenom, ''), m.nom
        '''
        conn = db_instance.get_connection()
        try:
            df_notes = pd.read_sql_query(query_notes, conn)
        finally:
            conn.close()
        
        if df_notes is None or len(df_notes) == 0:
            st.warning("⚠️ Aucune note trouvée dans la base de données.")
            return None, None, None, None
        # ...rest of backup dashboard.py content...
        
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
    """Charge et traite les données depuis un fichier (sans cache pour permettre le rechargement)"""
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
            
            st.info(f"📄 Lecture du fichier: {Path(file_path).name} ({file_size / 1024:.1f} Ko)")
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
        
        # Calculer les moyennes
        try:
            calculator = PerformanceCalculator(coefficients)
            moyennes = calculator.calculate_weighted_average(df_clean)
            if moyennes is None or len(moyennes) == 0:
                st.warning("⚠️ Impossible de calculer les moyennes des étudiants.")
                moyennes = pd.DataFrame(columns=['etudiant', 'moyenne_generale', 'statut', 'mention'])
            else:
                st.success(f"✅ Moyennes calculées: {len(moyennes)} étudiants")
        except Exception as e:
            st.error(f"❌ Erreur lors du calcul des moyennes: {str(e)}")
            with st.expander("Détails de l'erreur"):
                import traceback
                st.code(traceback.format_exc())
            moyennes = pd.DataFrame(columns=['etudiant', 'moyenne_generale', 'statut', 'mention'])
        
        # Calculer les indicateurs
        try:
            indicators = calculator.calculate_performance_indicators(df_clean)
            subject_avg = calculator.calculate_subject_averages(df_clean)
        except Exception as e:
            st.warning(f"⚠️ Erreur lors du calcul des indicateurs: {str(e)}")
            indicators = {
                'nombre_etudiants': 0,
                'moyenne_classe': 0,
                'taux_reussite': 0,
                'taux_excellence': 0
            }
            subject_avg = {}
        
        return df_clean, moyennes, indicators, subject_avg
        
    except Exception as e:
        st.error(f"❌ Erreur générale lors du chargement des données: {str(e)}")
        import traceback
        with st.expander("📋 Trace complète de l'erreur"):
            st.code(traceback.format_exc())
        return None, None, None, None

# ...existing code from backup continues for the rest of the file...
    flag_file = Path(__file__).parent.parent / 'data' / '.refresh_dashboard'
    if flag_file.exists():
        try:
            with open(flag_file, 'r') as f:
                last_update = f.read().strip()
            return last_update
        except:
            return None
    return None

def load_data_from_database():
    """Charge les données depuis la base de données - CORRECTION"""
    try:
        # Vérifier le flag de rafraîchissement
                # Certains environnements ne supportent pas ces appels; laisser simplement le message
                JOIN etudiants e ON n.etudiant_id = e.id
                        b.statut
        """
        Tableau de bord interactif multi-utilisateurs avec Streamlit
        """
        import streamlit as st
        import pandas as pd
        import plotly.express as px
        import plotly.graph_objects as go
        import os
        import sys
        """
        Tableau de bord interactif multi-utilisateurs avec Streamlit
        """
        import streamlit as st
        import pandas as pd
        import plotly.express as px
        import plotly.graph_objects as go
        import os
        import sys
        from pathlib import Path
        from datetime import datetime
        from io import BytesIO

        # Ajouter le dossier src au path pour les imports
        src_dir = Path(__file__).parent / 'src'
        if str(src_dir) not in sys.path:
            sys.path.insert(0, str(src_dir))

        from extract import MoodleExtractor
        from compute import PerformanceCalculator
        from report import BulletinGenerator
        from api_integration import render_api_config, get_data_source, show_api_status

        from pathlib import Path
        from datetime import datetime
        from io import BytesIO

        # Ajouter le dossier src au path pour les imports
        src_dir = Path(__file__).parent / 'src'
        if str(src_dir) not in sys.path:
            sys.path.insert(0, str(src_dir))

        from extract import MoodleExtractor
        from compute import PerformanceCalculator
        from report import BulletinGenerator
        from api_integration import render_api_config, get_data_source, show_api_status


                            if db_instance is None:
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
                        }
                else:
                    # Pas de fichier local : laisser indicators tel quel (None)
                    pass
            except Exception as e:
                st.warning(f"⚠️ Échec du chargement local: {e}")
                df_notes = pd.DataFrame()
                moyennes = pd.DataFrame()
        
        # Moyennes par matière (classe) + pivot par étudiant si nécessaire (si non déjà calculé)
        if (isinstance(subject_avg, dict) and subject_avg.get('class') is not None and not subject_avg.get('class').empty) or (not df_notes.empty and 'matiere' in df_notes.columns):
            if not isinstance(subject_avg, dict) or subject_avg.get('class') is None:
                class_subject_avg = df_notes.groupby('matiere')['note'].mean().reset_index().rename(columns={'note': 'moyenne_matiere'}) if 'matiere' in df_notes.columns else pd.DataFrame()
                pivot_student_subject = df_notes.groupby(['etudiant', 'matiere'])['note'].mean().reset_index()
                if not pivot_student_subject.empty:
                    pivot_student_subject = pivot_student_subject.pivot(index='etudiant', columns='matiere', values='note').reset_index()
                subject_avg = {
                    'class': class_subject_avg,
                    'per_student': pivot_student_subject
                }

        return df_notes, moyennes, indicators, subject_avg
        
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement depuis la base: {str(e)}")
        import traceback
        st.text(traceback.format_exc())
        return None, None, {}, None

# Remplacer la constante DATA_FILE par une détection automatique si le fichier n'existe pas
def find_data_file():
    candidates = [
        Path("data/export_notes.csv"),
        Path("data/examens.csv"),
        Path("data/examens.xlsx"),
        Path("data/notes.csv"),
        Path("data/notes.xlsx"),
    ]
    for p in candidates:
        if p.exists():
            return p
    # fallback : prendre le premier fichier data/*.(csv|xlsx) s'il existe
    data_dir = Path("data")
    if data_dir.exists():
        for ext in ("*.csv", "*.xlsx", "*.xls"):
            files = list(data_dir.glob(ext))
            if files:
                return files[0]
    return Path("data/export_notes.csv")  # valeur par défaut (peut être inexistante)

DATA_FILE = find_data_file()

# Titre du dashboard
st.set_page_config(page_title="Dashboard des Performances Étudiantes", layout="wide")
st.title("📊 Dashboard des Performances Étudiantes")

def main():
    # Initialisation de session_state
    if 'current_file_id' not in st.session_state:
        st.session_state.current_file_id = None
    if 'last_dashboard_update' not in st.session_state:
        st.session_state.last_dashboard_update = None
    
    # Vérifier le flag de rafraîchissement automatique
    last_update = check_refresh_flag()
    if last_update and st.session_state.get('last_dashboard_update') != last_update:
        st.session_state.data_cache = None
        st.session_state.last_dashboard_update = last_update
        st.success("🔄 Nouvelles données détectées - Rechargement automatique...")
        # Fallback polling: for sessions that don't receive the experimental rerun,
        # trigger a one-shot client reload by adding a query param so we avoid
        # infinite reload loops. Sessions that already include `_auto_reloaded`
        # won't reload again.
        try:
            q = st.query_params
            if '_auto_reloaded' not in q:
                # inject a one-shot reload via a small JS snippet
                js = """
                <script>
                (function(){
                    try{
                        const params = new URLSearchParams(window.location.search);
                        params.set('_auto_reloaded', Date.now());
                        // preserve existing params like _last_update if present
                        window.location.search = params.toString();
                    }catch(e){
                        // fallback: full reload
                        window.location.reload();
                    }
                })();
                </script>
                """
                st.components.v1.html(js, height=0)
        except Exception:
            # If query params API is unavailable, skip the client reload.
            pass
    
    # Force le rechargement si le fichier change
    current_file_id = Path(DATA_FILE).stem
    if current_file_id != st.session_state.current_file_id:
        st.session_state.data_cache = None

    # Créer l'instance DB pour imports (réutilisable)
    db_path = Path(__file__).parent.parent / "data" / "resultats.db"
    db_instance = ResultsDatabase(str(db_path))

    # Rôle et choix d'extraction (si fourni par src/main.py)
    user_role = st.session_state.get('role')
    extraction_mode = st.session_state.get('extraction_mode')

    # Si administrateur et pas encore de mode choisi, afficher explication + choix
    if user_role == 'Administrateur' and not extraction_mode:
        # Présenter les deux méthodes (informer l'admin)
        st.title("📌 Choix du Mode d'Extraction et de Traitement")
        st.markdown("""
        Ce système propose deux méthodes d'extraction des notes :

        - **🌐 API Moodle** : Extraction automatique et synchronisée depuis votre instance Moodle (recommandé pour production).
        - **📁 Import Multi‑Fichiers CSV/XLSX** : Import manuel de fichiers locaux (utile en développement ou sans accès API).
        """)

        st.markdown("---")

        # Choix obligatoire
        choice = st.radio("Choisissez la méthode d'extraction à utiliser pour ce déploiement :",
                          options=["API Moodle (automatique)", "Import Multi‑Fichiers CSV (manuel)"],
                          key='admin_mode_picker')

        if st.button("✅ Confirmer le mode choisi"):
            chosen = 'api' if choice.startswith('API') else 'fichiers'
            st.session_state['extraction_mode'] = chosen
            st.success(f"Mode d'extraction défini : {choice}")
            safe_rerun()

        st.info("Après confirmation, vous pourrez configurer l'API Moodle dans la barre latérale ou importer des fichiers locaux via l'interface.")
        return

    # Admin: afficher uniquement l'interface correspondant au `extraction_mode`
    try:
        if user_role == 'Administrateur':
            mode = st.session_state.get('extraction_mode')
            if mode == 'fichiers':
                with st.container():
                    st.markdown("**ADMIN — Import Multi‑Fichiers CSV (mode local sélectionné)**")
                    st.info("Mode local : importez un ou plusieurs fichiers CSV/XLSX puis cliquez sur 'Importer' pour les traiter.")
                    uploaded = st.file_uploader("Importer un ou plusieurs fichiers CSV/XLSX (Moodle)", type=['csv','xlsx','xls'], accept_multiple_files=True, key='admin_multi_uploader')
                    if uploaded:
                        manager = CSVImportManager(db_instance)
                        saved_paths = []
                        for up in uploaded:
                            # Sauvegarder le fichier temporairement dans data/uploads
                            uploads_dir = Path(__file__).parent.parent / 'data' / 'uploads'
                            uploads_dir.mkdir(parents=True, exist_ok=True)
                            target = uploads_dir / up.name
                            with open(target, 'wb') as f:
                                f.write(up.getbuffer())
                            saved_paths.append(str(target))

                        # Option: création automatique des matières si activée
                        auto_create_flag = st.checkbox("Créer la matière automatiquement si introuvable", value=False, key='auto_create_ue_checkbox')

                        # Demander confirmation explicite avant import
                        if st.button("Importer les fichiers sélectionnés", key='confirm_import_files'):
                            imported_any = False
                            for p in saved_paths:
                                try:
                                    ok = manager.import_csv_to_database(p, create_if_missing=bool(auto_create_flag))
                                    if ok:
                                        st.success(f"Import réussi: {Path(p).name}")
                                        imported_any = True
                                    else:
                                        st.warning(f"Import partiel/échec: {Path(p).name}")
                                except Exception as e:
                                    st.error(f"Erreur import {Path(p).name}: {e}")

                            if imported_any:
                                # Forcer rechargement des données
                                try:
                                    flag = Path(__file__).parent.parent / 'data' / '.refresh_dashboard'
                                    flag.write_text(datetime.now().isoformat())
                                except Exception:
                                    pass
                                st.session_state.data_cache = None
                                st.rerun()

            elif mode == 'api':
                # Afficher la configuration API dans la sidebar (implémentée dans src/api_integration.py)
                st.markdown("**ADMIN — Mode API Moodle sélectionné**")
                st.info("Mode API : entrez l'URL du site Moodle, le token et (optionnel) la cohorte dans la barre latérale, puis cliquez sur 'Extraire et Importer (manuel)'.")
                try:
                    # Appeler la fonction qui rend la config API dans la barre latérale
                    # Forcer l'affichage des contrôles API en mode administrateur
                    render_api_config(force_show=True)
                    show_api_status()
                    # Section: configuration de mise à jour automatique
                    with st.expander("Mise à jour automatique des notes", expanded=False):
                        cfg_path = Path(__file__).parent.parent / 'data' / 'api_update_config.json'
                        cfg = {}
                        try:
                            if cfg_path.exists():
                                import json
                                cfg = json.loads(cfg_path.read_text())
                        except Exception:
                            cfg = {}

                        enabled = st.checkbox("Activer la mise à jour automatique", value=bool(cfg.get('enabled', False)), key='api_auto_enabled')
                        interval = st.number_input("Intervalle (minutes)", min_value=1, value=int(cfg.get('interval_minutes', 60)), step=1, key='api_auto_interval')
                        last_run = cfg.get('last_run')
                        if last_run:
                            st.write(f"Dernière exécution: {last_run}")

                        if st.button("Sauvegarder la configuration de mise à jour", key='api_save_update_cfg'):
                            try:
                                import json
                                new_cfg = {'enabled': bool(enabled), 'interval_minutes': int(interval), 'last_run': last_run}
                                cfg_path.parent.mkdir(parents=True, exist_ok=True)
                                cfg_path.write_text(json.dumps(new_cfg))
                                st.success("Configuration sauvegardée")
                            except Exception as e:
                                st.error(f"Impossible de sauvegarder la configuration: {e}")

                        if st.button("Lancer la mise à jour maintenant", key='api_trigger_update'):
                            st.info("Lancement de l'extraction API...")
                            sel_courses = st.session_state.get('api_selected_courses')
                            sel_cohort = st.session_state.get('api_selected_cohort')
                            ok, msg, out = perform_api_extraction(selected_courses=sel_courses, selected_cohort=sel_cohort)
                            if ok:
                                st.success(msg)
                                try:
                                    # mettre à jour last_run
                                    import json
                                    new_cfg = {'enabled': bool(enabled), 'interval_minutes': int(interval), 'last_run': datetime.now().isoformat()}
                                    cfg_path.write_text(json.dumps(new_cfg))
                                except Exception:
                                    pass
                                # toucher le flag pour forcer rechargement
                                try:
                                    flag = Path(__file__).parent.parent / 'data' / '.refresh_dashboard'
                                    flag.write_text(datetime.now().isoformat())
                                except Exception:
                                    pass
                                st.session_state.data_cache = None
                                safe_rerun()
                            else:
                                st.error(msg)
                except Exception as e:
                    st.error(f"Erreur interface API: {e}")
            else:
                # Mode non défini (par sécurité, inviter à choisir le mode)
                st.info("Aucun mode d'extraction défini. Retournez à l'écran de configuration pour choisir 'API' ou 'Fichiers'.")
    except Exception:
        # Ne pas bloquer l'affichage si l'uploader ou l'API échoue
        pass
    
    # Chargement des données
    with st.spinner("Chargement des données..."):
        if st.session_state.get('data_cache') is None:
            df_notes, moyennes, indicators, subject_avg = load_data_from_database()
            if df_notes is not None:
                st.session_state.data_cache = (df_notes, moyennes, indicators, subject_avg)
        else:
            df_notes, moyennes, indicators, subject_avg = st.session_state.data_cache

    # Vérifier que nous avons des indicateurs valides avant affichage
    if indicators is None or not isinstance(indicators, dict) or indicators.get('nombre_etudiants', 0) == 0:
        # Aucun indicateur DB : tenter d'utiliser les données locales chargées (si présentes)
        st.warning("⚠️ Indicateurs absents dans la base. Utilisation des données locales si disponibles.")
        st.info(f"Fichier utilisé: {DATA_FILE}")
        if df_notes is None or df_notes.empty:
            st.error("❌ Aucun indicateur ni données locales disponibles — importez un fichier CSV/XLSX via l'interface administrateur.")
            return
        # Calculer des indicateurs basiques à partir des moyennes si nécessaire
        try:
            if moyennes is None or moyennes.empty:
                # tenter de construire moyennes à partir de df_notes
                if 'etudiant' in df_notes.columns and 'note' in df_notes.columns:
                    moyennes = df_notes.dropna(subset=['note']).groupby('etudiant')['note'].mean().reset_index().rename(columns={'note': 'moyenne_generale'})
                    moyennes['mention'] = moyennes['moyenne_generale'].apply(lambda x: 'EX' if x >= 16 else ('ADM' if x >= 10 else 'NOK'))
            if indicators is None or not isinstance(indicators, dict) or indicators.get('nombre_etudiants', 0) == 0:
                if moyennes is not None and not moyennes.empty and 'moyenne_generale' in moyennes.columns:
                    nombre = int(moyennes.shape[0])
                    moyenne_classe = float(moyennes['moyenne_generale'].mean()) if nombre > 0 else 0.0
                    taux_reussite = float((moyennes['moyenne_generale'] >= 10).sum()) / nombre * 100 if nombre > 0 else 0.0
                    taux_excellence = float((moyennes['moyenne_generale'] >= 16).sum()) / nombre * 100 if nombre > 0 else 0.0
                    indicators = {
                        'nombre_etudiants': nombre,
                        'moyenne_classe': round(moyenne_classe, 2),
                        'taux_reussite': round(taux_reussite, 2),
                        'taux_excellence': round(taux_excellence, 2)
                    }
        except Exception as e:
            st.warning(f"⚠️ Impossible de calculer des indicateurs de secours: {e}")
            st.error("❌ Données insuffisantes pour afficher le tableau de bord.")
            return

    # Affichage des indicateurs clés (valider et normaliser pour robustesse)
    # --- Ajout (minimal) : afficher l'import local aussi sur le deuxième dashboard admin ---
    if st.session_state.get('role') == 'Administrateur':
        st.markdown("---")
        st.subheader("📥 Import local (Administration)")
        st.info("Vous pouvez importer un ou plusieurs fichiers CSV/XLSX directement depuis ce tableau de bord. Les données seront insérées en base et les indicateurs se mettront à jour automatiquement.")
        uploaded_local = st.file_uploader("Importer fichiers CSV/XLSX (admin local)", type=['csv','xlsx','xls'], accept_multiple_files=True, key='admin_local_uploader_secondary')
        if uploaded_local:
            try:
                from csv_import_manager import CSVImportManager
                manager = CSVImportManager(db_instance)
                saved_paths = []
                uploads_dir = Path(__file__).parent.parent / 'data' / 'uploads'
                uploads_dir.mkdir(parents=True, exist_ok=True)
                for up in uploaded_local:
                    target = uploads_dir / up.name
                    with open(target, 'wb') as f:
                        f.write(up.getbuffer())
                    saved_paths.append(str(target))

                auto_create_flag_local = st.checkbox("Créer la matière automatiquement si introuvable", value=False, key='auto_create_ue_checkbox_2')

                if st.button("Importer les fichiers sélectionnés (admin)", key='confirm_import_files_secondary'):
                    imported_any = False
                    for p in saved_paths:
                        try:
                            ok = manager.import_csv_to_database(p, create_if_missing=bool(auto_create_flag_local))
                            if ok:
                                st.success(f"Import réussi: {Path(p).name}")
                                imported_any = True
                            else:
                                st.warning(f"Import partiel/échec: {Path(p).name}")
                        except Exception as e:
                            st.error(f"Erreur import {Path(p).name}: {e}")

                    if imported_any:
                        try:
                            flag = Path(__file__).parent.parent / 'data' / '.refresh_dashboard'
                            flag.write_text(datetime.now().isoformat())
                        except Exception:
                            pass
                        # forcer recalcul / rechargement
                        st.session_state['data_cache'] = None
                        st.success("✅ Import effectué — indicateurs mis à jour après traitement.")
                        st.rerun()
            except Exception as e:
                st.error(f"Erreur lors de l'import local (admin): {e}")
    # Persist default student selector in session_state
    if 'student_dashboard_selector' not in st.session_state:
        try:
            if moyennes is not None and not moyennes.empty and 'etudiant' in moyennes.columns:
                st.session_state['student_dashboard_selector'] = moyennes.iloc[0]['etudiant']
        except Exception:
            st.session_state['student_dashboard_selector'] = None

    # Normaliser/valider les indicateurs
    if indicators is None or not isinstance(indicators, dict):
        indicators = {}
    safe_indicators = {}
    try:
        safe_indicators['nombre_etudiants'] = int(indicators.get('nombre_etudiants', 0) or 0)
    except Exception:
        safe_indicators['nombre_etudiants'] = 0
    try:
        safe_indicators['moyenne_classe'] = round(float(indicators.get('moyenne_classe', 0.0) or 0.0), 2)
    except Exception:
        safe_indicators['moyenne_classe'] = 0.0
    for key in ('taux_reussite', 'taux_excellence'):
        try:
            v = float(indicators.get(key, 0.0) or 0.0)
            v = max(0.0, min(100.0, v))
            safe_indicators[key] = round(v, 2)
        except Exception:
            safe_indicators[key] = 0.0

    st.header("Indicateurs Clés de Performance")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_metric_card(
            "Étudiants",
            safe_indicators.get('nombre_etudiants', 0),
            "👥"
        )
    with col2:
        render_metric_card(
            "Moyenne Classe",
            safe_indicators.get('moyenne_classe', 0.0),
            "📈"
        )
    with col3:
        render_metric_card(
            "Taux Réussite",
            safe_indicators.get('taux_reussite', 0.0),
            "✅"
        )
    with col4:
        render_metric_card(
            "Taux Excellence",
            safe_indicators.get('taux_excellence', 0.0),
            "🌟"
        )

    # Section des moyennes par matière
    st.header("Moyennes par Matière")
    # subject_avg peut être un dict {'class': DataFrame, 'per_student': DataFrame}
    if subject_avg is not None:
        if isinstance(subject_avg, dict):
            class_df = subject_avg.get('class', pd.DataFrame())
        else:
            # compatibility: older code that returned a DataFrame
            class_df = subject_avg

        if class_df is not None and not class_df.empty:
            st.subheader("Moyenne de la classe par matière")
            st.dataframe(class_df)
        else:
            st.info("Aucune donnée disponible pour le moment.")
    else:
        st.info("Aucune donnée disponible pour le moment.")

    # Graphiques des performances
    st.header("Graphiques de Performance")
    if df_notes is not None and not df_notes.empty and moyennes is not None and not moyennes.empty:
        # Histogramme des notes
        st.subheader("Distribution des Notes")
        # df_notes doit contenir 'note'
        if 'note' in df_notes.columns:
            fig_histogram = create_histogram_improved(df_notes['note'], "Distribution des Notes", "Notes", "Fréquence")
            st.plotly_chart(fig_histogram, width='stretch')
        else:
            st.warning("Colonne 'note' manquante dans les données brutes.")

        # Graphique circulaire des mentions — utiliser les mentions calculées dans moyennes
        st.subheader("Répartition par Mention")
        if 'mention' in moyennes.columns:
            mention_counts = moyennes['mention'].value_counts()
            fig_pie = create_pie_chart_improved(mention_counts, "Répartition des Mentions")
            st.plotly_chart(fig_pie, width='stretch')
        else:
            st.warning("Les mentions n'ont pas été calculées pour ces données.")

        # Graphique en barres des résultats par étudiant — utiliser moyennes (moyenne_generale)
        st.subheader("Résultats Détailés par Étudiant")
        if 'etudiant' in moyennes.columns and 'moyenne_generale' in moyennes.columns:
            fig_bar = create_bar_chart_improved(moyennes['etudiant'], moyennes['moyenne_generale'],
                                               "Résultats par Étudiant", "Étudiant", "Moyenne")
            st.plotly_chart(fig_bar, width='stretch')
        else:
            st.warning("Colonnes 'etudiant' ou 'moyenne_generale' manquantes dans les moyennes.")
    else:
        st.warning("Aucune donnée à afficher. Veuillez vérifier le fichier de données.")

    # Instructions
    st.sidebar.header("Instructions")
    st.sidebar.info(
        "1. Assurez-vous que le fichier de données est correctement formaté.\n"
        "2. Modifiez le fichier 'data/export_notes.csv' pour mettre à jour les données.\n"
        "3. Les graphiques et indicateurs se mettront à jour automatiquement.\n"
        "4. Consultez le guide d'utilisation pour plus de détails."
    )

    # Support
    st.sidebar.header("Support")
    st.sidebar.info(
        "Pour toute question ou problème technique:\n"
        "- Consultez la documentation fournie.\n"
        "- Contactez le support technique par email."
    )

    # Footer
    st.markdown(
        """
        <style>
        .footer {
            position: fixed;
            left: 0;
            bottom: 0;
            width: 100%;
            background-color: #f1f1f1;
            text-align: center;
            padding: 10px;
            font-size: 12px;
            color: #333;
        }
        </style>
        <div class="footer">
            © 2023 Dashboard des Performances Étudiantes. Tous droits réservés.
        </div>
        """,
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()