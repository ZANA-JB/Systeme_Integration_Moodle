"""
Minimal placeholder dashboard module used as a safe import target while the full dashboard is restored.

This file intentionally keeps a small surface area: it provides two helper stubs that the rest of the
application may call (`load_data_from_database`, `load_data`) and a lightweight `main()` that displays
a friendly message in Streamlit. Replace with the full dashboard when ready.
"""

import streamlit as st
from pathlib import Path


def load_data_from_database(db_instance):
    """Retourne des valeurs vides si la base n'est pas prête (stub)."""
    try:
        return None, None, None, None
    except Exception:
        return None, None, None, None


def load_data(file_path):
    """Lecture minimale de fichier (stub)."""
    try:
        if not Path(file_path).exists():
            return None, None, None, None
        return None, None, None, None
    except Exception:
        return None, None, None, None


def main():
    """Entrypoint simple pour que `src/main.py` puisse appeler `dashboard_main()` sans erreur."""
    st.set_page_config(page_title="Dashboard (restauré)", page_icon="📌", layout="wide")
    st.title("Tableau de bord — Version restaurée (temporaire)")
    st.info("Le tableau de bord principal est en cours de restauration. Cette vue est temporaire.")
    st.markdown("---")
    st.write("Utilisez le menu latéral pour importer des fichiers CSV/Excel ou basculer en mode production.")

    # --- UX requirements implemented in the placeholder ---
    # 1) Welcome page only when no file selected
    # 2) Admin multi-file uploader visible on welcome and admin flows
    # 3) Student selector defaults to first DB student and persists in st.session_state['student_dashboard_selector']

    # Ensure session keys exist
    if 'selected_file' not in st.session_state:
        st.session_state['selected_file'] = None
    if 'student_dashboard_selector' not in st.session_state:
        st.session_state['student_dashboard_selector'] = None
    if 'role' not in st.session_state:
        st.session_state['role'] = None
    if 'db_instance' not in st.session_state:
        st.session_state['db_instance'] = None

    db = st.session_state.get('db_instance')

    # Helper: get students list from DB or session cache
    def get_students_list():
        # Try DB methods safely
        try:
            if db is not None:
                if hasattr(db, 'list_students'):
                    return [s['nom'] for s in db.list_students()]
                if hasattr(db, 'get_all_students'):
                    return [s['nom'] for s in db.get_all_students()]
        except Exception:
            pass
        # Fallback to session-stored list
        return st.session_state.get('students_list', [])

    students = get_students_list()

    # Initialize student selector to first student if available
    if students and not st.session_state.get('student_dashboard_selector'):
        st.session_state['student_dashboard_selector'] = students[0]

    # Admin uploader widget (visible both on welcome and admin dashboard)
    def render_admin_uploader():
        st.markdown("### Import Multi-Fichiers CSV (Admin)")
        uploaded = st.file_uploader("Importer plusieurs fichiers CSV/Excel", type=['csv', 'xlsx', 'xls'], accept_multiple_files=True, key='admin_multi_csv_upload')
        if uploaded:
            st.success(f"{len(uploaded)} fichier(s) sélectionné(s) pour import")
            # If in production with DB, attempt to process; otherwise show a message
            if db is not None and hasattr(db, 'consolidate_notes'):
                try:
                    for f in uploaded:
                        # In the placeholder we do not implement full import; just acknowledge
                        st.info(f"Traitement (placeholder) : {f.name}")
                    st.success("Import placeholder terminé. (En production, les fichiers seraient consolidés dans la BD)")
                except Exception as e:
                    st.error(f"Erreur placeholder import: {e}")
            else:
                st.info("Mode développement: les fichiers sont listés mais non importés dans la base (placeholder).")

    # Determine whether to show welcome page: shown when no file selected AND not in production with DB data
    show_welcome = False
    if not st.session_state.get('selected_file'):
        # If DB exists and has data, consider file selected implicitly
        has_db_data = False
        try:
            if db is not None and hasattr(db, 'has_data'):
                has_db_data = db.has_data()
        except Exception:
            has_db_data = False
        show_welcome = not has_db_data

    # Render per-role dashboards
    role = st.session_state.get('role')

    if show_welcome:
        st.header("Bienvenue — Page d'accueil")
        st.write("Aucune source de données sélectionnée. Importez des fichiers ou connectez-vous à Moodle.")
        # show admin uploader on welcome
        if role == 'Administrateur' or role is None:
            render_admin_uploader()
        st.markdown("---")
        st.info("Cette page s'affiche uniquement si aucun fichier n'est sélectionné et si la base de données ne contient pas de données.")
        return

    # If we reach here, either a file is selected or DB has data
    if role == 'Administrateur':
        st.header("Tableau de bord Administrateur (restauré - placeholder)")
        render_admin_uploader()

        st.markdown("---")
        st.subheader("Sélecteur d'étudiant pour consultation")
        if students:
            sel = st.selectbox("Choisir un étudiant", options=students, index=0 if st.session_state['student_dashboard_selector'] is None else max(0, students.index(st.session_state['student_dashboard_selector'])) , key='student_select_box')
            # Persist selection
            st.session_state['student_dashboard_selector'] = sel
            st.write(f"Étudiant sélectionné: {sel}")
        else:
            st.info("Aucune liste d'étudiants disponible (placeholder)")

    elif role == 'Enseignant':
        st.header("Tableau de bord Enseignant (restauré - placeholder)")
        st.subheader("Sélecteur d'étudiant")
        if students:
            sel = st.selectbox("Choisir un étudiant", options=students, index=0 if st.session_state['student_dashboard_selector'] is None else max(0, students.index(st.session_state['student_dashboard_selector'])) , key='teacher_student_select')
            st.session_state['student_dashboard_selector'] = sel
            st.write(f"Étudiant sélectionné: {sel}")
        else:
            st.info("Aucune liste d'étudiants disponible (placeholder)")

    elif role == 'Étudiant' or role == 'Etudiant':
        st.header("Tableau de bord Étudiant (restauré - placeholder)")
        current = st.session_state.get('student_dashboard_selector') or (students[0] if students else None)
        if current:
            st.write(f"Affichage des données pour : {current} (placeholder)")
        else:
            st.info("Aucune donnée étudiant disponible (placeholder)")
    else:
        st.header("Tableau de bord (restauré - placeholder)")
        st.info("Rôle non défini — connectez-vous pour voir le tableau de bord adapté")
    if st.button("🔄 Rafraîchir la page (test)"):
        # `st.experimental_rerun` may not exist in all Streamlit versions; provide a safe fallback.
        rerun = getattr(st, "experimental_rerun", None)
        if callable(rerun):
            try:
                rerun()
            except Exception:
                st.info("Veuillez actualiser la page manuellement (F5).")
        else:
            # No rerun available: ask user to refresh the browser
            st.info("Veuillez actualiser la page manuellement (F5).")

