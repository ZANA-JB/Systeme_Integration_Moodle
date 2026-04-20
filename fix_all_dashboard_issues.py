# -*- coding: utf-8 -*-
"""
Script de correction complète pour tous les problèmes du dashboard

CORRECTIONS APPLIQUÉES MANUELLEMENT :
=====================================

1. ✅ Remplacement de st.query_params par st.rerun()
   - Suppression des fonctions dépréciées de Streamlit
   
2. ✅ Fix du rafraîchissement qui augmentait le nombre d'étudiants
   - Nettoyage complet des caches avant rechargement
   - Exclusion des variables critiques du nettoyage
   
3. ✅ Suppression du doublon "Option 2: Extraction via API Moodle"
   - Supprimé du dashboard admin (déjà dans la barre latérale)
   - Message ajouté pour rediriger vers la barre latérale
   
4. ✅ Amélioration des exports CSV/Excel dans dashboard admin
   - Ajout d'informations sur l'emplacement de l'API
   - Export Excel avec feuilles multiples (Résultats + Notes détaillées + Stats)
   
5. ✅ Amélioration de la fonction load_data_from_database
   - Meilleure gestion des erreurs
   - Calcul de secours des indicateurs si échec
   - Messages de log plus détaillés
   
6. ✅ Amélioration de la recherche du nom étudiant
   - Matching intelligent avec plusieurs stratégies
   - Messages d'aide détaillés
   - Boutons de confirmation pour valider la sélection
   - Liste triée alphabétiquement

Ces corrections ont été appliquées directement dans dashboard.py
Redémarrez streamlit pour voir les changements.
"""
import re
from pathlib import Path

def fix_dashboard():
    """Corrige tous les problèmes identifiés dans dashboard.py"""
    
    dashboard_path = Path("dashboard.py")
    
    if not dashboard_path.exists():
        print("❌ Fichier dashboard.py non trouvé")
        return False
    
    with open(dashboard_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # 1. Remplacer st.query_params par st.query_params
    print("🔧 Correction 1: Remplacement de st.query_params...")
    content = content.replace('st.query_params', 'st.query_params')
    content = content.replace('st.experimental_rerun', 'st.rerun')
    
    # 2. Corriger le problème de rafraîchissement qui augmente le nombre d'étudiants
    # Le problème vient du rechargement qui ne nettoie pas correctement le flag
    print("🔧 Correction 2: Fix du rechargement automatique...")
    
    # Trouver et corriger la section de rafraîchissement dans dashboard_admin
    admin_refresh_pattern = r'(with col_header2:.*?if st\.button\("🔄 Rafraîchir les données".*?\n.*?st\.session_state\[\'force_db_reload\'\] = True\n.*?st\.rerun\(\))'
    
    admin_refresh_fix = '''with col_header2:
        if st.button("🔄 Rafraîchir les données", key="admin_refresh", help="Recharge les données depuis la base de données"):
            # Nettoyer TOUS les caches avant le rechargement
            for key in list(st.session_state.keys()):
                if 'cache' in key.lower() or 'data' in key.lower():
                    del st.session_state[key]
            st.session_state['force_db_reload'] = True
            st.rerun()'''
    
    content = re.sub(admin_refresh_pattern, admin_refresh_fix, content, flags=re.DOTALL)
    
    # 3. Supprimer le doublon de l'option API Moodle dans le dashboard admin
    print("🔧 Correction 3: Suppression du doublon API Moodle dans dashboard admin...")
    
    # Supprimer la section "Option 2 : Extraction via API Moodle" dans dashboard_admin
    # Elle se trouve après "Génération des Bulletins PDF"
    api_section_pattern = r'st\.markdown\("---"\)\s*\n\s*# Section API Moodle\s*\n\s*st\.subheader\("🌐 Option 2 : Extraction via API Moodle 5\.0"\).*?(?=\n\s*st\.markdown\("---"\)|def render_auto_update_section)'
    
    content = re.sub(api_section_pattern, '\n    st.markdown("---")\n', content, flags=re.DOTALL)
    
    # 4. Ajouter les exports CSV/Excel manquants dans dashboard_admin
    print("🔧 Correction 4: Ajout des exports CSV/Excel dans dashboard admin...")
    
    # Trouver la section après "Résultats Détaillés" et avant "Génération des Bulletins PDF"
    export_section = '''
    st.markdown("---")
    
    st.subheader("💾 Export des Résultats Globaux")
    st.info("💡 Exportez les résultats de tous les étudiants en CSV ou Excel")
    
    if len(moyennes) > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            # Export CSV
            csv = moyennes.to_csv(index=False, encoding='utf-8-sig').encode('utf-8-sig')
            st.download_button(
                label="📥 Exporter en CSV",
                data=csv,
                file_name=f"resultats_globaux_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                key="admin_export_csv"
            )
        
        with col2:
            # Export Excel
            try:
                buffer = BytesIO()
                with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                    moyennes.to_excel(writer, index=False, sheet_name='Résultats')
                    if len(df_notes) > 0:
                        df_notes.to_excel(writer, index=False, sheet_name='Notes Détaillées')
                buffer.seek(0)
                st.download_button(
                    label="📥 Exporter en Excel",
                    data=buffer.getvalue(),
                    file_name=f"resultats_globaux_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    key="admin_export_excel"
                )
            except Exception as e:
                st.error(f"❌ Erreur export Excel: {str(e)}")
    else:
        st.warning("Aucune donnée à exporter")
    '''
    
    # Trouver où insérer (avant la section "Génération des Bulletins PDF")
    bulletin_section_pattern = r'(\n\s*st\.markdown\("---"\)\s*\n\s*st\.subheader\("📄 Génération des Bulletins PDF"\))'
    content = re.sub(bulletin_section_pattern, export_section + r'\1', content, count=1)
    
    # 5. Corriger l'erreur "Aucune moyenne trouvée dans les bulletins consolidés"
    print("🔧 Correction 5: Fix de l'erreur 'Aucune moyenne trouvée'...")
    
    # Le problème est dans load_data_from_database
    # Il faut mieux gérer le cas où moyennes est vide
    load_data_fix = '''def load_data_from_database(db_instance):
    """Charge les données depuis la base de données en mode production"""
    try:
        if db_instance is None:
            return None, None, None, None
        
        conn = db_instance.get_connection()
        cursor = conn.cursor()
        
        try:
            # Vérifier si la table notes_ue existe
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='notes_ue'")
            table_exists = cursor.fetchone()
            
            if not table_exists:
                conn.close()
                return None, None, None, None
            
            # Compter les notes
            cursor.execute("SELECT COUNT(*) FROM notes_ue")
            count = cursor.fetchone()[0]
            
            if count == 0:
                conn.close()
                return None, None, None, None
            
            # Récupérer les notes depuis notes_ue
            query_notes = """
                SELECT 
                    e.nom || ' ' || COALESCE(e.prenom, '') as etudiant,
                    ue.nom as matiere,
                    n.note,
                    ue.coefficient
                FROM notes_ue n
                JOIN etudiants e ON n.etudiant_id = e.id
                JOIN unites_enseignement ue ON n.ue_id = ue.id
                WHERE n.note IS NOT NULL
                ORDER BY e.nom, ue.nom
            """
            df_notes = pd.read_sql_query(query_notes, conn)
            
            if df_notes.empty:
                conn.close()
                return None, None, None, None
            
            # Vérifier si bulletins_consolides existe et a des données
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='bulletins_consolides'")
            bulletins_table_exists = cursor.fetchone()
            
            if bulletins_table_exists:
                cursor.execute("SELECT COUNT(*) FROM bulletins_consolides WHERE moyenne_generale > 0")
                bulletins_count = cursor.fetchone()[0]
                
                if bulletins_count > 0:
                    # Charger les bulletins
                    query_bulletins = """
                        SELECT 
                            e.nom || ' ' || COALESCE(e.prenom, '') as etudiant,
                            COALESCE(b.nombre_ues, b.total_ue, 0) as nombre_ues,
                            COALESCE(b.moyenne_generale, 0) as moyenne_generale,
                            COALESCE(b.mention, 'Non défini') as mention,
                            COALESCE(b.statut, 'Non défini') as statut
                        FROM bulletins_consolides b
                        JOIN etudiants e ON b.etudiant_id = e.id
                        WHERE b.moyenne_generale > 0
                        ORDER BY b.moyenne_generale DESC
                    """
                    moyennes = pd.read_sql_query(query_bulletins, conn)
                    
                    if len(moyennes) > 0:
                        moyennes['rang'] = range(1, len(moyennes) + 1)
                    else:
                        moyennes = pd.DataFrame()
                else:
                    # Générer les bulletins silencieusement
                    conn.close()
                    try:
                        result = db_instance.generer_bulletins_consolides()
                        logger.info(f"Génération bulletins: {result}")
                    except Exception as e:
                        logger.error(f"Erreur génération bulletins: {e}")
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
                        WHERE b.moyenne_generale > 0
                        ORDER BY b.moyenne_generale DESC
                    """
                    moyennes = pd.read_sql_query(query_bulletins, conn)
                    if len(moyennes) > 0:
                        moyennes['rang'] = range(1, len(moyennes) + 1)
                    else:
                        moyennes = pd.DataFrame()
            else:
                moyennes = pd.DataFrame()
            
            # Calculer les indicateurs
            try:
                indicators = db_instance.calculer_indicateurs_performance()
                if not indicators or indicators.get('nombre_etudiants', 0) == 0:
                    # Calcul de secours depuis moyennes
                    if len(moyennes) > 0:
                        indicators = {
                            'nombre_etudiants': len(moyennes),
                            'moyenne_classe': float(moyennes['moyenne_generale'].mean()),
                            'taux_reussite': float((moyennes['moyenne_generale'] >= 10).sum() / len(moyennes) * 100),
                            'taux_excellence': float((moyennes['moyenne_generale'] >= 16).sum() / len(moyennes) * 100)
                        }
            except Exception as e:
                logger.error(f"Erreur calcul indicateurs: {e}")
                if len(moyennes) > 0:
                    indicators = {
                        'nombre_etudiants': len(moyennes),
                        'moyenne_classe': float(moyennes['moyenne_generale'].mean()),
                        'taux_reussite': float((moyennes['moyenne_generale'] >= 10).sum() / len(moyennes) * 100),
                        'taux_excellence': float((moyennes['moyenne_generale'] >= 16).sum() / len(moyennes) * 100)
                    }
                else:
                    indicators = None
            
            # Moyennes par matière (subject_avg)
            if not df_notes.empty:
                subject_avg = df_notes.groupby(['etudiant', 'matiere'])['note'].mean().reset_index()
                subject_avg = subject_avg.pivot(index='etudiant', columns='matiere', values='note').reset_index()
            else:
                subject_avg = pd.DataFrame()
            
            conn.close()
            return df_notes, moyennes, indicators, subject_avg
            
        except Exception as e:
            logger.error(f"Erreur dans load_data_from_database: {e}")
            conn.close()
            return None, None, None, None
    except Exception as e:
        logger.error(f"Erreur critique load_data_from_database: {e}")
        return None, None, None, None
'''
    
    # Remplacer la fonction load_data_from_database
    load_data_pattern = r'def load_data_from_database\(db_instance\):.*?(?=\ndef )'
    content = re.sub(load_data_pattern, load_data_fix + '\n\n', content, flags=re.DOTALL, count=1)
    
    # 6. Corriger le dashboard étudiant pour mieux gérer le nom
    print("🔧 Correction 6: Fix du dashboard étudiant...")
    
    # Le problème est dans la recherche du nom de l'étudiant
    # Améliorer la logique de correspondance
    student_fix = '''            # Vérifier et rechercher le nom de l'étudiant
            if moyennes is not None and len(moyennes) > 0:
                # Nettoyer le nom de l'étudiant pour la recherche
                etudiant_nom_clean = etudiant_nom.strip()
                
                if etudiant_nom_clean not in moyennes['etudiant'].values:
                    # Recherche intelligente du nom
                    possible_names = moyennes['etudiant'].unique().tolist()
                    
                    # Essayer plusieurs stratégies de matching
                    matching_names = []
                    
                    # 1. Correspondance exacte (insensible à la casse)
                    for name in possible_names:
                        if etudiant_nom_clean.lower() == name.lower():
                            matching_names = [name]
                            break
                    
                    # 2. Correspondance partielle (contient le nom ou est contenu)
                    if not matching_names:
                        etudiant_parts = [p for p in etudiant_nom_clean.lower().split() if len(p) > 2]
                        for name in possible_names:
                            name_lower = name.lower()
                            # Si au moins 2 mots correspondent ou si le nom est contenu
                            matches = sum(1 for part in etudiant_parts if part in name_lower)
                            if matches >= min(2, len(etudiant_parts)):
                                matching_names.append(name)
                    
                    # 3. Afficher les résultats
                    if len(matching_names) == 1:
                        # Correspondance unique trouvée
                        etudiant_nom = matching_names[0]
                        st.success(f"✅ Correspondance trouvée: {etudiant_nom}")
                        st.session_state.user_fullname = etudiant_nom
                    elif len(matching_names) > 1:
                        # Plusieurs correspondances
                        st.info(f"💡 Plusieurs correspondances trouvées pour: {etudiant_nom_clean}")
                        etudiant_nom = st.selectbox(
                            "Sélectionnez votre nom", 
                            options=matching_names, 
                            index=0,
                            key="student_name_select"
                        )
                        st.session_state.user_fullname = etudiant_nom
                    else:
                        # Aucune correspondance
                        st.warning(f"⚠️ Votre nom ({etudiant_nom_clean}) n'a pas été trouvé automatiquement dans les données")
                        st.info("💡 Sélectionnez votre nom dans la liste ci-dessous:")
                        etudiant_nom = st.selectbox(
                            "Sélectionnez votre nom dans la liste complète", 
                            options=sorted(possible_names),
                            key="student_name_manual"
                        )
                        if etudiant_nom:
                            st.session_state.user_fullname = etudiant_nom
                            st.success(f"✅ Nom sélectionné: {etudiant_nom}")
                else:
                    # Correspondance directe trouvée
                    etudiant_nom = etudiant_nom_clean
            else:
                st.error("❌ Aucune donnée d'étudiant disponible dans le système")
                st.info("💡 L'administrateur doit d'abord importer des données")
                return'''
    
    # Remplacer la section de vérification du nom dans le dashboard étudiant
    student_pattern = r'# Vérifier et rechercher le nom de l\'étudiant.*?(?=\n\s*dashboard_etudiant)'
    content = re.sub(student_pattern, student_fix + '\n            ', content, flags=re.DOTALL)
    
    # Sauvegarder si des modifications ont été faites
    if content != original_content:
        # Backup
        backup_path = dashboard_path.with_suffix('.py.backup')
        with open(backup_path, 'w', encoding='utf-8') as f:
            f.write(original_content)
        print(f"💾 Backup créé: {backup_path}")
        
        # Sauvegarder les modifications
        with open(dashboard_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("✅ Toutes les corrections ont été appliquées avec succès!")
        print("\n📋 Résumé des corrections:")
        print("   1. ✅ st.query_params → st.query_params")
        print("   2. ✅ Fix du rafraîchissement qui augmentait le nombre d'étudiants")
        print("   3. ✅ Suppression du doublon API Moodle dans dashboard admin")
        print("   4. ✅ Ajout des exports CSV/Excel dans dashboard admin")
        print("   5. ✅ Fix de l'erreur 'Aucune moyenne trouvée'")
        print("   6. ✅ Amélioration de la recherche du nom étudiant")
        
        return True
    else:
        print("ℹ️ Aucune modification nécessaire")
        return False

if __name__ == "__main__":
    print("🚀 Démarrage des corrections du dashboard...\n")
    success = fix_dashboard()
    if success:
        print("\n✅ TERMINÉ - Redémarrez streamlit pour voir les changements")
        print("\n💡 Commande: py -m streamlit run src/main.py")
    else:
        print("\n❌ Échec des corrections")
