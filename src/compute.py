"""
Module de calcul des moyennes pondérées et indicateurs de performance
["""
import pandas as pd
import numpy as np
from typing import Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PerformanceCalculator:
    """Classe pour calculer les moyennes et indicateurs"""
    
    def __init__(self, coefficients: Dict[str, float] = None):
        """
        Initialise le calculateur
        
        Args:
            coefficients: Dictionnaire {matiere: coefficient}
        """
        self.coefficients = coefficients or {}
        
    def set_coefficients_from_data(self, df: pd.DataFrame):
        """
        Extrait les coefficients depuis le DataFrame
        
        Args:
            df: DataFrame avec colonne 'coefficient'
        """
        if 'coefficient' in df.columns:
            coef_dict = df.groupby('matiere')['coefficient'].first().to_dict()
            self.coefficients.update(coef_dict)
            logger.info(f"✓ Coefficients extraits pour {len(coef_dict)} matières")
    
    def set_coefficients(self, coefficients: Dict[str, float]):
        """Définit les coefficients des matières"""
        self.coefficients = coefficients
        logger.info(f"✓ Coefficients définis pour {len(coefficients)} matières")
    
    def _collapse_to_series(self, obj):
        """
        Convertit un DataFrame ou Series en Series.
        Gère le cas des colonnes dupliquées dans le CSV.
        """
        if isinstance(obj, pd.DataFrame):
            # Si c'est un DataFrame (colonnes dupliquées), prendre la première valeur non-vide
            def pick_first_valid(row):
                for val in row:
                    if pd.notna(val) and str(val).strip() != '':
                        return val
                # Si tout est vide, retourner la première valeur
                return row.iloc[0] if len(row) > 0 else ''
            
            return obj.apply(pick_first_valid, axis=1)
        else:
            return obj
    
    def calculate_weighted_average(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calcule la moyenne pondérée par étudiant.
        Gère automatiquement les colonnes dupliquées et la détection des colonnes.
        """
        try:
            # Vérifier que le DataFrame n'est pas vide
            if df is None or len(df) == 0:
                logger.warning("DataFrame vide reçu pour calcul des moyennes")
                return pd.DataFrame(columns=['etudiant', 'moyenne_generale', 'statut', 'mention'])
            
            # Copie pour ne pas modifier l'original
            df2 = df.copy()
            
            # Afficher les colonnes disponibles pour debug
            logger.info(f"Colonnes disponibles: {list(df2.columns)}")
            logger.info(f"Nombre de lignes: {len(df2)}")

            # Créer un mapping des colonnes en minuscules
            lower_to_orig = {str(c).lower().strip(): c for c in df2.columns}

            # DÉTECTION ET STANDARDISATION DES COLONNES
            
            # 1. Colonne 'etudiant'
            if 'etudiant' not in df2.columns:
                etudiant_keywords = ['nom', 'name', 'student', 'etudiant', 'prénom', 'prenom', 
                                    'surname', 'firstname', 'lastname', 'élève', 'eleve']
                found_col = None
                for key in etudiant_keywords:
                    for lower_col, orig_col in lower_to_orig.items():
                        if key in lower_col:
                            found_col = orig_col
                            break
                    if found_col:
                        break
                
                if found_col:
                    df2['etudiant'] = self._collapse_to_series(df2[found_col])
                    logger.info(f"Colonne '{found_col}' utilisée pour 'etudiant'")
                else:
                    logger.error(f"❌ Impossible de trouver la colonne d'identifiant étudiant.")
                    logger.error(f"💡 Colonnes disponibles: {', '.join(df2.columns[:10])}")
                    return pd.DataFrame(columns=['etudiant', 'moyenne_generale', 'statut', 'mention'])
            else:
                df2['etudiant'] = self._collapse_to_series(df2['etudiant'])

            # Convertir en string et nettoyer
            df2['etudiant'] = df2['etudiant'].astype(str).str.strip()

            # 2. Colonne 'note'
            if 'note' not in df2.columns:
                note_keywords = ['note', '/20', 'score', 'mark', 'grade', 'résultat', 'resultat']
                found_col = None
                for key in note_keywords:
                    for lower_col, orig_col in lower_to_orig.items():
                        if key in lower_col:
                            found_col = orig_col
                            break
                    if found_col:
                        break
                
                if found_col:
                    df2['note'] = self._collapse_to_series(df2[found_col])
                    logger.info(f"Colonne '{found_col}' utilisée pour 'note'")
                else:
                    logger.error(f"❌ Colonne 'note' introuvable.")
                    logger.error(f"💡 Colonnes: {', '.join(df2.columns[:10])}")
                    return pd.DataFrame(columns=['etudiant', 'moyenne_generale', 'statut', 'mention'])
            else:
                df2['note'] = self._collapse_to_series(df2['note'])

            # 3. Colonne 'matiere'
            if 'matiere' not in df2.columns:
                matiere_keywords = ['matiere', 'matière', 'subject', 'cours', 'course', 'module', 'discipline']
                found_col = None
                for key in matiere_keywords:
                    for lower_col, orig_col in lower_to_orig.items():
                        if key in lower_col:
                            found_col = orig_col
                            break
                    if found_col:
                        break
                
                if found_col:
                    df2['matiere'] = self._collapse_to_series(df2[found_col])
                    logger.info(f"Colonne '{found_col}' utilisée pour 'matiere'")
                else:
                    df2['matiere'] = 'Matière Unique'
                    logger.warning("Colonne 'matiere' absente, valeur par défaut ajoutée")
            else:
                df2['matiere'] = self._collapse_to_series(df2['matiere'])

            df2['matiere'] = df2['matiere'].astype(str).str.strip()

            # 4. Colonne 'coefficient'
            if 'coefficient' not in df2.columns:
                coef_keywords = ['coef', 'coefficient', 'weight', 'pond', 'ponderation', 'poids']
                found_col = None
                for key in coef_keywords:
                    for lower_col, orig_col in lower_to_orig.items():
                        if key in lower_col:
                            found_col = orig_col
                            break
                    if found_col:
                        break
                
                if found_col:
                    df2['coefficient'] = self._collapse_to_series(df2[found_col])
                else:
                    df2['coefficient'] = 1.0
            else:
                df2['coefficient'] = self._collapse_to_series(df2['coefficient'])

            # CONVERSION EN NUMÉRIQUES
            
            # Remplacer les virgules par des points pour les nombres décimaux
            if df2['note'].dtype == 'object':
                df2['note'] = df2['note'].astype(str).str.strip().str.replace(',', '.', regex=False)
                # Remplacer les chaînes vides par NaN
                df2['note'] = df2['note'].replace(['', 'nan', 'None'], np.nan)
            df2['note'] = pd.to_numeric(df2['note'], errors='coerce')
            
            if df2['coefficient'].dtype == 'object':
                df2['coefficient'] = df2['coefficient'].astype(str).str.strip().str.replace(',', '.', regex=False)
                # Remplacer les chaînes vides par 1.0
                df2['coefficient'] = df2['coefficient'].replace(['', 'nan', 'None'], '1.0')
            df2['coefficient'] = pd.to_numeric(df2['coefficient'], errors='coerce').fillna(1.0)

            # FILTRAGE DES LIGNES INVALIDES
            initial_count = len(df2)
            df2 = df2[df2['note'].notna() & (df2['note'] >= 0) & (df2['note'] <= 20)]
            df2 = df2[df2['coefficient'] > 0]
            df2 = df2[df2['etudiant'].notna() & (df2['etudiant'] != '') & (df2['etudiant'] != 'nan')]
            
            logger.info(f"Lignes valides: {len(df2)}/{initial_count}")
            
            if len(df2) == 0:
                logger.warning("Aucune note valide trouvée après filtrage")
                return pd.DataFrame(columns=['etudiant', 'moyenne_generale', 'statut', 'mention'])

            logger.info(f"Données après nettoyage: {len(df2)} lignes, {df2['etudiant'].nunique()} étudiants uniques")

            # CALCUL DES MOYENNES PONDÉRÉES
            # S'assurer que note et coefficient sont bien numériques avant multiplication
            df2['note'] = pd.to_numeric(df2['note'], errors='coerce')
            df2['coefficient'] = pd.to_numeric(df2['coefficient'], errors='coerce').fillna(1.0)
            
            # Créer une colonne pour la somme pondérée
            df2['note_ponderee'] = df2['note'] * df2['coefficient']
            
            # Grouper par étudiant et calculer
            grouped = df2.groupby('etudiant').agg({
                'note_ponderee': 'sum',
                'coefficient': 'sum'
            })
            
            # Calculer la moyenne pondérée
            grouped['moyenne_generale'] = (grouped['note_ponderee'] / grouped['coefficient']).round(2)
            
            # Réinitialiser l'index pour avoir 'etudiant' comme colonne
            moyennes = grouped[['moyenne_generale']].reset_index()
            
            # Vérifier qu'on a bien des moyennes
            if len(moyennes) == 0 or moyennes['moyenne_generale'].isna().all():
                logger.error("Calcul de moyenne a échoué - toutes les valeurs sont NaN")
                return pd.DataFrame(columns=['etudiant', 'moyenne_generale', 'statut', 'mention'])
            
            logger.info(f"✓ Moyennes calculées pour {len(moyennes)} étudiants")
            logger.info(f"Exemples: {moyennes.head(3).to_dict('records')}")

            # AJOUTER STATUT ET MENTION
            moyennes['statut'] = moyennes['moyenne_generale'].apply(
                lambda x: 'Admis' if pd.notna(x) and x >= 10 else 'Ajourné'
            )
            
            def get_mention(note):
                if pd.isna(note):
                    return "Non défini"
                if note >= 16:
                    return 'Très Bien'
                elif note >= 14:
                    return 'Bien'
                elif note >= 12:
                    return 'Assez Bien'
                elif note >= 10:
                    return 'Passable'
                else:
                    return 'Insuffisant'
            
            moyennes['mention'] = moyennes['moyenne_generale'].apply(get_mention)
            
            logger.info("✓ Statuts et mentions ajoutés")
            
            # Ajouter des valeurs par défaut si colonnes manquantes
            if 'statut' not in moyennes.columns:
                moyennes['statut'] = 'Non défini'
            if 'mention' not in moyennes.columns:
                moyennes['mention'] = 'Non défini'

            return moyennes
        
        except Exception as e:
            logger.error(f"❌ Erreur générale dans calculate_weighted_average: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return pd.DataFrame(columns=['etudiant', 'moyenne_generale', 'statut', 'mention'])
    
    def calculate_subject_averages(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calcule les moyennes par matière pour chaque étudiant
        """
        if df is None or len(df) == 0:
            return pd.DataFrame()
        
        try:
            # S'assurer que les colonnes nécessaires existent
            required_cols = ['etudiant', 'matiere', 'note']
            missing = [col for col in required_cols if col not in df.columns]
            if missing:
                logger.error(f"Colonnes manquantes pour moyennes par matière: {missing}")
                return pd.DataFrame()
            
            # Créer un DataFrame avec moyenne par étudiant et matière
            subject_avg = df.groupby(['etudiant', 'matiere'])['note'].mean().reset_index()
            
            # Pivoter pour avoir les matières en colonnes
            subject_pivot = subject_avg.pivot(
                index='etudiant',
                columns='matiere',
                values='note'
            ).round(2).reset_index()
            
            logger.info(f"✓ Moyennes par matière calculées pour {len(subject_pivot)} étudiants")
            return subject_pivot
            
        except Exception as e:
            logger.error(f"Erreur calcul moyennes par matière: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return pd.DataFrame()
    
    def calculate_performance_indicators(self, df: pd.DataFrame) -> Dict[str, any]:
        """
        Calcule les indicateurs de performance globaux
        """
        # Valeurs par défaut
        default_indicators = {
            'nombre_etudiants': 0,
            'moyenne_classe': 0.0,
            'mediane_classe': 0.0,
            'ecart_type': 0.0,
            'note_min': 0.0,
            'note_max': 0.0,
            'taux_reussite': 0.0,
            'taux_excellence': 0.0,
        }
        
        if df is None or len(df) == 0:
            logger.warning("DataFrame vide pour calcul des indicateurs")
            return default_indicators
        
        try:
            moyennes_gen = self.calculate_weighted_average(df)
            
            if moyennes_gen is None or len(moyennes_gen) == 0 or 'moyenne_generale' not in moyennes_gen.columns:
                logger.warning("Impossible de calculer les moyennes générales pour les indicateurs")
                return default_indicators
            
            # Filtrer les valeurs NaN
            moyennes_valides = moyennes_gen['moyenne_generale'].dropna()
            
            if len(moyennes_valides) == 0:
                logger.warning("Aucune moyenne valide trouvée pour les indicateurs")
                return default_indicators
            
            indicators = {
                'nombre_etudiants': len(moyennes_gen),
                'moyenne_classe': float(moyennes_valides.mean().round(2)),
                'mediane_classe': float(moyennes_valides.median().round(2)),
                'ecart_type': float(moyennes_valides.std().round(2)) if len(moyennes_valides) > 1 else 0.0,
                'note_min': float(moyennes_valides.min().round(2)),
                'note_max': float(moyennes_valides.max().round(2)),
                'taux_reussite': float(((moyennes_valides >= 10).sum() / len(moyennes_valides) * 100).round(2)),
                'taux_excellence': float(((moyennes_valides >= 16).sum() / len(moyennes_valides) * 100).round(2)),
            }
            
            logger.info("✓ Indicateurs de performance calculés")
            logger.info(f"  - Nombre d'étudiants: {indicators['nombre_etudiants']}")
            logger.info(f"  - Moyenne de classe: {indicators['moyenne_classe']}/20")
            logger.info(f"  - Taux de réussite: {indicators['taux_reussite']}%")
            
            return indicators
            
        except Exception as e:
            logger.error(f"Erreur calcul indicateurs: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return default_indicators
    
    def categorize_students(self, moyennes: pd.DataFrame) -> pd.DataFrame:
        """
        Catégorise les étudiants selon leur moyenne
        """
        if moyennes is None or len(moyennes) == 0:
            return moyennes
        
        def get_mention(note):
            if pd.isna(note):
                return "Non défini"
            if note < 10:
                return "Échec"
            elif note < 12:
                return "Passable"
            elif note < 14:
                return "Assez Bien"
            elif note < 16:
                return "Bien"
            else:
                return "Très Bien"
        
        moyennes['mention'] = moyennes['moyenne_generale'].apply(get_mention)
        moyennes['statut'] = moyennes['moyenne_generale'].apply(
            lambda x: "Admis" if pd.notna(x) and x >= 10 else "Ajourné"
        )
        
        logger.info("✓ Étudiants catégorisés")
        
        return moyennes
    
    def calculate_class_statistics(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calcule les statistiques par matière
        """
        if df is None or len(df) == 0:
            return pd.DataFrame()
        
        try:
            stats = df.groupby('matiere').agg({
                'note': ['mean', 'median', 'std', 'min', 'max', 'count']
            }).round(2)
            
            stats.columns = ['moyenne', 'mediane', 'ecart_type', 'min', 'max', 'nb_notes']
            stats = stats.reset_index()
            
            # Taux de réussite par matière
            reussite = df[df['note'] >= 10].groupby('matiere').size()
            total = df.groupby('matiere').size()
            stats['taux_reussite'] = (reussite / total * 100).round(2).fillna(0)
            
            logger.info("✓ Statistiques par matière calculées")
            
            return stats
        except Exception as e:
            logger.error(f"Erreur calcul statistiques: {e}")
            return pd.DataFrame()


def main():
    """Fonction principale pour tester les calculs"""
    # Exemple de données
    data = {
        'etudiant': ['Alice', 'Alice', 'Alice', 'Bob', 'Bob', 'Bob'],
        'matiere': ['Math', 'Physique', 'Info', 'Math', 'Physique', 'Info'],
        'note': [15, 13, 17, 12, 14, 11],
        'coefficient': [3, 2, 3, 3, 2, 3]
    }
    df = pd.DataFrame(data)
    
    calculator = PerformanceCalculator()
    calculator.set_coefficients_from_data(df)
    
    moyennes = calculator.calculate_weighted_average(df)
    moyennes = calculator.categorize_students(moyennes)
    indicators = calculator.calculate_performance_indicators(df)
    stats = calculator.calculate_class_statistics(df)
    
    print("\n=== Moyennes ===")
    print(moyennes)
    print("\n=== Indicateurs ===")
    for key, value in indicators.items():
        print(f"{key}: {value}")
    print("\n=== Statistiques par matière ===")
    print(stats)


if __name__ == "__main__":
    main()