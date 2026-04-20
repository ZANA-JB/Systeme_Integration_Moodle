"""
Utilitaire pour l'intégration de l'API Moodle dans Streamlit
"""
import streamlit as st
from pathlib import Path
from extract import MoodleExtractor
from moodle_api import MoodleAPI
import os
from pathlib import Path
import pandas as pd


def _safe_rerun():
    fn = getattr(st, 'rerun', None)
    if callable(fn):
        try:
            fn()
            return
        except Exception:
            pass
    fn = getattr(st, 'experimental_rerun', None)
    if callable(fn):
        try:
            fn()
            return
        except Exception:
            pass
    try:
        st.components.v1.html("<script>window.location.reload();</script>", height=0)
    except Exception:
        try:
            st.info('Veuillez actualiser la page manuellement (F5).')
        except Exception:
            pass


def render_api_config(force_show: bool = False):
    """Affiche l'interface de configuration de l'API Moodle

    If `force_show` is True the UI will be expanded/checked so admin mode shows all options.
    """
    st.sidebar.markdown("---")
    st.sidebar.subheader("🌐 Extraction via API Moodle")

    # When called from admin mode we may want to force the UI visible
    use_api = st.sidebar.checkbox("Activer l'interface API Moodle", value=bool(force_show))

    if not use_api:
        return False

    # Configuration de base
    with st.sidebar.expander("⚙️ Configuration API", expanded=True):
        moodle_url = st.text_input(
            "URL Moodle",
            value=st.session_state.get('moodle_url', ''),
            help="URL de votre instance Moodle",
            key='api_moodle_url'
        )

        moodle_token = st.text_input(
            "Token d'authentification",
            type="password",
            value=st.session_state.get('moodle_token', ''),
            help="Token Web Services (voir documentation)",
            key='api_moodle_token'
        )

        # Bouton de test de connexion
        if st.button("🧪 Tester la connexion API", key='api_test_conn'):
            if not moodle_url or not moodle_token:
                st.error("URL et Token sont requis pour tester la connexion")
            else:
                with st.spinner("Test de connexion..."):
                    try:
                        api = MoodleAPI(moodle_url, moodle_token)
                        ok = api.test_connection()
                        if ok:
                            st.success("✅ Connexion réussie")
                            st.session_state['moodle_url'] = moodle_url
                            st.session_state['moodle_token'] = moodle_token
                        else:
                            st.error("❌ Échec de connexion")
                    except Exception as e:
                        st.error(f"Erreur test connexion: {e}")

    # Si connexion testée, proposer la sélection de cours et cohortes
    course_ids = None
    selected_courses = None
    selected_cohort = None
    try:
        if st.session_state.get('moodle_url') and st.session_state.get('moodle_token'):
            api = MoodleAPI(st.session_state['moodle_url'], st.session_state['moodle_token'])
            # En mode force_show (admin), ouvrir l'expander par défaut
            expander_expanded = True if force_show else False
            with st.sidebar.expander("📚 Sélection des cours & filtres", expanded=expander_expanded):
                try:
                    courses = api.get_courses()
                    if courses:
                        options = {f"[{c['id']}] {c.get('fullname','')}": c['id'] for c in courses}
                        chosen = st.multiselect("Choisissez les cours (laisser vide = tous)", options=list(options.keys()), key='api_course_select')
                        selected_courses = [options[k] for k in chosen] if chosen else None
                        # Persist selection for programmatic extraction
                        st.session_state['api_selected_courses'] = selected_courses
                    else:
                        st.info("Aucun cours récupéré (ou accès restreint)")

                    cohorts = api.get_cohorts()
                    if cohorts:
                        cohort_map = {c['name']: c['id'] for c in cohorts}
                        chosen_co = st.selectbox("Filtrer par cohorte (optionnel)", options=['Aucune'] + list(cohort_map.keys()), key='api_cohort_select')
                        if chosen_co != 'Aucune':
                            selected_cohort = cohort_map[chosen_co]
                            st.session_state['api_selected_cohort'] = selected_cohort
                    else:
                        st.info("Aucune cohorte disponible ou accès restreint")
                except Exception as e:
                    st.warning(f"Impossible de récupérer la liste des cours/cohortes: {e}")
        elif force_show:
            # En mode admin (force_show=True), afficher les options même sans connexion
            with st.sidebar.expander("📚 Sélection des cours & filtres (après connexion)", expanded=True):
                st.info("⏳ Connectez-vous d'abord via Configuration API pour voir les cours disponibles")
                # Afficher des champs texte pour override manuel
                st.caption("(Ou entrez manuellement les IDs si vous les connaissez)")
                manual_course_ids = st.text_input("IDs des cours (séparés par virgules)", placeholder="ex: 123,456", key='api_manual_course_ids')
                manual_cohort = st.text_input("Filtre Cohorte", placeholder="ex: L3-INFO-2024", key='api_manual_cohort')
                
                if manual_course_ids:
                    try:
                        selected_courses = [int(x.strip()) for x in manual_course_ids.split(',')]
                        st.session_state['api_selected_courses'] = selected_courses
                    except:
                        st.error("Format invalide pour les IDs de cours")
                
                if manual_cohort:
                    st.session_state['api_manual_cohort'] = manual_cohort
                    selected_cohort = manual_cohort
    except Exception:
        pass

    # Extraction explicite
    with st.sidebar.expander("🚀 Extraire et Importer", expanded=True):
        st.write("Extraction manuelle: configurez URL/token puis cliquez ci-dessous pour lancer")
        if st.button("🔄 Extraire et Importer (manuel)", key='api_extract_import'):
            if not st.session_state.get('moodle_url') or not st.session_state.get('moodle_token'):
                st.error("URL et Token API manquants — vérifiez la configuration")
            else:
                with st.spinner("Extraction depuis Moodle..."):
                    try:
                        api = MoodleAPI(st.session_state['moodle_url'], st.session_state['moodle_token'])
                        df_grades = api.get_all_grades(course_ids=selected_courses, cohort_filter=None if not selected_cohort else None)

                        if df_grades is None or df_grades.empty:
                            st.warning("Aucune note trouvée lors de l'extraction")
                        else:
                            # Nettoyage si nécessaire via MoodleExtractor
                            extractor = MoodleExtractor({'url': st.session_state['moodle_url'], 'token': st.session_state['moodle_token']})
                            df_clean = extractor.clean_data(df_grades)

                            # En production: importer en base
                            if st.session_state.get('production_mode') and st.session_state.get('db_instance'):
                                db = st.session_state['db_instance']
                                user_id = st.session_state.get('user_id')
                                ok = db.consolidate_notes(df_clean, user_id=user_id, source='api')
                                if ok:
                                    st.success(f"✅ {len(df_clean)} notes importées en base")
                                    # Génération bulletins + indicateurs si possible
                                    try:
                                        b = db.generer_bulletins_consolides()
                                        ind = db.calculer_indicateurs_performance()
                                        st.info(f"Bulletins: {b.get('bulletins_generes', 0)} • Indicateurs calculés: {ind.get('nombre_etudiants', 0)}")
                                    except Exception:
                                        pass
                                    _safe_rerun()
                                else:
                                    st.error("Échec de l'import en base")
                            else:
                                # En dev: sauvegarder CSV localement et rendre disponible
                                out_dir = Path('data/exports_api')
                                out_dir.mkdir(parents=True, exist_ok=True)
                                ts = __import__('datetime').datetime.now().strftime('%Y%m%d_%H%M%S')
                                out_path = out_dir / f'notes_moodle_{ts}.csv'
                                try:
                                    df_clean.to_csv(out_path, index=False, encoding='utf-8-sig')
                                    st.success(f"✅ {len(df_clean)} notes extraites et sauvegardées: {out_path}")
                                    st.session_state['api_file'] = str(out_path)
                                    st.session_state['api_data'] = df_clean
                                    _safe_rerun()
                                except Exception as e:
                                    st.error(f"Impossible de sauvegarder l'extraction: {e}")
                    except Exception as e:
                        st.error(f"Erreur pendant l'extraction: {e}")

    # Afficher un guide si besoin
    with st.sidebar.expander("📖 Comment obtenir un token?", expanded=False):
        st.markdown("""
        **Configuration requise sur Moodle:**
        
        1. **Activer les Web Services:**
           - Admin > Fonctions avancées
           - Cocher "Activer les web services"
        
        2. **Activer le protocole REST:**
           - Admin > Plugins > Web services
           - Gérer les protocoles
           - Activer "REST protocol"
        
        3. **Créer un service externe:**
           - Admin > Web services > Services externes
           - Ajouter les fonctions:
             - core_webservice_get_site_info
             - core_course_get_courses
             - core_enrol_get_enrolled_users
             - gradereport_user_get_grade_items
        
        4. **Générer un token:**
           - Admin > Web services > Gérer les jetons
           - Créer un jeton pour votre utilisateur
           - Copier le token généré
        """)

    return True


def get_data_source(use_api):
    """
    Retourne la source de données en fonction du choix utilisateur
    
    Args:
        use_api: Si True, utilise les données API si disponibles
        
    Returns:
        Chemin du fichier ou None
    """
    if use_api and 'api_file' in st.session_state:
        return st.session_state['api_file']
    
    return None


def show_api_status():
    """Affiche le statut de l'extraction API"""
    if 'api_data' in st.session_state:
        with st.sidebar:
            st.success("✅ Données API chargées")
            
            if st.button("🗑️ Effacer les données API"):
                if 'api_data' in st.session_state:
                    del st.session_state['api_data']
                if 'api_file' in st.session_state:
                    del st.session_state['api_file']
                try:
                    fn = getattr(st, 'rerun', None)
                    if callable(fn):
                        fn()
                    else:
                        rer = getattr(st, 'experimental_rerun', None)
                        if callable(rer):
                            rer()
                except Exception:
                    pass


def perform_api_extraction(selected_courses=None, selected_cohort=None):
    """Programmatic API extraction used by admin 'Lancer maintenant'.

    Returns (ok: bool, message: str, output_path_or_df)
    """
    try:
        if not st.session_state.get('moodle_url') or not st.session_state.get('moodle_token'):
            return False, 'URL ou token API manquant', None

        api = MoodleAPI(st.session_state['moodle_url'], st.session_state['moodle_token'])
        df_grades = api.get_all_grades(course_ids=selected_courses, cohort_filter=selected_cohort)

        if df_grades is None or df_grades.empty:
            return False, "Aucune note trouvée lors de l'extraction", None

        extractor = MoodleExtractor({'url': st.session_state['moodle_url'], 'token': st.session_state['moodle_token']})
        df_clean = extractor.clean_data(df_grades)

        if df_clean is None or df_clean.empty:
            return False, 'Aucune donnée valide après nettoyage', None

        # En production: importer en base si disponible
        if st.session_state.get('production_mode') and st.session_state.get('db_instance'):
            db = st.session_state['db_instance']
            user_id = st.session_state.get('user_id')
            ok = db.consolidate_notes(df_clean, user_id=user_id, source='api')
            if ok:
                try:
                    db.generer_bulletins_consolides()
                    db.calculer_indicateurs_performance()
                except Exception:
                    pass
                return True, f"{len(df_clean)} notes importées en base", None
            else:
                return False, 'Échec de l\'import en base', None

        # Dev: sauvegarder CSV localement et rendre disponible
        out_dir = Path('data/exports_api')
        out_dir.mkdir(parents=True, exist_ok=True)
        ts = __import__('datetime').datetime.now().strftime('%Y%m%d_%H%M%S')
        out_path = out_dir / f'notes_moodle_{ts}.csv'
        try:
            df_clean.to_csv(out_path, index=False, encoding='utf-8-sig')
            st.session_state['api_file'] = str(out_path)
            st.session_state['api_data'] = df_clean
            return True, f"{len(df_clean)} notes extraites et sauvegardées: {out_path}", str(out_path)
        except Exception as e:
            return False, f"Impossible de sauvegarder l'extraction: {e}", None

    except Exception as e:
        return False, f"Erreur pendant l'extraction: {e}", None
