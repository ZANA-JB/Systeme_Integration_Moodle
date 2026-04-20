"""
Script d'application automatique des corrections Dashboard
Applique les modifications pour :
1. Retirer config API de l'enseignant
2. Ajouter gestion fichiers pour admin
3. Implémenter mode hybride
"""

import re
from pathlib import Path

def apply_dashboard_corrections():
    """Applique les corrections au dashboard.py"""
    
    dashboard_path = Path("dashboard.py")
    
    if not dashboard_path.exists():
        print("❌ Fichier dashboard.py non trouvé")
        return False
    
    print("📖 Lecture du fichier dashboard.py...")
    with open(dashboard_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print("🔧 Application des corrections...")
    
    #  =========== CORRECTION 1 : Restreindre API aux Admins uniquement ===========
    
    # Trouver et modifier la condition d'affichage de l'API
    old_condition = 'if production_mode and st.session_state.role in ["Administrateur", "Enseignant"]:'
    new_condition = 'if production_mode and st.session_state.role == "Administrateur":'
    
    if old_condition in content:
        content = content.replace(old_condition, new_condition)
        print("✅ API Moodle restreinte aux administrateurs uniquement")
    else:
        print("⚠️  Condition API non trouvée, peut-être déjà modifiée")
    
    # =========== CORRECTION 2 : Ajouter gestion fichiers pour Admin ===========
    
    # Chercher l'emplacement après la section API dans dashboard_administrateur
    marker = '    st.markdown("---")\n    \n    st.subheader("💾 Export des Données")'
    
    if marker in content:
        # Code à insérer avant l'export
        file_management_code = '''    st.markdown("---")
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
            help="Ce paramètre définit la source des données pour tous les utilisateurs"
        )
        
        if st.button("💾 Appliquer ce Mode", type="primary"):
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
    
    # Gestion des fichiers locaux
    st.subheader("📂 Fichiers Disponibles dans le Dossier `data/`")
    
    data_folder = Path("data")
    if data_folder.exists():
        # Lister les fichiers CSV et Excel
        files = list(data_folder.glob("*.csv")) + list(data_folder.glob("*.xlsx")) + list(data_folder.glob("*.xls"))
        
        if files:
            files_data = []
            for file in files:
                try:
                    size_mb = file.stat().st_size / (1024 * 1024)
                    modified = datetime.fromtimestamp(file.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
                    files_data.append({
                        "📄 Fichier": file.name,
                        "📊 Taille": f"{size_mb:.2f} MB",
                        "🕐 Modifié": modified
                    })
                except Exception as e:
                    st.warning(f"⚠️ Erreur lecture {file.name}: {str(e)}")
            
            if files_data:
                df_files = pd.DataFrame(files_data)
                st.dataframe(df_files, use_container_width=True, hide_index=True)
                
                # Actions sur les fichiers
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**📥 Importer un Fichier**")
                    selected_file = st.selectbox(
                        "Sélectionner un fichier",
                        options=[f.name for f in files],
                        key="import_file_select"
                    )
                    
                    if st.button("📥 Importer et Traiter", type="primary"):
                        file_path = str(data_folder / selected_file)
                        with st.spinner(f"Import de {selected_file}..."):
                            try:
                                # Charger et traiter
                                df_loaded = load_data(file_path)
                                if df_loaded and len(df_loaded) == 4:
                                    df_notes, moyennes, indicators, subject_avg = df_loaded
                                    
                                    # Importer dans la base si mode production
                                    if production_mode and db_instance:
                                        user_id = st.session_state.get('user_id')
                                        db_instance.consolidate_notes(df_notes, user_id)
                                        db_instance.save_results(moyennes)
                                        db_instance.save_indicators(indicators)
                                    
                                    st.success(f"✅ {selected_file} importé avec succès!")
                                    st.metric("Étudiants", len(moyennes) if moyennes is not None else 0)
                                    st.metric("Notes", len(df_notes) if df_notes is not None else 0)
                                    st.balloons()
                                    st.rerun()
                                else:
                                    st.error("❌ Erreur lors du chargement des données")
                            except Exception as e:
                                st.error(f"❌ Erreur : {str(e)}")
                                import traceback
                                with st.expander("Détails de l'erreur"):
                                    st.code(traceback.format_exc())
                
                with col2:
                    st.markdown("**🗑️ Supprimer un Fichier**")
                    delete_file = st.selectbox(
                        "Sélectionner un fichier",
                        options=[f.name for f in files],
                        key="delete_file_select"
                    )
                    
                    delete_confirm = st.checkbox("Je confirme vouloir supprimer ce fichier", key="delete_confirm")
                    
                    if st.button("🗑️ Supprimer Définitivement", type="secondary", disabled=not delete_confirm):
                        try:
                            file_to_delete = data_folder / delete_file
                            file_to_delete.unlink()
                            st.success(f"✅ {delete_file} supprimé")
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Erreur : {str(e)}")
        else:
            st.info("📭 Aucun fichier CSV/Excel trouvé dans le dossier `data/`")
            st.markdown("""
            **💡 Pour ajouter des fichiers :**
            1. Placez vos fichiers `.csv`, `.xlsx` ou `.xls` dans le dossier `data/`
            2. Rafraîchissez cette page
            3. Utilisez le bouton "Importer" ci-dessus
            """)
    else:
        st.warning("⚠️ Dossier `data/` non trouvé")
        st.markdown("Le dossier `data/` sera créé automatiquement au premier import")
    
    st.markdown("---")
    '''
        
        content = content.replace(marker, file_management_code + '\n    ' + marker)
        print("✅ Gestion des fichiers locaux ajoutée pour l'admin")
    else:
        print("⚠️  Marqueur d'export non trouvé")
    
    # =========== CORRECTION 3 : Modifier dashboard_enseignant ===========
    
    # Ajouter sélection de source de données pour l'enseignant
    enseignant_marker = 'def dashboard_enseignant(df_notes, moyennes, indicators, subject_avg, enseignant_id=None):'
    
    if enseignant_marker in content:
        enseignant_intro = '''def dashboard_enseignant(df_notes, moyennes, indicators, subject_avg, enseignant_id=None):
    """Tableau de bord enseignant - Vue de tous les étudiants"""
    st.title("👨‍🏫 Tableau de Bord Enseignant")
    st.markdown(f"### Bienvenue, {enseignant_id or 'Enseignant'}")
    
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
    '''
        
        # Remplacer le début de la fonction enseignant
        content = re.sub(
            r'def dashboard_enseignant\(df_notes, moyennes, indicators, subject_avg, enseignant_id=None\):\s*"""Tableau de bord enseignant.*?"""[\s\S]*?st\.markdown\("---"\)',
            enseignant_intro,
            content,
            count=1
        )
        print("✅ Dashboard enseignant modifié pour utiliser le mode global")
    else:
        print("⚠️  Fonction dashboard_enseignant non trouvée")
    
    # =========== CORRECTION 4 : Initialiser extraction_mode dans main ===========
    
    # Vérifier si main.py existe et ajouter l'initialisation
    main_path = Path("src/main.py")
    if main_path.exists():
        print("📖 Lecture de src/main.py...")
        with open(main_path, 'r', encoding='utf-8') as f:
            main_content = f.read()
        
        # Chercher l'initialisation de session_state
        init_marker = "if 'db_instance' not in st.session_state:"
        
        if init_marker in main_content:
            new_init = """if 'db_instance' not in st.session_state:
        st.session_state.db_instance = db_instance
    if 'extraction_mode' not in st.session_state:
        st.session_state.extraction_mode = 'fichiers'  # Par défaut: fichiers locaux"""
            
            main_content = main_content.replace(
                init_marker + "\n        st.session_state.db_instance = db_instance",
                new_init
            )
            
            with open(main_path, 'w', encoding='utf-8') as f:
                f.write(main_content)
            
            print("✅ Initialisation extraction_mode ajoutée dans main.py")
        else:
            print("⚠️  Marqueur d'initialisation non trouvé dans main.py")
    else:
        print("⚠️  Fichier src/main.py non trouvé")
    
    # =========== Sauvegarder les modifications ===========
    
    print("💾 Sauvegarde des modifications dans dashboard.py...")
    with open(dashboard_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("\n" + "="*70)
    print("✅ CORRECTIONS APPLIQUÉES AVEC SUCCÈS !")
    print("="*70)
    print("\n📋 Résumé des modifications :")
    print("  ✅ API Moodle restreinte aux administrateurs")
    print("  ✅ Gestion des fichiers locaux ajoutée pour l'admin")
    print("  ✅ Dashboard enseignant adapté au mode global")
    print("  ✅ Initialisation du mode d'extraction")
    print("\n🔄 Prochaines étapes :")
    print("  1. Vérifier : pip install schedule")
    print("  2. Redémarrer l'application")
    print("  3. Se connecter en Admin")
    print("  4. Configurer le mode d'extraction")
    print("\n")
    
    return True


if __name__ == "__main__":
    print("\n" + "="*70)
    print("🔧 SCRIPT D'APPLICATION DES CORRECTIONS DASHBOARD")
    print("="*70)
    print("\nCe script va modifier :")
    print("  • dashboard.py")
    print("  • src/main.py")
    print("\n⚠️  SAUVEGARDE RECOMMANDÉE avant de continuer")
    print("\n")
    
    response = input("Voulez-vous continuer ? (o/n) : ")
    
    if response.lower() in ['o', 'oui', 'y', 'yes']:
        apply_dashboard_corrections()
    else:
        print("\n❌ Opération annulée")
