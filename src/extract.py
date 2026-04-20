"""
Module d'extraction et de nettoyage des données depuis Moodle
Supporte:
  - Fichiers locaux (CSV/Excel)
  - API Moodle Web Services
"""
import pandas as pd
import numpy as np
from pathlib import Path
import logging
from typing import Optional, Union
import csv

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MoodleExtractor:
    """Classe pour extraire et nettoyer les données Moodle"""
    
    def __init__(self, source: Union[str, dict]):
        """
        Initialise l'extracteur
        
        Args:
            source: Soit un chemin vers fichier CSV/Excel,
                   soit un dict avec config API: {'url': '...', 'token': '...', 'course_ids': [...]}
        """
        self.source_type = None
        self.file_path = None
        self.api_config = None
        
        if isinstance(source, str):
            # Mode fichier local
            self.source_type = 'file'
            self.file_path = Path(source)
            
            if not self.file_path.exists():
                raise FileNotFoundError(f"Le fichier {source} n'existe pas")
        
        elif isinstance(source, dict):
            # Mode API Moodle
            self.source_type = 'api'
            
            if 'url' not in source or 'token' not in source:
                raise ValueError("Configuration API incomplète. Requis: 'url' et 'token'")
            
            self.api_config = source
        
        else:
            raise ValueError("Source doit être un chemin de fichier ou une configuration API")
    
    def extract_notes(self) -> pd.DataFrame:
        """
        Extrait les notes depuis la source (fichier ou API)
        
        Returns:
            DataFrame avec les notes brutes
        """
        if self.source_type == 'file':
            return self._extract_from_file()
        elif self.source_type == 'api':
            return self._extract_from_api()
        else:
            logger.error("Type de source invalide")
            return None
    
    def _extract_from_api(self) -> pd.DataFrame:
        """
        Extrait les notes depuis l'API Moodle
        
        Returns:
            DataFrame avec les notes
        """
        try:
            from moodle_api import MoodleAPI
            
            api = MoodleAPI(
                self.api_config['url'],
                self.api_config['token']
            )
            
            # Tester la connexion
            if not api.test_connection():
                logger.error("Échec de connexion à l'API Moodle")
                return None
            
            # Récupérer les notes
            course_ids = self.api_config.get('course_ids', None)
            df = api.get_all_grades(course_ids)
            
            if df.empty:
                logger.warning("Aucune note récupérée depuis l'API")
                return None
            
            logger.info(f"✓ {len(df)} notes extraites depuis l'API Moodle")
            return df
            
        except ImportError:
            logger.error("Module moodle_api non disponible")
            return None
        except Exception as e:
            logger.error(f"Erreur lors de l'extraction API: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return None
    
    def _extract_from_file(self) -> pd.DataFrame:
        """
        Extrait les notes depuis un fichier local
        
        Returns:
            DataFrame avec les notes
        """
        try:
            file_ext = self.file_path.suffix.lower()
            
            # Vérifier la taille du fichier
            file_size = self.file_path.stat().st_size
            if file_size == 0:
                logger.error(f"❌ Le fichier est vide (0 octets): {self.file_path}")
                return None
            
            logger.info(f"📄 Lecture du fichier: {self.file_path.name} ({file_size} octets)")
            
            if file_ext == '.csv':
                df = self._read_csv()
                if df is None:
                    logger.error("❌ Échec de la lecture du fichier CSV")
                    logger.error("💡 Vérifiez que le fichier contient des données au format CSV")
                    return None
                
            elif file_ext in ['.xlsx', '.xls']:
                try:
                    df = pd.read_excel(self.file_path, engine='openpyxl')
                    logger.info(f"✓ Excel lu avec succès: {len(df.columns)} colonnes, {len(df)} lignes")
                except Exception as e:
                    logger.error(f"❌ Erreur lecture Excel: {e}")
                    logger.error("💡 Vérifiez que le fichier Excel n'est pas corrompu")
                    return None
            else:
                logger.error(f"❌ Format de fichier non supporté: {file_ext}")
                logger.error("💡 Formats acceptés: .csv, .xlsx, .xls")
                return None
            
            if df is None or len(df) == 0:
                logger.error("❌ Le fichier ne contient aucune donnée lisible")
                return None
            
            # Nettoyer les noms de colonnes
            df.columns = df.columns.str.strip()
            
            # Afficher les colonnes détectées
            logger.info(f"✓ Colonnes détectées: {list(df.columns)}")
            
            # Supprimer les colonnes complètement vides
            df = df.dropna(axis=1, how='all')
            
            # Supprimer les lignes complètement vides
            df = df.dropna(axis=0, how='all')
            
            if len(df) == 0:
                logger.error("❌ Toutes les lignes sont vides après nettoyage")
                return None
            
            logger.info(f"✓ {len(df)} lignes valides extraites du fichier")
            
            return df
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de l'extraction: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return None
    
    # Remplacement / amélioration de la détection du séparateur
    def _detect_separator(self, sample_lines: int = 10) -> str:
        """Détecte le séparateur le plus probable en utilisant csv.Sniffer puis fallback par comptage."""
        try:
            # Lire un échantillon plus large
            with open(self.file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = []
                for i in range(sample_lines):
                    try:
                        lines.append(next(f))
                    except StopIteration:
                        break
                sample = ''.join(lines)
        except Exception:
            try:
                with open(self.file_path, 'rb') as f:
                    sample = f.read(8192).decode('utf-8', errors='ignore')
            except Exception:
                return ','

        if not sample or len(sample) < 10:
            return ','

        # Utiliser csv.Sniffer pour deviner le dialecte
        try:
            sniffer = csv.Sniffer()
            dialect = sniffer.sniff(sample, delimiters=[',', ';', '\t', '|'])
            detected = dialect.delimiter
            
            # Valider la détection en comptant les occurrences
            lines_sample = sample.split('\n')[:5]
            if len(lines_sample) > 1:
                # Compter le nombre de séparateurs par ligne
                counts_per_line = [line.count(detected) for line in lines_sample if line.strip()]
                if len(counts_per_line) > 1:
                    # Vérifier que le nombre est cohérent entre les lignes
                    avg_count = sum(counts_per_line) / len(counts_per_line)
                    if avg_count > 0 and all(abs(c - avg_count) <= 2 for c in counts_per_line):
                        return detected
        except Exception as e:
            logger.debug(f"csv.Sniffer a échoué: {e}")
            pass
        
        # Fallback : compter occurrences et vérifier la cohérence
        lines_sample = sample.split('\n')[:10]
        if len(lines_sample) < 2:
            return ','
        
        candidates = {'\t': 0, ',': 0, ';': 0, '|': 0}
        
        for sep_char in candidates.keys():
            counts = [line.count(sep_char) for line in lines_sample if line.strip()]
            if len(counts) > 1:
                # Calculer la moyenne et la cohérence
                avg = sum(counts) / len(counts)
                if avg > 0:
                    # Vérifier que le nombre est cohérent (variance faible)
                    variance = sum((c - avg) ** 2 for c in counts) / len(counts)
                    # Score basé sur la moyenne et la cohérence
                    candidates[sep_char] = avg * (1 / (1 + variance))
        
        # Prendre le meilleur candidat
        best = max(candidates.items(), key=lambda kv: kv[1])
        if best[1] > 0:
            logger.debug(f"Séparateur détecté par comptage: {repr(best[0])} (score: {best[1]:.2f})")
            return best[0]
        
        return ','

    # Remplacement de _read_csv pour essais multiples (encodages + séparateurs)
    def _read_csv(self) -> Optional[pd.DataFrame]:
        """Lit un fichier CSV avec détection robuste du séparateur et essais d'encodages."""
        encodings = ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252', 'iso-8859-1', 'windows-1252']
        
        # Essayer TOUS les séparateurs courants, en commençant par point-virgule (Moodle français)
        sep_candidates = [';', ',', '\t', '|']
        
        logger.info(f"🔄 Tentative de lecture avec séparateurs: {[repr(s) for s in sep_candidates]}")
        
        for sep in sep_candidates:
            for enc in encodings:
                try:
                    # Essayer de lire le fichier
                    df = pd.read_csv(
                        self.file_path, 
                        encoding=enc, 
                        sep=sep, 
                        engine='python',
                        on_bad_lines='skip',  # Ignorer les lignes mal formées
                        quoting=3  # QUOTE_NONE pour éviter les problèmes avec guillemets
                    )
                    
                    # Vérifier que le DataFrame n'est pas vide
                    if df is None or len(df) == 0:
                        logger.debug(f"DataFrame vide avec sep={repr(sep)}, enc={enc}")
                        continue
                    
                    # VALIDATION: Vérifier si le séparateur est correct
                    # Un bon séparateur doit donner AU MOINS 2 colonnes
                    if len(df.columns) >= 2:
                        # Vérifier que ce n'est pas un faux positif
                        # (toutes les colonnes vides sauf une)
                        non_empty_cols = [col for col in df.columns if df[col].notna().any()]
                        
                        if len(non_empty_cols) >= 2:
                            logger.info(f"✅ CSV lu avec succès! Sep={repr(sep)}, Enc={enc}")
                            logger.info(f"📊 {len(df)} lignes × {len(df.columns)} colonnes")
                            logger.info(f"📋 Colonnes: {list(df.columns[:10])}")
                            return df
                    
                    # Une seule colonne détectée - probablement mauvais séparateur
                    elif len(df.columns) == 1:
                        logger.debug(f"Une seule colonne avec sep={repr(sep)}, essai suivant...")
                        continue
                            
                except Exception as e:
                    logger.debug(f"Échec sep={repr(sep)}, enc={enc}: {str(e)[:100]}")
                    continue

        # Dernier essai: pandas auto-detect
        logger.info("🔄 Essai avec détection automatique...")
        for enc in encodings:
            try:
                df = pd.read_csv(
                    self.file_path, 
                    encoding=enc, 
                    engine='python',
                    on_bad_lines='skip'
                )
                if df is not None and len(df.columns) >= 2 and len(df) > 0:
                    logger.info(f"✅ CSV lu (auto-detect) avec enc={enc}")
                    logger.info(f"📊 {len(df)} lignes × {len(df.columns)} colonnes")
                    return df
            except Exception as e:
                logger.debug(f"Auto-detect échec avec {enc}: {str(e)[:100]}")
                continue

        logger.error("❌ IMPOSSIBLE DE LIRE LE FICHIER CSV")
        logger.error(f"💡 Séparateurs testés: {sep_candidates}")
        logger.error(f"💡 Encodages testés: {encodings}")
        logger.error("💡 Vérifiez que le fichier contient des données valides")
        return None

    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Nettoie et standardise les données
        
        Args:
            df: DataFrame brut
            
        Returns:
            DataFrame nettoyé avec colonnes: etudiant, matiere, note, coefficient
        """
        if df is None or len(df) == 0:
            logger.warning("❌ DataFrame vide reçu pour nettoyage")
            return None
        
        try:
            df_clean = df.copy()
            
            # Afficher les informations sur le DataFrame reçu
            logger.info(f"🔍 Nettoyage: {len(df_clean)} lignes × {len(df_clean.columns)} colonnes")
            logger.info(f"📋 Colonnes: {list(df_clean.columns)}")
            
            # Si une seule colonne, essayer de la split
            if len(df_clean.columns) == 1:
                col_name = df_clean.columns[0]
                logger.warning(f"⚠️ Une seule colonne détectée: '{col_name}'")
                
                # Essayer de détecter un séparateur dans les valeurs
                first_val = str(df_clean[col_name].iloc[0]) if len(df_clean) > 0 else ""
                logger.info(f"🔍 Première valeur: {first_val[:100]}")
                
                # Vérifier si on peut split sur un séparateur
                for sep in ['\t', ';', ',', '|']:
                    if sep in first_val:
                        logger.info(f"💡 Tentative de split avec séparateur {repr(sep)}")
                        try:
                            # Split la colonne
                            split_data = df_clean[col_name].str.split(sep, expand=True)
                            if split_data.shape[1] > 1:
                                df_clean = split_data
                                # Utiliser la première ligne comme header si nécessaire
                                if col_name and (sep in str(col_name)):
                                    new_cols = str(col_name).split(sep)
                                    if len(new_cols) == split_data.shape[1]:
                                        df_clean.columns = new_cols
                                        logger.info(f"✅ Split réussi: {len(df_clean.columns)} colonnes créées")
                                        break
                        except Exception as e:
                            logger.debug(f"Échec du split avec {repr(sep)}: {e}")
                            continue
            
            # Créer un mapping des colonnes en minuscules
            lower_to_orig = {str(c).lower().strip(): c for c in df_clean.columns}
            
            # Afficher le mapping pour debug
            logger.info(f"🗺️ Mapping colonnes: {list(lower_to_orig.keys())[:10]}")
            
            # Standardiser les noms de colonnes importantes
            column_mappings = {
                'etudiant': ['nom', 'name', 'student', 'etudiant', 'prénom', 'prenom', 
                           'surname', 'firstname', 'lastname', 'élève', 'eleve', 'participant',
                           'nom complet', 'full name', 'fullname'],
                'note': ['note', '/20', 'score', 'mark', 'grade', 'résultat', 'resultat', 
                        'total', 'corrigé', 'corrige', 'points', 'notefinal', 'note finale'],
                'matiere': ['matiere', 'matière', 'subject', 'cours', 'course', 'module', 
                           'discipline', 'quiz', 'test', 'exam', 'examen'],
                'coefficient': ['coef', 'coefficient', 'weight', 'pond', 'ponderation', 'poids']
            }
            
            for target_col, keywords in column_mappings.items():
                if target_col not in df_clean.columns:
                    found_col = None
                    for keyword in keywords:
                        keyword_lower = keyword.lower().strip()
                        for lower_col, orig_col in lower_to_orig.items():
                            if keyword_lower in lower_col or lower_col in keyword_lower or keyword_lower == lower_col:
                                found_col = orig_col
                                logger.info(f"✅ Mapping: '{orig_col}' → '{target_col}'")
                                break
                        if found_col:
                            break
                    
                    if found_col and found_col in df_clean.columns:
                        df_clean[target_col] = df_clean[found_col]
                        logger.info(f"📌 Colonne '{found_col}' mappée vers '{target_col}'")
            
            # Si pas de colonne etudiant trouvée, combiner nom + prenom
            if 'etudiant' not in df_clean.columns:
                nom_cols = [c for c in df_clean.columns if 'nom' in str(c).lower() and 'prenom' not in str(c).lower()]
                prenom_cols = [c for c in df_clean.columns if 'prenom' in str(c).lower() or 'prénom' in str(c).lower()]
                
                if nom_cols and prenom_cols:
                    # Combiner nom et prénom
                    df_clean['etudiant'] = df_clean[prenom_cols[0]].astype(str).str.strip() + ' ' + df_clean[nom_cols[0]].astype(str).str.strip()
                    logger.info(f"✅ Colonne 'etudiant' créée: {prenom_cols[0]} + {nom_cols[0]}")
                elif nom_cols:
                    df_clean['etudiant'] = df_clean[nom_cols[0]]
                    logger.info(f"✅ Utilisation de '{nom_cols[0]}' comme etudiant")
            
            # Nettoyer les valeurs
            if 'etudiant' in df_clean.columns:
                # Gérer les colonnes dupliquées
                if isinstance(df_clean['etudiant'], pd.DataFrame):
                    df_clean['etudiant'] = df_clean['etudiant'].apply(
                        lambda row: next((val for val in row if pd.notna(val) and str(val).strip()), ''),
                        axis=1
                    )
                df_clean['etudiant'] = df_clean['etudiant'].astype(str).str.strip()
                # Supprimer les lignes vides ou invalides
                df_clean = df_clean[
                    df_clean['etudiant'].notna() & 
                    (df_clean['etudiant'] != '') & 
                    (df_clean['etudiant'] != 'nan') &
                    (df_clean['etudiant'] != 'NaN') &
                    ~df_clean['etudiant'].str.lower().str.contains('total|moyenne|average', na=False)
                ]
                logger.info(f"✅ {len(df_clean)} étudiants après nettoyage")
            
            if 'note' in df_clean.columns:
                # Gérer les colonnes dupliquées
                if isinstance(df_clean['note'], pd.DataFrame):
                    df_clean['note'] = df_clean['note'].apply(
                        lambda row: next((val for val in row if pd.notna(val) and str(val).strip()), ''),
                        axis=1
                    )
                # Remplacer virgules par points et nettoyer
                if df_clean['note'].dtype == 'object':
                    df_clean['note'] = df_clean['note'].astype(str).str.replace(',', '.', regex=False)
                    # Retirer les espaces et caractères non numériques (sauf point et tiret)
                    df_clean['note'] = df_clean['note'].str.replace(r'[^\d.\-]', '', regex=True)
                
                # Convertir en numérique
                df_clean['note'] = pd.to_numeric(df_clean['note'], errors='coerce')
                
                # Afficher les stats avant filtrage
                logger.info(f"📊 Notes avant filtrage: min={df_clean['note'].min()}, max={df_clean['note'].max()}, moyenne={df_clean['note'].mean():.2f}")
                
                # Filtrer les notes invalides (0-20 ou -1 pour absent)
                df_clean = df_clean[
                    df_clean['note'].notna() & 
                    (((df_clean['note'] >= 0) & (df_clean['note'] <= 20)) | (df_clean['note'] == -1))
                ]
                logger.info(f"✅ {len(df_clean)} notes valides (0-20)")
            
            if 'matiere' in df_clean.columns:
                # Gérer les colonnes dupliquées
                if isinstance(df_clean['matiere'], pd.DataFrame):
                    df_clean['matiere'] = df_clean['matiere'].apply(
                        lambda row: next((val for val in row if pd.notna(val) and str(val).strip()), ''),
                        axis=1
                    )
                df_clean['matiere'] = df_clean['matiere'].astype(str).str.strip()
            
            if 'coefficient' in df_clean.columns:
                # Gérer les colonnes dupliquées
                if isinstance(df_clean['coefficient'], pd.DataFrame):
                    df_clean['coefficient'] = df_clean['coefficient'].apply(
                        lambda row: next((val for val in row if pd.notna(val) and str(val).strip()), ''),
                        axis=1
                    )
                if df_clean['coefficient'].dtype == 'object':
                    df_clean['coefficient'] = df_clean['coefficient'].astype(str).str.replace(',', '.', regex=False)
                df_clean['coefficient'] = pd.to_numeric(df_clean['coefficient'], errors='coerce').fillna(1.0)
            else:
                df_clean['coefficient'] = 1.0
            
            logger.info(f"✓ Données nettoyées: {len(df_clean)} lignes valides")
            
            # Afficher un échantillon
            if len(df_clean) > 0:
                logger.info(f"Échantillon des données nettoyées:\n{df_clean.head(3)}")
            
            return df_clean
            
        except Exception as e:
            logger.error(f"Erreur lors du nettoyage: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return None
    
    def validate_data(self, df: pd.DataFrame) -> bool:
        """
        Valide que le DataFrame contient les colonnes nécessaires
        
        Args:
            df: DataFrame à valider
            
        Returns:
            True si valide, False sinon
        """
        if df is None or len(df) == 0:
            logger.error("DataFrame vide")
            return False
        
        required_columns = ['etudiant', 'note']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            logger.error(f"Colonnes manquantes: {missing_columns}")
            return False
        
        logger.info("✓ Données validées")
        return True


def main():
    """Fonction principale pour tester l'extraction"""
    import sys
    
    print("\n=== Test du Module d'Extraction Moodle ===\n")
    
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        
        # Mode API si argument contient "api"
        if arg == "--api" and len(sys.argv) >= 4:
            print("Mode: API Moodle\n")
            url = sys.argv[2]
            token = sys.argv[3]
            course_ids = [int(x) for x in sys.argv[4:]] if len(sys.argv) > 4 else None
            
            config = {
                'url': url,
                'token': token,
                'course_ids': course_ids
            }
            
            extractor = MoodleExtractor(config)
        else:
            # Mode fichier
            print("Mode: Fichier local\n")
            file_path = arg
            extractor = MoodleExtractor(file_path)
    else:
        # Chercher un fichier dans data/
        print("Mode: Recherche automatique de fichier\n")
        data_dirs = [Path("data"), Path("../data"), Path("./")]
        file_path = None
        
        for d in data_dirs:
            if d.exists():
                csv_files = list(d.glob("*.csv"))
                if csv_files:
                    file_path = str(csv_files[0])
                    break
        
        if not file_path:
            print("Usage:")
            print("  Fichier local: python extract.py <chemin_fichier>")
            print("  API Moodle:    python extract.py --api <url> <token> [course_id1 course_id2 ...]")
            print("\nExemples:")
            print("  python extract.py data/notes.csv")
            print("  python extract.py --api https://moodle.example.com mon_token 123 456")
            sys.exit(1)
        
        extractor = MoodleExtractor(file_path)
    
    print(f"Source: {extractor.source_type}\n")
    
    print(f"Source: {extractor.source_type}\n")
    
    # Extraction
    df = extractor.extract_notes()
    
    if df is not None:
        print(f"✓ Extraction réussie: {len(df)} lignes, {len(df.columns)} colonnes")
        print(f"\nColonnes: {list(df.columns)}")
        print(f"\nAperçu des données brutes:")
        print(df.head())
        
        df_clean = extractor.clean_data(df)
        
        if df_clean is not None:
            print(f"\n✓ Nettoyage réussi: {len(df_clean)} lignes")
            print(f"\nAperçu des données nettoyées:")
            print(df_clean.head())
            
            if extractor.validate_data(df_clean):
                print("\n✓ Validation réussie!")
            else:
                print("\n❌ Validation échouée")
        else:
            print("\n❌ Échec du nettoyage")
    else:
        print("\n❌ Échec de l'extraction")


if __name__ == "__main__":
    main()