"""
Gestionnaire d'import multi-fichiers CSV Moodle avec fusion automatique
Système intelligent pour l'import de notes par matière depuis Moodle
"""
import pandas as pd
import re
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CSVImportManager:
    """Gestion de l'import multiple de fichiers CSV Moodle avec fusion automatique"""
    
    def __init__(self, db_instance):
        """
        Initialise le gestionnaire d'import
        
        Args:
            db_instance: Instance de ResultsDatabase
        """
        self.db = db_instance
        self.imported_files = []
        self.metadata_cache = {}
        
    def extract_metadata_from_filename(self, filename: str) -> Dict[str, str]:
        """
        Extrait métadonnées - FORMAT MOODLE RÉEL
        
        Exemples:
        - "Sujet d'examen UE 1 Elaboration de projet-Juin 2025_Sujet d'Examen UE 1 Elaboration de Projet-notes.xlsx"
        - "TypeEval_CodeUE_NomUE_Session_notes.csv"
        """

        try:
            base_name = Path(filename).stem
            metadata = {
                'type_evaluation': 'Examen',
                'code_ue': 'UE_INCONNU',
                'nom_ue': 'Matière Inconnue',
                'session': 'Session Inconnue',
                'fichier_original': filename,
                'date_import': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }

            # Support strict pattern: TypeEval_CodeUE_NomUE_Session_notes
            # Exemple: Examen_UE3_GestionEntreprise_Juin2025_notes
            pattern = r'^(?P<type>[^_]+)_UE(?P<number>\d+)_?(?P<nom>[^_]+)_(?P<session>[^_]+)_notes'
            m = re.search(pattern, base_name, re.IGNORECASE)
            if m:
                metadata['type_evaluation'] = m.group('type').capitalize() if m.group('type') else metadata['type_evaluation']
                metadata['code_ue'] = f"UE{m.group('number')}"
                metadata['nom_ue'] = m.group('nom').replace('_', ' ').strip()
                metadata['session'] = m.group('session')
                logger.info(f"✓ Parsed filename pattern: {metadata['code_ue']} - {metadata['nom_ue']} ({metadata['session']})")
                return metadata
            
            # FORMAT MOODLE: "Sujet d'examen UE X NomMatiere-Session_..."
            # Extraire UE
            ue_match = re.search(r'UE\s*(\d+)', base_name, re.IGNORECASE)
            if ue_match:
                metadata['code_ue'] = f"UE{ue_match.group(1)}"
            
            # Extraire année/session
            year_match = re.search(r'(Juin|Septembre|Janvier|Décembre)?\s*20\d{2}', base_name, re.IGNORECASE)
            if year_match:
                metadata['session'] = year_match.group(0)
                annee_match = re.search(r'20\d{2}', year_match.group(0))
                if annee_match:
                    metadata['annee'] = annee_match.group(0)
            
            # Extraire nom UE (entre UE X et tiret ou underscore)
            nom_match = re.search(r'UE\s*\d+\s+(.+?)[-_]', base_name, re.IGNORECASE)
            if nom_match:
                metadata['nom_ue'] = nom_match.group(1).strip()
            else:
                # Prendre le début du nom de fichier
                metadata['nom_ue'] = base_name.split('-')[0].split('_')[0][:50]
            
            # Type d'évaluation
            if any(word in base_name.lower() for word in ['examen', 'exam', 'test']):
                metadata['type_evaluation'] = 'Examen'
            elif any(word in base_name.lower() for word in ['tp', 'td', 'pratique']):
                metadata['type_evaluation'] = 'TP'
            elif 'controle' in base_name.lower():
                metadata['type_evaluation'] = 'Contrôle continu'
            
            logger.info(f"✓ Métadonnées: {metadata['code_ue']} - {metadata['nom_ue']} ({metadata['session']})")
            return metadata
            
        except Exception as e:
            logger.error(f"❌ Erreur métadonnées: {str(e)}")
            return {
                'type_evaluation': 'Examen',
                'code_ue': 'UE_AUTO',
                'nom_ue': Path(filename).stem[:50],
                'session': datetime.now().strftime('%Y'),
                'fichier_original': filename,
                'date_import': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
    
    def load_csv_file(self, file_path: str) -> Tuple[pd.DataFrame, Dict]:
        """
        Charge un fichier CSV et extrait les colonnes
        
        Args:
            file_path: Chemin vers le fichier CSV
            
        Returns:
            Tuple (DataFrame, métadonnées)
        """
        try:
            # Extraire métadonnées du nom de fichier
            metadata = self.extract_metadata_from_filename(file_path)
            
            # Lire le CSV avec différents encodages et séparateurs
            # PRIORITÉ AU TAB pour les exports Moodle
            encodings = ['utf-8', 'utf-8-sig', 'latin-1', 'iso-8859-1', 'cp1252', 'windows-1252']
            separators = ['\t', ',', ';', '|']  # TAB en premier !
            df = None
            used_encoding = None
            used_sep = None
            
            # FICHIER EXCEL (.xlsx, .xls)
            file_ext = Path(file_path).suffix.lower()
            if file_ext in ['.xlsx', '.xls']:
                try:
                    logger.info(f"📊 Détection fichier Excel: {file_ext}")
                    df = pd.read_excel(file_path, engine='openpyxl' if file_ext == '.xlsx' else None)
                    used_encoding = 'Excel'
                    used_sep = 'Excel'
                    logger.info(f"✅ Excel chargé: {len(df.columns)} colonnes, {len(df)} lignes")
                except Exception as e:
                    logger.error(f"❌ Erreur lecture Excel: {e}")
                    raise Exception(f"Impossible de lire le fichier Excel: {e}")
            else:
                # FICHIER CSV/TSV
                for encoding in encodings:
                    for sep in separators:
                        try:
                            test_df = pd.read_csv(file_path, encoding=encoding, sep=sep, nrows=5)
                            if len(test_df.columns) > 1 and len(test_df) > 0:
                                df = pd.read_csv(file_path, encoding=encoding, sep=sep)
                                used_encoding = encoding
                                used_sep = 'TAB' if sep == '\t' else sep
                                logger.info(f"✅ CSV chargé: encoding={encoding}, séparateur={used_sep}")
                                logger.info(f"   {len(df.columns)} colonnes, {len(df)} lignes")
                                break
                        except Exception as e:
                            continue
                    if df is not None and len(df.columns) > 1:
                        break
            
            if df is None or len(df.columns) <= 1:
                raise Exception("Impossible de lire le fichier avec les encodages/séparateurs disponibles")
            
            # Nettoyer les noms de colonnes - TRÈS IMPORTANT
            df.columns = [str(col).strip() for col in df.columns]
            
            logger.info(f"📋 Colonnes brutes: {list(df.columns)}")
            logger.info(f"📊 Nombre de colonnes: {len(df.columns)}")
            logger.info(f"📊 Nombre de lignes: {len(df)}")
            
            # Afficher un aperçu des 3 premières lignes
            logger.info(f"📋 Aperçu des données:")
            for idx in range(min(3, len(df))):
                row_dict = df.iloc[idx].to_dict()
                logger.info(f"  Ligne {idx}: {row_dict}")
            
            # Détecter et renommer les colonnes importantes
            df = self._normalize_columns(df)
            
            logger.info(f"✓ CSV chargé: {len(df)} lignes, colonnes finales: {list(df.columns)}")
            
            return df, metadata
            
        except Exception as e:
            logger.error(f"❌ Erreur chargement CSV: {str(e)}")
            raise
    
    def _normalize_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Normalise les noms de colonnes - FORMAT MOODLE COMPLET
        
        Gère les colonnes:
        - Nom, Prénom
        - État, Commencé le, Terminé, Temps utilisé
        - Note/20,00
        - Q.1/50 ... Q.50/50 (questions individuelles)
        """
        column_mapping = {}
        
        logger.info(f"📋 NORMALISATION FORMAT MOODLE")
        logger.info(f"   Colonnes: {list(df.columns)}")
        
        for col_idx, col in enumerate(df.columns):
            col_str = str(col).strip()
            col_lower = col_str.lower()
            col_norm = col_lower
            
            # Enlever accents
            for old, new in [('é','e'),('è','e'),('ê','e'),('à','a'),('â','a'),('ô','o'),('ù','u'),('î','i'),('ï','i')]:
                col_norm = col_norm.replace(old, new)
            
            # 1. DÉTECTION NOM
            if 'nom' in col_norm and 'prenom' not in col_norm:
                if 'nom_famille' not in column_mapping.values():
                    column_mapping[col] = 'nom_famille'
                    logger.info(f"   ✅ '{col_str}' → nom_famille")
                    continue
            
            # 2. DÉTECTION PRÉNOM
            if 'prenom' in col_norm or 'prénom' in col_lower:
                column_mapping[col] = 'prenom'
                logger.info(f"   ✅ '{col_str}' → prenom")
                continue
            
            # 3. DÉTECTION NOTE FINALE (Note/20,00 ou Note/20)
            if ('note' in col_norm and ('20' in col_str or '/20' in col_str)) or ('moyenne' in col_norm):
                column_mapping[col] = 'note'
                logger.info(f"   ✅ '{col_str}' → note")
                continue
            
            # 4. AUTRES COLONNES MOODLE
            if 'etat' in col_norm or 'état' in col_lower:
                column_mapping[col] = 'etat'
            elif 'commence' in col_norm:
                column_mapping[col] = 'commence_le'
            elif 'termine' in col_norm:
                column_mapping[col] = 'termine_le'
            elif 'temps' in col_norm:
                column_mapping[col] = 'temps_utilise'
            
        # CONSTRUCTION DU NOM COMPLET si Nom + Prénom séparés
        if 'prenom' in column_mapping.values() and 'nom_famille' in column_mapping.values():
            logger.info(f"   ✅ Nom et Prénom détectés séparément, création du nom_complet")
            # On va créer une colonne 'nom' en combinant prénom + nom
            prenom_col = [k for k, v in column_mapping.items() if v == 'prenom'][0]
            nom_col = [k for k, v in column_mapping.items() if v == 'nom_famille'][0]
            df['nom'] = df[prenom_col].astype(str) + ' ' + df[nom_col].astype(str)
            column_mapping['nom_combiné'] = 'nom'
        
        # FALLBACK: Si pas de mapping nom, détecter par contenu
        if 'nom' not in column_mapping.values() and 'nom_famille' not in column_mapping.values():
            logger.info("   ⚠️ Pas de colonne 'nom' détectée, analyse du contenu...")
            for col in df.columns:
                if col in column_mapping:
                    continue
                # Vérifier si c'est du texte (pas que des nombres)
                sample = df[col].dropna().head(10)
                is_text = False
                for val in sample:
                    val_str = str(val).strip()
                    if val_str and len(val_str) > 2 and any(c.isalpha() for c in val_str):
                        try:
                            float(val_str.replace(',', '.'))
                        except:
                            is_text = True
                            break
                
                if is_text:
                    column_mapping[col] = 'nom'
                    logger.info(f"      ✅ '{col}' → mappé comme 'nom' (détection par contenu texte)")
                    break
        
        if 'note' not in column_mapping.values():
            logger.info("   ⚠️ Pas de colonne 'note' détectée, analyse du contenu...")
            for col in df.columns:
                if col in column_mapping:
                    continue
                # Vérifier si c'est numérique
                sample = df[col].dropna().head(10)
                is_numeric = False
                for val in sample:
                    try:
                        val_str = str(val).replace(',', '.').strip()
                        if '/' in val_str:
                            val_str = val_str.split('/')[0]
                        num = float(val_str)
                        if 0 <= num <= 100:  # Plausible comme note
                            is_numeric = True
                            break
                    except:
                        continue
                
                if is_numeric:
                    column_mapping[col] = 'note'
                    logger.info(f"      ✅ '{col}' → mappé comme 'note' (détection par contenu numérique)")
                    break
        
        # Vérifier qu'on a au moins un nom (nom OU nom_famille+prenom)
        has_nom = 'nom' in column_mapping.values() or 'nom' in df.columns
        if not has_nom:
            logger.error("❌ AUCUNE colonne NOM détectée!")
            logger.error(f"   Colonnes: {list(df.columns)}")
            if len(df) > 0:
                logger.error(f"   Exemple: {df.iloc[0].to_dict()}")
        
        if 'note' not in column_mapping.values():
            logger.error("❌ IMPOSSIBLE de détecter une colonne NOTE!")
            logger.error(f"   Colonnes disponibles: {list(df.columns)}")
            logger.error(f"   Première ligne: {df.iloc[0].to_dict() if len(df) > 0 else 'vide'}")
        
        # Renommer les colonnes
        if column_mapping:
            df = df.rename(columns=column_mapping)
            logger.info(f"✅ MAPPING RÉUSSI: {column_mapping}")
            logger.info(f"   Colonnes finales: {list(df.columns)}")
        else:
            logger.error("❌ AUCUNE colonne n'a pu être mappée!")
        
        return df
    
    def import_csv_to_database(self, file_path: str, cohorte_id: Optional[int] = None, 
                               importe_par: Optional[int] = None,
                               create_if_missing: bool = False) -> bool:
        """
        Importe un fichier CSV - AVEC CONTRÔLE ENSEIGNANT
        
        Args:
            file_path: Chemin du fichier CSV
            cohorte_id: ID de la cohorte
            importe_par: ID utilisateur (OBLIGATOIRE pour traçabilité)
            
        Returns:
            True si succès
        """
        # AVERTISSEMENT si pas d'utilisateur (recommandé mais pas obligatoire)
        if not importe_par:
            logger.warning("⚠️ Import sans utilisateur authentifié")
            logger.warning("   RECOMMANDATION: L'enseignant devrait se connecter avant d'importer")
            importe_par = None  # Permettre l'import en mode dégradé
        
        try:
            # Charger le CSV et métadonnées
            df, metadata = self.load_csv_file(file_path)
            
            if df is None or len(df) == 0:
                logger.error("❌ Fichier vide ou invalide")
                return False
            
            # Créer/récupérer UE (avec enseignant si disponible)
            ue_id = self._get_or_create_ue(
                code=metadata['code_ue'],
                nom=metadata['nom_ue'],
                session=metadata['session'],
                enseignant_id=importe_par,  # Peut être None
                create_if_missing=create_if_missing
            )
            
            if importe_par:
                logger.info(f"✅ UE '{metadata['nom_ue']}' associée à l'utilisateur {importe_par}")
            else:
                if ue_id:
                    logger.info(f"✅ UE '{metadata['nom_ue']}' créée (sans enseignant)")
                else:
                    logger.warning(f"⚠️ UE '{metadata['nom_ue']}' introuvable et la création automatique est désactivée. Import annulé pour {file_path}.")
                    return False
            
            # Insérer les notes
            notes_importees = 0
            lignes_sans_nom = 0
            lignes_sans_note = 0
            
            logger.info(f"📝 Traitement de {len(df)} lignes...")
            
            for idx, row in df.iterrows():
                try:
                    # Extraire le nom de l'étudiant
                    nom_etudiant = self._extract_student_name(row)
                    if not nom_etudiant:
                        lignes_sans_nom += 1
                        if idx < 3:  # Log détaillé pour les 3 premières
                            logger.warning(f"⚠️ Ligne {idx}: NOM MANQUANT")
                            logger.warning(f"   Données: {dict(row)}")
                        continue
                    
                    # Extraire la note
                    note = self._extract_note(row)
                    if note is None:
                        lignes_sans_note += 1
                        if idx < 3:  # Log détaillé pour les 3 premières
                            logger.warning(f"⚠️ Ligne {idx}: NOTE MANQUANTE pour '{nom_etudiant}'")
                            note_col = [k for k, v in row.items() if 'note' in str(k).lower()]
                            if note_col:
                                logger.warning(f"   Valeur dans colonne note: '{row[note_col[0]]}'")
                        continue
                    
                    # Récupérer ou créer l'étudiant (passer la ligne pour matching par email/numero si disponible)
                    etudiant_id = self._get_or_create_student(nom_etudiant, cohorte_id, row)
                    
                    if not etudiant_id:
                        logger.error(f"❌ Impossible de créer l'étudiant: {nom_etudiant}")
                        continue
                    
                    # Insérer la note
                    self._insert_note(
                        etudiant_id=etudiant_id,
                        ue_id=ue_id,
                        note=note,
                        metadata=metadata,
                        row_data=row,
                        importe_par=importe_par
                    )
                    
                    notes_importees += 1
                    if idx < 5 or notes_importees % 10 == 0:  # Log périodique
                        logger.info(f"  ✓ Note {notes_importees}: {nom_etudiant} = {note}/20")
                    
                except Exception as e:
                    # Log l'erreur mais continue le traitement
                    error_nom = nom_etudiant if 'nom_etudiant' in locals() else 'N/A'
                    error_note = note if 'note' in locals() else 'N/A'
                    logger.warning(f"⚠️ Ligne {idx} ignorée - {error_nom}: {str(e)}")
                    continue
            
            # Rapport final détaillé
            taux_reussite = (notes_importees / len(df) * 100) if len(df) > 0 else 0
            logger.info(f"""
            ═══════════════════════════════════════
            📊 RAPPORT D'IMPORT - {Path(file_path).name}
            ═══════════════════════════════════════
            ✅ Notes importées: {notes_importees}
            ⚠️  Lignes sans nom: {lignes_sans_nom}
            ⚠️  Lignes sans note: {lignes_sans_note}
            📁 Total lignes: {len(df)}
            📊 Taux de réussite: {taux_reussite:.1f}%
            📚 UE: {metadata['code_ue']} - {metadata['nom_ue']}
            📅 Session: {metadata['session']}
            ═══════════════════════════════════════
            """)
            
            if lignes_sans_nom > 0:
                logger.warning(f"⚠️ {lignes_sans_nom} lignes ignorées car nom manquant")
            if lignes_sans_note > 0:
                logger.warning(f"⚠️ {lignes_sans_note} lignes ignorées car note manquante ou invalide")
            
            # Enregistrer l'import dans l'historique
            self._log_import(file_path, notes_importees, metadata, importe_par)
            
            # Ajouter aux fichiers importés
            self.imported_files.append({
                'file': file_path,
                'metadata': metadata,
                'notes_count': notes_importees
            })
            
            logger.info(f"✅ Import réussi: {notes_importees} notes importées depuis {Path(file_path).name}")
            
            # Après un import single-file, générer les bulletins consolidés et calculer
            # automatiquement les indicateurs pour que le dashboard reflète les
            # changements immédiatement (comportement équivalent à import_multiple_csv).
            try:
                self._merge_student_data(cohorte_id)
            except Exception as e:
                logger.warning(f"⚠️ Échec génération bulletins/indicateurs après import (non bloquant): {e}")

            # Forcer la synchronisation immédiate
            self._force_dashboard_refresh()
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur import CSV: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def import_multiple_csv(self, file_paths: List[str], cohorte_id: Optional[int] = None,
                           importe_par: Optional[int] = None,
                           create_if_missing: bool = False) -> Dict:
        """
        Importe plusieurs fichiers CSV et fusionne automatiquement les données
        
        Args:
            file_paths: Liste des chemins de fichiers CSV
            cohorte_id: ID de la cohorte
            importe_par: ID de l'utilisateur
            
        Returns:
            Statistiques d'import
        """
        stats = {
            'total_files': len(file_paths),
            'success': 0,
            'failed': 0,
            'total_notes': 0,
            'ues_imported': []
        }
        
        for file_path in file_paths:
            logger.info(f"📂 Import de {Path(file_path).name}...")
            
            if self.import_csv_to_database(file_path, cohorte_id, importe_par, create_if_missing=create_if_missing):
                stats['success'] += 1
                # Récupérer les métadonnées du dernier import
                if self.imported_files:
                    last_import = self.imported_files[-1]
                    stats['total_notes'] += last_import['notes_count']
                    stats['ues_imported'].append(last_import['metadata']['nom_ue'])
            else:
                stats['failed'] += 1
        
        # Fusionner automatiquement les données
        logger.info("🔄 Fusion automatique des données par étudiant...")
        self._merge_student_data(cohorte_id)
        
        logger.info(f"""
        ✅ IMPORT MULTI-CSV TERMINÉ
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        📁 Fichiers traités: {stats['total_files']}
        ✓ Réussis: {stats['success']}
        ✗ Échoués: {stats['failed']}
        📝 Notes importées: {stats['total_notes']}
        📚 UEs: {', '.join(stats['ues_imported'])}
        """)
        
        return stats
    
    def _get_or_create_ue(self, code: str, nom: str, session: str, enseignant_id: int = None, create_if_missing: bool = False) -> int:
        """
        Récupère ou crée une UE (avec enseignant optionnel)
        Si enseignant_id fourni: associe l'UE à l'enseignant
        Sinon: UE partagée/générique
        """
        import sqlite3
        import sqlite3, time

        conn = self.db.get_connection()
        # Reduce chance of transient locks by setting busy timeout
        try:
            conn.execute('PRAGMA busy_timeout = 5000')
        except Exception:
            pass
        cursor = conn.cursor()
        
        try:
            # Chercher UE existante par code+session (peu importe l'enseignant)
            cursor.execute("""
                SELECT id FROM unites_enseignement 
                WHERE code = ? AND session = ?
                ORDER BY id LIMIT 1
            """, (code, session))
            
            result = cursor.fetchone()
            if result:
                ue_id = result[0]
                # Mettre à jour l'enseignant si fourni
                if enseignant_id:
                    cursor.execute("""
                        UPDATE unites_enseignement 
                        SET enseignant_id = ?, nom = ?
                        WHERE id = ?
                    """, (enseignant_id, nom, ue_id))
                    conn.commit()
                    logger.info(f"✓ UE mise à jour (enseignant {enseignant_id}): {nom}")
                else:
                    logger.info(f"✓ UE existante trouvée: {nom}")
                conn.close()
                return ue_id
            
            # If UE not found and auto-creation disabled, return None
            if not create_if_missing:
                logger.warning(f"⚠️ UE non trouvée pour code={code}, session={session} et create_if_missing=False")
                conn.close()
                return None

            # Créer UE (avec ou sans enseignant)
            try:
                # Retry loop for transient sqlite locked errors
                for attempt in range(5):
                    try:
                        cursor.execute("""
                            INSERT INTO unites_enseignement (code, nom, session, coefficient, enseignant_id, actif)
                            VALUES (?, ?, ?, 1.0, ?, 1)
                        """, (code, nom, session, enseignant_id))
                        conn.commit()
                        ue_id = cursor.lastrowid
                        logger.info(f"✓ UE créée: {nom} (ID: {ue_id})")
                        conn.close()
                        return ue_id
                    except sqlite3.OperationalError as oe:
                        if 'locked' in str(oe).lower():
                            time.sleep(0.2 + attempt * 0.1)
                            continue
                        raise
                # If we exit loop without returning, raise
                raise sqlite3.OperationalError('database locked after retries')
            except sqlite3.IntegrityError as ie:
                # Contrainte unique violée, récupérer l'UE existante
                logger.warning(f"⚠️ UE déjà existante (contrainte unique): {code} - {session}")
                cursor.execute("""
                    SELECT id FROM unites_enseignement 
                    WHERE code = ? AND session = ?
                    LIMIT 1
                """, (code, session))
                result = cursor.fetchone()
                if result:
                    conn.close()
                    return result[0]
                
                # Fallback: chercher par nom ET session
                cursor.execute("""
                    SELECT id FROM unites_enseignement 
                    WHERE nom = ? AND session = ?
                    LIMIT 1
                """, (nom, session))
                result = cursor.fetchone()
                conn.close()
                if result:
                    return result[0]
                raise ie
            
        except Exception as e:
            logger.error(f"❌ Erreur création UE: {str(e)}")
            import traceback
            traceback.print_exc()
            conn.close()
            raise
    
    def _get_or_create_student(self, nom: str, cohorte_id: Optional[int] = None, row_data: Optional[pd.Series] = None) -> int:
        """Récupère ou crée un étudiant - gère Prénom + Nom - ÉVITE DOUBLONS

        Accepts an optional `row_data` (pandas Series) to leverage other identifiers
        like email or numero_etudiant when available.
        """
        import unicodedata

        if not nom or not nom.strip():
            logger.error("❌ Nom étudiant vide ou None")
            return None

        raw = nom.strip()

        # Normalisation simple: enlever accents, passer en minuscules, réduire espaces
        def _normalize(s: str) -> str:
            if not s:
                return ''
            s = str(s)
            s = s.strip()
            s = unicodedata.normalize('NFKD', s)
            s = ''.join(c for c in s if not unicodedata.combining(c))
            s = ' '.join(s.split())
            return s.lower()

        nom_norm = _normalize(raw)

        # Split into prenom / nom_famille heuristically
        parts = nom_norm.split()
        if len(parts) >= 2:
            prenom = parts[0]
            nom_famille = ' '.join(parts[1:])
        else:
            prenom = ''
            nom_famille = nom_norm

        # Extract email/numero if provided in the row
        email_val = None
        numero_val = None
        try:
            if row_data is not None and isinstance(row_data, pd.Series):
                # Common column names
                for key in ['email', 'mail']:
                    if key in row_data.index and pd.notna(row_data[key]):
                        email_val = str(row_data[key]).strip()
                        break
                for key in ['numero', 'numero_etudiant', 'matricule']:
                    if key in row_data.index and pd.notna(row_data[key]):
                        numero_val = str(row_data[key]).strip()
                        break
        except Exception:
            pass

        # Open DB and try multiple matching strategies
        conn = self.db.get_connection()
        cursor = conn.cursor()

        try:
            # 1) Try to find by normalized full name using a small in-memory scan
            # First detect which columns exist in the `etudiants` table to avoid PRAGMA errors
            try:
                cursor.execute("PRAGMA table_info(etudiants)")
                info = cursor.fetchall()
                existing_cols = [c[1] for c in info]
            except Exception:
                existing_cols = []

            select_cols = ['id']
            if 'nom' in existing_cols:
                select_cols.append('nom')
            if 'prenom' in existing_cols:
                select_cols.append('prenom')
            if 'email' in existing_cols:
                select_cols.append('email')
            if 'numero_etudiant' in existing_cols:
                select_cols.append('numero_etudiant')

            sql = f"SELECT {', '.join(select_cols)} FROM etudiants"
            cursor.execute(sql)
            rows = cursor.fetchall()

            for r in rows:
                # Map tuple values to variables based on selected columns
                rid = r[0]
                idx = 1
                rnom = None
                rprenom = None
                remail = None
                rnumero = None
                if 'nom' in select_cols:
                    rnom = r[idx]; idx += 1
                if 'prenom' in select_cols:
                    rprenom = r[idx]; idx += 1
                if 'email' in select_cols:
                    remail = r[idx]; idx += 1
                if 'numero_etudiant' in select_cols:
                    rnumero = r[idx]; idx += 1

                candidate = ''
                if rprenom:
                    candidate = _normalize(f"{rprenom} {rnom}")
                elif rnom:
                    candidate = _normalize(str(rnom))
                else:
                    candidate = ''

                if candidate and candidate == nom_norm:
                    logger.debug(f"✅ Étudiant existant (match nom normalisé): {raw} -> ID {rid}")
                    conn.close()
                    return rid

                # Try reversed order (if both parts available)
                if rnom or rprenom:
                    candidate2 = _normalize(f"{rnom or ''} {rprenom or ''}")
                    if candidate2 and candidate2 == nom_norm:
                        logger.debug(f"✅ Étudiant existant (match nom inversé): {raw} -> ID {rid}")
                        conn.close()
                        return rid

                # Try email match if provided and column exists
                if remail and email_val and _normalize(remail) == _normalize(email_val):
                    logger.debug(f"✅ Étudiant existant (match email): {raw} -> ID {rid}")
                    conn.close()
                    return rid

                # Try student number match if provided and column exists
                if rnumero and numero_val and str(rnumero).strip() == str(numero_val).strip():
                    logger.debug(f"✅ Étudiant existant (match numero): {raw} -> ID {rid}")
                    conn.close()
                    return rid

            # 2) As a fallback, try a simple LIKE heuristic on parts
            like_patterns = [f"%{p}%" for p in parts if len(p) > 2]
            if like_patterns:
                try:
                    q = "SELECT id FROM etudiants WHERE LOWER(nom) LIKE ? OR LOWER(prenom) LIKE ? LIMIT 1"
                    params = [like_patterns[0], like_patterns[0]]
                    cursor.execute(q, params)
                    res = cursor.fetchone()
                    if res:
                        logger.debug(f"🔎 Étudiant trouvé par LIKE heuristique: {raw} -> ID {res[0]}")
                        conn.close()
                        return res[0]
                except Exception:
                    pass

            # 3) Not found -> insert a new student using display-friendly parts
            display_parts = raw.split()
            if len(display_parts) >= 2:
                display_prenom = display_parts[0]
                display_nom_famille = ' '.join(display_parts[1:])
            else:
                display_prenom = ''
                display_nom_famille = raw

            try:
                etudiant_id = self.db.insert_student(display_nom_famille, display_prenom, cohorte_id=cohorte_id)
                logger.info(f"✅ Nouvel étudiant créé: {display_nom_famille} {display_prenom} (ID: {etudiant_id})")
                conn.close()
                return etudiant_id
            except Exception as ie:
                # Gérer les IntegrityError (contrainte UNIQUE) en récupérant l'étudiant existant
                try:
                    import sqlite3
                    if isinstance(ie, sqlite3.IntegrityError) or 'UNIQUE' in str(ie).upper():
                        # Tenter de retrouver l'étudiant par nom+prenom puis par nom seul
                        try:
                            cursor.execute("SELECT id FROM etudiants WHERE nom = ? AND prenom = ? LIMIT 1", (display_nom_famille, display_prenom))
                            r = cursor.fetchone()
                            if r:
                                conn.close()
                                logger.info(f"⚠️ Étudiant existant récupéré après IntegrityError: {display_nom_famille} {display_prenom} -> ID {r[0]}")
                                return r[0]
                        except Exception:
                            pass

                        try:
                            cursor.execute("SELECT id FROM etudiants WHERE nom = ? LIMIT 1", (display_nom_famille,))
                            r2 = cursor.fetchone()
                            if r2:
                                conn.close()
                                logger.info(f"⚠️ Étudiant existant récupéré après IntegrityError (par nom): {display_nom_famille} -> ID {r2[0]}")
                                return r2[0]
                        except Exception:
                            pass

                except Exception:
                    pass

                # Si on n'a pas pu résoudre, réélever l'exception pour logging externe
                conn.close()
                logger.error(f"❌ Erreur insert_student (non résolue): {ie}")
                raise ie

        except Exception as e:
            conn.close()
            logger.error(f"❌ Erreur insertion étudiant '{nom}': {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _extract_student_name(self, row: pd.Series) -> Optional[str]:
        """Extrait le nom - FORMAT MOODLE (Nom + Prénom)"""
        
        # 1. Chercher 'nom' combiné (créé si Nom+Prénom séparés)
        if 'nom' in row.index and pd.notna(row['nom']):
            name = str(row['nom']).strip()
            if name and name not in ['-', 'N/A', '', 'N/D', 'nan', 'None']:
                return name
        
        # 2. Combiner Prénom + Nom si séparés
        if 'prenom' in row.index and 'nom_famille' in row.index:
            prenom = str(row['prenom']).strip() if pd.notna(row['prenom']) else ''
            nom = str(row['nom_famille']).strip() if pd.notna(row['nom_famille']) else ''
            if prenom or nom:
                return f"{prenom} {nom}".strip()
        
        # 3. Fallback: première colonne texte
        for col in row.index:
            if pd.notna(row[col]):
                val = str(row[col]).strip()
                if val and val not in ['-', 'N/A', '', 'N/D', 'nan', 'None']:
                    # Vérifier que c'est du texte (pas un nombre)
                    try:
                        float(val.replace(',', '.'))
                        continue
                    except:
                        if len(val) > 2 and any(c.isalpha() for c in val):
                            return val
        
        return None
    
    def _extract_note(self, row: pd.Series) -> Optional[float]:
        """Extrait la note - FORMAT MOODLE (Note/20,00)"""
        
        # 1. Colonne 'note' (Note/20,00 ou Note/20)
        if 'note' in row.index and pd.notna(row['note']):
            try:
                val = str(row['note']).strip()
                if val and val not in ['-', 'N/A', '', 'N/D', 'nan', 'None', 'Absent']:
                    # Format Moodle: "15,50" ou "15.50" ou "-"
                    val = val.replace(',', '.')
                    # Enlever tout sauf chiffres, point, tiret
                    val = ''.join(c for c in val if c.isdigit() or c == '.' or c == '-')
                    
                    if val and val not in ['-', '.']:
                        note = float(val)
                        # Note déjà sur 20
                        if 0 <= note <= 20:
                            return round(note, 2)
                        # Note sur 100, convertir
                        elif 20 < note <= 100:
                            return round((note / 100) * 20, 2)
            except Exception as e:
                logger.debug(f"Erreur conversion note: {val} - {e}")
                pass
        
        # 2. Chercher dans toutes les colonnes numériques
        for col in row.index:
            if pd.notna(row[col]):
                val = str(row[col]).strip()
                
                # Ignorer valeurs vides
                if not val or val in ['-', 'N/A', '', 'N/D', 'nan', 'None']:
                    continue
                
                # Ignorer colonnes non-numériques évidentes
                if any(x in col.lower() for x in ['email', 'mail', 'date', 'temps', 'time', 'heure']):
                    continue
                
                # Essayer de convertir
                try:
                    # Nettoyer
                    if '/' in val:
                        val = val.split('/')[0].strip()
                    val = val.replace(',', '.')
                    val = ''.join(c for c in val if c.isdigit() or c == '.' or c == '-')
                    
                    if val and val != '.':
                        note = float(val)
                        # Accepter seulement les valeurs raisonnables
                        if 0 <= note <= 100:
                            if note > 20:
                                note = (note / 100) * 20
                            if 0 <= note <= 20:
                                return round(note, 2)
                except:
                    continue
        
        return None
    
    def _insert_note(self, etudiant_id: int, ue_id: int, note: float,
                    metadata: Dict, row_data: pd.Series, importe_par: Optional[int] = None):
        """Insère une note dans la base de données"""
        import sqlite3, time
        conn = self.db.get_connection()
        try:
            conn.execute('PRAGMA busy_timeout = 5000')
        except Exception:
            pass
        cursor = conn.cursor()
        
        try:
            # Créer la table notes_ue si elle n'existe pas
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS notes_ue (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    etudiant_id INTEGER NOT NULL,
                    ue_id INTEGER NOT NULL,
                    note REAL NOT NULL CHECK(note >= 0 AND note <= 20),
                    type_evaluation TEXT,
                    etat TEXT,
                    commence_le TIMESTAMP,
                    termine_le TIMESTAMP,
                    temps_utilise TEXT,
                    date_import TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    importe_par INTEGER,
                    source TEXT DEFAULT 'csv',
                    FOREIGN KEY (etudiant_id) REFERENCES etudiants (id),
                    FOREIGN KEY (ue_id) REFERENCES unites_enseignement (id),
                    FOREIGN KEY (importe_par) REFERENCES utilisateurs (id),
                    UNIQUE(etudiant_id, ue_id, type_evaluation)
                )
            """)
            
            # Extraire les données supplémentaires
            etat = row_data.get('etat', 'Terminé')
            commence_le = row_data.get('commence_le')
            termine_le = row_data.get('termine_le')
            temps_utilise = row_data.get('temps_utilise')
            
            # Vérifier s'il existe déjà une note pour cette combinaison clé
            cursor.execute("""
                SELECT id, note, etat, commence_le, termine_le, temps_utilise
                FROM notes_ue
                WHERE etudiant_id = ? AND ue_id = ? AND type_evaluation = ?
                LIMIT 1
            """, (etudiant_id, ue_id, metadata['type_evaluation']))

            existing = cursor.fetchone()

            if existing:
                note_id = existing[0]
                existing_note = existing[1]
                existing_etat = existing[2]
                existing_commence = existing[3]
                existing_termine = existing[4]
                existing_temps = existing[5]

                # Comparer les champs; ne mettre à jour que si différent
                to_update = {}
                if existing_note is None or round(float(existing_note), 2) != round(float(note), 2):
                    to_update['note'] = round(float(note), 2)
                if (existing_etat or '') != (etat or ''):
                    to_update['etat'] = etat
                if (existing_commence or '') != (commence_le or ''):
                    to_update['commence_le'] = commence_le
                if (existing_termine or '') != (termine_le or ''):
                    to_update['termine_le'] = termine_le
                if (existing_temps or '') != (temps_utilise or ''):
                    to_update['temps_utilise'] = temps_utilise

                if to_update:
                    # Construire la requête UPDATE dynamiquement
                    fields = ', '.join([f"{k} = ?" for k in to_update.keys()])
                    params = list(to_update.values())
                    # Mettre à jour aussi importe_par et date_import
                    fields += ", importe_par = ?, date_import = CURRENT_TIMESTAMP"
                    params.extend([importe_par])
                    params.append(note_id)
                    sql = f"UPDATE notes_ue SET {fields} WHERE id = ?"
                    # Retry loop for transient locks
                    for attempt in range(5):
                        try:
                            cursor.execute(sql, params)
                            conn.commit()
                            break
                        except sqlite3.OperationalError as oe:
                            if 'locked' in str(oe).lower():
                                time.sleep(0.2 + attempt * 0.1)
                                continue
                            raise
                else:
                    # Aucun changement détecté -> ignorer
                    pass
            else:
                # Pas d'existant -> insérer
                params = (etudiant_id, ue_id, round(float(note), 2), metadata['type_evaluation'], etat,
                          commence_le, termine_le, temps_utilise, importe_par, 'csv')
                insert_sql = """
                    INSERT INTO notes_ue 
                    (etudiant_id, ue_id, note, type_evaluation, etat, 
                     commence_le, termine_le, temps_utilise, importe_par, source)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """
                for attempt in range(5):
                    try:
                        cursor.execute(insert_sql, params)
                        conn.commit()
                        break
                    except sqlite3.OperationalError as oe:
                        if 'locked' in str(oe).lower():
                            time.sleep(0.2 + attempt * 0.1)
                            continue
                        raise
            
        except Exception as e:
            logger.error(f"❌ Erreur insertion note: {str(e)}")
            raise
        finally:
            conn.close()
    
    def _log_import(self, file_path: str, notes_count: int, metadata: Dict, 
                   importe_par: Optional[int] = None):
        """Enregistre l'import dans l'historique"""
        import sqlite3, time
        conn = self.db.get_connection()
        try:
            conn.execute('PRAGMA busy_timeout = 5000')
        except Exception:
            pass
        cursor = conn.cursor()
        
        try:
            insert_sql = """
                INSERT INTO imports 
                (fichier_source, nombre_lignes, statut, importe_par, metadata)
                VALUES (?, ?, 'success', ?, ?)
            """
            for attempt in range(5):
                try:
                    cursor.execute(insert_sql, (file_path, notes_count, importe_par, str(metadata)))
                    conn.commit()
                    break
                except sqlite3.OperationalError as oe:
                    if 'locked' in str(oe).lower():
                        time.sleep(0.2 + attempt * 0.1)
                        continue
                    raise
        except Exception:
            pass  # Table imports peut ne pas avoir la colonne metadata
        finally:
            conn.close()
    
    def _merge_student_data(self, cohorte_id: Optional[int] = None):
        """
        Fusionne automatiquement les données par étudiant
        Construit les bulletins complets à partir des notes multi-UE
        Met à jour automatiquement TOUS les dashboards
        """
        logger.info("🔄 Fusion des données et génération des bulletins...")
        
        conn = None
        try:
            # Vérifier d'abord qu'il y a des notes
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM notes_ue")
            nb_notes = cursor.fetchone()[0]
            
            if nb_notes == 0:
                logger.warning("⚠️ Aucune note dans notes_ue, bulletins non générés")
                conn.close()
                return
            
            logger.info(f"📊 {nb_notes} notes trouvées, génération des bulletins...")
            
            # Vérifier/créer les colonnes note_min et note_max si manquantes
            cursor.execute("PRAGMA table_info(bulletins_consolides)")
            colonnes = [col[1] for col in cursor.fetchall()]
            
            if 'note_min' not in colonnes:
                logger.info("🔧 Ajout de la colonne note_min...")
                cursor.execute("ALTER TABLE bulletins_consolides ADD COLUMN note_min REAL DEFAULT 0")
                conn.commit()
            
            if 'note_max' not in colonnes:
                logger.info("🔧 Ajout de la colonne note_max...")
                cursor.execute("ALTER TABLE bulletins_consolides ADD COLUMN note_max REAL DEFAULT 20")
                conn.commit()
            
            conn.close()
            conn = None
            
            # Générer les bulletins consolidés
            result = self.db.generer_bulletins_consolides(cohorte_id)
            if result and result.get('bulletins_generes', 0) > 0:
                logger.info(f"✅ {result['bulletins_generes']} bulletins consolidés générés")
                
                # Calculer ET AFFICHER les indicateurs de performance pour TOUS les dashboards
                try:
                    indicateurs = self.db.calculer_indicateurs_performance(cohorte_id)
                    if indicateurs:
                        logger.info(f"")
                        logger.info(f"═══════════════════════════════════════")
                        logger.info(f"📊 INDICATEURS DE PERFORMANCE")
                        logger.info(f"═══════════════════════════════════════")
                        logger.info(f"👥 Nombre d'étudiants: {indicateurs.get('nombre_etudiants', 0)}")
                        logger.info(f"📈 Moyenne générale: {indicateurs.get('moyenne_generale', 0):.2f}/20")
                        logger.info(f"📊 Médiane: {indicateurs.get('mediane_classe', 0):.2f}/20")
                        logger.info(f"📉 Écart-type: {indicateurs.get('ecart_type', 0):.2f}")
                        logger.info(f"📌 Note min: {indicateurs.get('note_min', 0):.2f}/20")
                        logger.info(f"📌 Note max: {indicateurs.get('note_max', 0):.2f}/20")
                        logger.info(f"✅ Taux réussite: {indicateurs.get('taux_reussite', 0):.1f}%")
                        logger.info(f"⭐ Taux excellence (≥16): {indicateurs.get('taux_excellence', 0):.1f}%")
                        logger.info(f"🎯 Admis: {indicateurs.get('nb_admis', 0)}")
                        logger.info(f"❌ Ajournés: {indicateurs.get('nb_ajournes', 0)}")
                        logger.info(f"═══════════════════════════════════════")
                        logger.info(f"✅ Dashboards mis à jour automatiquement")
                except Exception as e:
                    logger.warning(f"⚠️ Erreur calcul indicateurs (non bloquant): {str(e)}")
                    import traceback
                    traceback.print_exc()
            else:
                erreur = result.get('erreur', 'Raison inconnue') if result else 'Aucun résultat'
                logger.warning(f"⚠️ Aucun bulletin généré: {erreur}")
                
            # Forcer la mise à jour du cache Streamlit si présent
            self._force_dashboard_refresh()
                
        except Exception as e:
            logger.error(f"❌ Erreur fusion données: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            if conn:
                try:
                    conn.close()
                except:
                    pass
    
    def _force_dashboard_refresh(self):
        """Force le rechargement des dashboards"""
        try:
            # Méthode 1: Vider le cache Streamlit
            import streamlit as st
            if hasattr(st, 'cache_data'):
                st.cache_data.clear()
                logger.info("✅ Cache Streamlit vidé")
            if hasattr(st, 'cache_resource'):
                st.cache_resource.clear()
                logger.info("✅ Cache ressources vidé")
        except:
            pass
        
        try:
            # Méthode 2: Créer un fichier flag pour signaler la mise à jour
            flag_file = Path(__file__).parent.parent / 'data' / '.refresh_dashboard'
            flag_file.parent.mkdir(exist_ok=True)
            flag_file.touch()
            with open(flag_file, 'w') as f:
                f.write(datetime.now().isoformat())
            logger.info("✅ Flag de rafraîchissement créé - Recharger le dashboard (F5) pour voir les nouvelles données")
        except:
            pass
    
    def _get_mention(self, moyenne: float) -> str:
        """Détermine la mention selon la moyenne"""
        if moyenne >= 16:
            return "Très Bien"
        elif moyenne >= 14:
            return "Bien"
        elif moyenne >= 12:
            return "Assez Bien"
        elif moyenne >= 10:
            return "Passable"
        else:
            return "Insuffisant"
    
    def get_bulletin_etudiant(self, etudiant_id: int) -> Dict:
        """
        Récupère le bulletin complet d'un étudiant avec toutes ses notes par UE
        
        Args:
            etudiant_id: ID de l'étudiant
            
        Returns:
            Dictionnaire avec les informations du bulletin
        """
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Informations étudiant
            cursor.execute("""
                SELECT nom, prenom FROM etudiants WHERE id = ?
            """, (etudiant_id,))
            etudiant = cursor.fetchone()
            
            if not etudiant:
                return None
            
            # Notes par UE
            cursor.execute("""
                SELECT 
                    ue.code,
                    ue.nom,
                    ue.coefficient,
                    n.note,
                    n.type_evaluation,
                    n.etat
                FROM notes_ue n
                JOIN unites_enseignement ue ON n.ue_id = ue.id
                WHERE n.etudiant_id = ?
                ORDER BY ue.code
            """, (etudiant_id,))
            
            notes = cursor.fetchall()
            
            # Bulletin consolidé
            cursor.execute("""
                SELECT moyenne_generale, mention, statut, nombre_ues
                FROM bulletins_consolides
                WHERE etudiant_id = ?
            """, (etudiant_id,))
            
            bulletin = cursor.fetchone()
            
            return {
                'etudiant': {
                    'nom': etudiant[0],
                    'prenom': etudiant[1]
                },
                'notes': [
                    {
                        'code_ue': n[0],
                        'nom_ue': n[1],
                        'coefficient': n[2],
                        'note': n[3],
                        'type_eval': n[4],
                        'etat': n[5]
                    }
                    for n in notes
                ],
                'synthese': {
                    'moyenne': bulletin[0] if bulletin else 0,
                    'mention': bulletin[1] if bulletin else 'N/A',
                    'statut': bulletin[2] if bulletin else 'N/A',
                    'nb_ues': bulletin[3] if bulletin else 0
                } if bulletin else None
            }
            
        except Exception as e:
            logger.error(f"❌ Erreur récupération bulletin: {str(e)}")
            return None
        finally:
            conn.close()
