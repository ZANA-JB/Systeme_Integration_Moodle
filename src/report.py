"""
Module de génération des bulletins PDF
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import pandas as pd
from datetime import datetime
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Enregistrer les polices pour supporter l'UTF-8
try:
    # Chercher une police TrueType Unicode courante sur le système (Windows/Linux)
    def _find_system_font(candidates):
        # Chercher dans le répertoire courant puis dans les dossiers systèmes
        search_paths = [os.getcwd()]
        if os.name == 'nt':
            search_paths.append(r'C:\Windows\Fonts')
        else:
            search_paths.extend(['/usr/share/fonts', '/usr/local/share/fonts', '/usr/share/fonts/truetype'])

        for p in search_paths:
            for f in candidates:
                fp = os.path.join(p, f)
                if os.path.isfile(fp):
                    return fp
        return None

    _candidates = ['DejaVuSans.ttf', 'DejaVuSans-Bold.ttf', 'arialuni.ttf', 'ARIALUNI.TTF', 'ArialUnicodeMS.ttf', 'seguisym.ttf', 'SegoeUI.ttf', 'arial.ttf']
    font_path = _find_system_font(_candidates)
    if font_path:
        try:
            pdfmetrics.registerFont(TTFont('CustomSans', font_path))
            FONT_NAME = 'CustomSans'
            FONT_BOLD = 'CustomSans'
        except Exception:
            FONT_NAME = 'Helvetica'
            FONT_BOLD = 'Helvetica-Bold'
            logger.warning("Police système trouvée mais impossible de l'enregistrer, utilisation de Helvetica")
    else:
        FONT_NAME = 'Helvetica'
        FONT_BOLD = 'Helvetica-Bold'
        logger.warning("Aucune police Unicode trouvée, utilisation de Helvetica (risque d'affichage des accents)")
except:
    FONT_NAME = 'Helvetica'
    FONT_BOLD = 'Helvetica-Bold'
    logger.warning("Erreur lors de l'enregistrement des polices, utilisation de Helvetica")


class BulletinGenerator:
    """Classe pour générer les bulletins PDF"""
    
    def __init__(self, output_dir: str = "output/bulletins"):
        """
        Initialise le générateur
        
        Args:
            output_dir: Répertoire de sortie des PDFs
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Crée des styles personnalisés avec support UTF-8"""
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=20,
            textColor=colors.HexColor('#1a5490'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName=FONT_BOLD
        )
        
        self.header_style = ParagraphStyle(
            'CustomHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#2c5aa0'),
            spaceAfter=12,
            fontName=FONT_BOLD
        )
        
        self.subheader_style = ParagraphStyle(
            'SubHeader',
            parent=self.styles['Heading3'],
            fontSize=11,
            textColor=colors.HexColor('#555555'),
            spaceAfter=10,
            fontName=FONT_BOLD
        )
        
        self.normal_style = ParagraphStyle(
            'CustomNormal',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            fontName=FONT_NAME
        )

    def _sanitize_text(self, s: str) -> str:
        """Nettoie une chaîne pour le PDF: supprime caractères invisibles et BOM."""
        if s is None:
            return ''
        try:
            text = str(s)
        except Exception:
            text = ''
        # Enlever BOM, espaces zéro-width et caractères de contrôle courants
        for ch in ['\u200b', '\u200c', '\u200d', '\ufeff', '\u202a', '\u202b', '\u202c', '\u202d', '\u202e']:
            text = text.replace(ch, '')
        # Supprimer caractères de contrôle ASCII
        text = ''.join(c for c in text if ord(c) >= 32)
        return text
    
    def _create_header_footer(self, canvas, doc):
        """Ajoute en-tête et pied de page"""
        canvas.saveState()
        
        # Pied de page
        canvas.setFont('Helvetica', 8)
        canvas.setFillColor(colors.grey)
        canvas.drawString(
            2*cm, 
            1*cm, 
            f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}"
        )
        canvas.drawRightString(
            A4[0] - 2*cm,
            1*cm,
            f"Page {doc.page}"
        )
        
        canvas.restoreState()
    
    def generate_bulletin(
        self,
        etudiant: str,
        notes_detail: pd.DataFrame,
        moyenne_generale,
        mention: str,
        statut: str,
        rang: int = None,
        indicators: dict = None
    ) -> str:
        """
        Génère un bulletin PDF pour un étudiant
        
        Args:
            etudiant: Nom de l'étudiant
            notes_detail: DataFrame avec notes par matière
            moyenne_generale: Moyenne générale (float, Series ou dict)
            mention: Mention obtenue
            statut: Statut (Admis/Ajourné)
            rang: Rang dans la classe
            indicators: Indicateurs de classe (optionnel)
            
        Returns:
            Chemin du fichier PDF généré
        """
        # CORRECTION: Convertir moyenne_generale en float
        if isinstance(moyenne_generale, pd.Series):
            moyenne_generale = float(moyenne_generale.iloc[0])
        elif isinstance(moyenne_generale, dict):
            moyenne_generale = float(moyenne_generale.get('moyenne_generale', 0))
        else:
            moyenne_generale = float(moyenne_generale)
        
        # Nettoyer le nom et retirer caractères invisibles
        etudiant_clean = self._sanitize_text(etudiant)
        # Nettoyer le nom pour le fichier
        safe_name = "".join(c for c in etudiant_clean if c.isalnum() or c in (' ', '-', '_'))
        safe_name = safe_name.replace(' ', '_')
        filename = f"{self.output_dir}/bulletin_{safe_name}.pdf"
        
        # Créer le document avec encodage UTF-8
        doc = SimpleDocTemplate(
            filename, 
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2.5*cm,
            bottomMargin=2*cm,
            encoding='utf-8'
        )
        story = []
        
        # Ajouter le logo 2IE en haut du bulletin
        logo_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'logo_2ie.png')
        if not os.path.exists(logo_path):
            # Essayer d'autres emplacements possibles
            alternative_paths = [
                os.path.join(os.path.dirname(__file__), '..', 'logo_2ie.png'),
                os.path.join(os.getcwd(), 'assets', 'logo_2ie.png'),
                os.path.join(os.getcwd(), 'logo_2ie.png'),
            ]
            for alt_path in alternative_paths:
                if os.path.exists(alt_path):
                    logo_path = alt_path
                    break
        
        # Si le logo existe, l'ajouter en haut du document
        if os.path.exists(logo_path):
            try:
                logo = Image(logo_path, width=2*cm, height=2*cm)
                # Créer un tableau pour centrer le logo et le titre
                logo_title_data = [
                    [logo, Paragraph("BULLETIN DE NOTES 2IE", self.title_style)]
                ]
                logo_title_table = Table(logo_title_data, colWidths=[2.5*cm, 14*cm])
                logo_title_table.setStyle(TableStyle([
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('LEFTPADDING', (1, 0), (1, 0), 10),
                ]))
                story.append(logo_title_table)
            except Exception as e:
                logger.warning(f"⚠️ Impossible de charger le logo: {e}")
                # Fallback: afficher juste le titre sans logo
                story.append(Paragraph(
                    "BULLETIN DE NOTES 2IE",
                    self.title_style
                ))
        else:
            # Pas de logo trouvé, afficher juste le titre
            story.append(Paragraph(
                "BULLETIN DE NOTES 2IE",
                self.title_style
            ))
        
        story.append(Paragraph(
            "Année Universitaire 2024-2025",
            self.subheader_style
        ))
        story.append(Spacer(1, 0.8*cm))
        
        # Informations étudiant - Encadré
        info_data = [
            ['Étudiant:', etudiant_clean],
            ['Date d\'édition:', datetime.now().strftime('%d/%m/%Y')],
        ]
        
        if rang:
            info_data.append(['Rang:', f"{rang}{'er' if rang == 1 else 'ème'}"])
        
        info_table = Table(info_data, colWidths=[4.5*cm, 12*cm])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f0f5fa')),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('PADDING', (0, 0), (-1, -1), 12),
            ('BOX', (0, 0), (-1, -1), 1.5, colors.HexColor('#1a5490')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        story.append(info_table)
        story.append(Spacer(1, 1*cm))
        
        # Tableau des notes
        story.append(Paragraph("DÉTAIL DES NOTES PAR MATIÈRE", self.header_style))
        story.append(Spacer(1, 0.3*cm))
        
        table_data = [['Matière', 'Note (/20)', 'Coefficient', 'Note × Coef']]
        
        total_pondere = 0
        total_coef = 0
        
        for _, row in notes_detail.iterrows():
            coef = row.get('coefficient', 1)
            note_pond = row['note'] * coef
            total_pondere += note_pond
            total_coef += coef
            matiere_raw = row.get('matiere', '')
            matiere = self._sanitize_text(matiere_raw)

            table_data.append([
                matiere,
                f"{row['note']:.2f}",
                f"{coef:.1f}",
                f"{note_pond:.2f}"
            ])
        
        # Ligne de total
        table_data.append([
            'TOTAL',
            '',
            f"{total_coef:.1f}",
            f"{total_pondere:.2f}"
        ])
        
        notes_table = Table(table_data, colWidths=[7*cm, 3*cm, 3*cm, 3.5*cm])
        notes_table.setStyle(TableStyle([
            # En-tête
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a5490')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('ALIGN', (0, 1), (0, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), FONT_BOLD),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('TOPPADDING', (0, 0), (-1, 0), 12),
            
            # Corps
            ('FONTNAME', (0, 1), (-1, -2), FONT_NAME),
            ('FONTSIZE', (0, 1), (-1, -2), 10),
            ('GRID', (0, 0), (-1, -2), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -2), 
             [colors.white, colors.HexColor('#f9f9f9')]),
            ('PADDING', (0, 0), (-1, -1), 10),
            
            # Ligne de total
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#e8f0f7')),
            ('FONTNAME', (0, -1), (-1, -1), FONT_BOLD),
            ('LINEABOVE', (0, -1), (-1, -1), 2, colors.HexColor('#1a5490')),
        ]))
        story.append(notes_table)
        story.append(Spacer(1, 1*cm))
        
        # Résultats - Mise en évidence
        story.append(Paragraph("RÉSULTATS", self.header_style))
        story.append(Spacer(1, 0.3*cm))
        
        # Couleur selon le statut
        if statut == 'Admis':
            result_color = colors.HexColor('#d4edda')
            text_color = colors.HexColor('#155724')
            border_color = colors.HexColor('#28a745')
        else:
            result_color = colors.HexColor('#f8d7da')
            text_color = colors.HexColor('#721c24')
            border_color = colors.HexColor('#dc3545')
        
        # CORRECTION LIGNE 239 - moyenne_generale déjà convertie en float
        result_data = [
            ['Moyenne Générale', f"{moyenne_generale:.2f} / 20"],
            ['Mention', mention],
            ['STATUT', statut.upper()],
        ]
        
        result_table = Table(result_data, colWidths=[6*cm, 10.5*cm])
        result_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('PADDING', (0, 0), (-1, -1), 12),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            
            # Ligne de statut
            ('BACKGROUND', (0, 2), (-1, 2), result_color),
            ('TEXTCOLOR', (0, 2), (-1, 2), text_color),
            ('FONTNAME', (0, 2), (-1, 2), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 2), (-1, 2), 14),
            ('BOX', (0, 2), (-1, 2), 2, border_color),
            
            # Autres lignes
            ('GRID', (0, 0), (-1, 1), 0.5, colors.grey),
            ('BACKGROUND', (0, 0), (-1, 1), colors.HexColor('#f9f9f9')),
        ]))
        story.append(result_table)
        
        # Indicateurs de classe
        if indicators:
            story.append(Spacer(1, 1*cm))
            story.append(Paragraph("STATISTIQUES DE LA CLASSE", self.header_style))
            story.append(Spacer(1, 0.3*cm))
            
            ind_data = [
                ['Nombre d\'étudiants', str(indicators.get('nombre_etudiants', 'N/A'))],
                ['Moyenne de classe', f"{indicators.get('moyenne_classe', 0):.2f} / 20"],
                ['Médiane de classe', f"{indicators.get('mediane_classe', 0):.2f} / 20"],
                ['Taux de réussite', f"{indicators.get('taux_reussite', 0):.2f} %"],
                ['Note minimale', f"{indicators.get('note_min', 0):.2f} / 20"],
                ['Note maximale', f"{indicators.get('note_max', 0):.2f} / 20"],
            ]
            
            ind_table = Table(ind_data, colWidths=[8*cm, 8.5*cm])
            ind_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('PADDING', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f5fa')),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            story.append(ind_table)
        
        # Note de bas de page
        story.append(Spacer(1, 1.5*cm))
        story.append(Paragraph(
            "<i>Ce bulletin est généré automatiquement par le système de gestion des notes.</i>",
            self.normal_style
        ))
        
        # Génération du PDF
        doc.build(story, onFirstPage=self._create_header_footer, 
                  onLaterPages=self._create_header_footer)
        logger.info(f"✓ Bulletin généré : {filename}")
        
        return filename
    
    def generate_all_bulletins(
        self,
        df_notes: pd.DataFrame,
        df_moyennes: pd.DataFrame,
        indicators: dict = None
    ) -> list:
        """
        Génère les bulletins pour tous les étudiants
        
        Args:
            df_notes: DataFrame avec toutes les notes
            df_moyennes: DataFrame avec moyennes et mentions
            indicators: Indicateurs globaux
            
        Returns:
            Liste des fichiers générés
        """
        files_generated = []
        errors = []
        
        total = len(df_moyennes)
        logger.info(f"Génération de {total} bulletins...")
        
        for idx, row in df_moyennes.iterrows():
            try:
                etudiant = row['etudiant']
                notes_etudiant = df_notes[df_notes['etudiant'] == etudiant].copy()
                
                if notes_etudiant.empty:
                    logger.warning(f"⚠ Aucune note pour {etudiant}")
                    continue
                
                filename = self.generate_bulletin(
                    etudiant=etudiant,
                    notes_detail=notes_etudiant,
                    moyenne_generale=row['moyenne_generale'],
                    mention=row['mention'],
                    statut=row['statut'],
                    rang=row.get('rang'),
                    indicators=indicators
                )
                files_generated.append(filename)
                
                if (idx + 1) % 10 == 0:
                    logger.info(f"  Progression: {idx + 1}/{total}")
                    
            except Exception as e:
                error_msg = f"Erreur pour {row['etudiant']}: {str(e)}"
                logger.error(error_msg)
                errors.append(error_msg)
        
        logger.info(f"✓ {len(files_generated)} bulletins générés avec succès")
        
        if errors:
            logger.warning(f"⚠ {len(errors)} erreurs rencontrées")
            for error in errors:
                logger.warning(f"  - {error}")
        
        return files_generated
    
    def generate_summary_report(
        self,
        df_moyennes: pd.DataFrame,
        indicators: dict,
        output_file: str = None
    ) -> str:
        """
        Génère un rapport récapitulatif de la classe
        
        Args:
            df_moyennes: DataFrame avec les moyennes
            indicators: Dictionnaire d'indicateurs
            output_file: Nom du fichier de sortie
            
        Returns:
            Chemin du fichier généré
        """
        if output_file is None:
            output_file = f"{self.output_dir}/rapport_recapitulatif.pdf"
        
        doc = SimpleDocTemplate(output_file, pagesize=A4)
        story = []
        
        # Titre
        story.append(Paragraph(
            "RAPPORT RÉCAPITULATIF DE LA CLASSE",
            self.title_style
        ))
        story.append(Spacer(1, 0.5*cm))
        
        # Indicateurs globaux
        story.append(Paragraph("INDICATEURS GLOBAUX", self.header_style))
        
        ind_data = [
            ['Indicateur', 'Valeur'],
            ['Nombre d\'étudiants', str(indicators['nombre_etudiants'])],
            ['Moyenne de classe', f"{indicators['moyenne_classe']:.2f} / 20"],
            ['Médiane', f"{indicators['mediane_classe']:.2f} / 20"],
            ['Écart-type', f"{indicators['ecart_type']:.2f}"],
            ['Note minimale', f"{indicators['note_min']:.2f} / 20"],
            ['Note maximale', f"{indicators['note_max']:.2f} / 20"],
            ['Taux de réussite', f"{indicators['taux_reussite']:.2f} %"],
            ['Taux d\'excellence', f"{indicators['taux_excellence']:.2f} %"],
        ]
        
        ind_table = Table(ind_data, colWidths=[9*cm, 7*cm])
        ind_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a5490')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), 
             [colors.white, colors.HexColor('#f9f9f9')]),
            ('PADDING', (0, 0), (-1, -1), 10),
        ]))
        story.append(ind_table)
        story.append(Spacer(1, 1*cm))
        
        # Classement
        story.append(Paragraph("CLASSEMENT DES ÉTUDIANTS", self.header_style))
        
        # Trier par moyenne
        df_sorted = df_moyennes.sort_values(
            'moyenne_generale', 
            ascending=False
        ).reset_index(drop=True)
        
        class_data = [['Rang', 'Étudiant', 'Moyenne', 'Mention', 'Statut']]
        
        for idx, row in df_sorted.head(20).iterrows():  # Top 20
            class_data.append([
                str(idx + 1),
                row['etudiant'],
                f"{row['moyenne_generale']:.2f}",
                row['mention'],
                row['statut']
            ])
        
        class_table = Table(
            class_data, 
            colWidths=[2*cm, 7*cm, 2.5*cm, 3*cm, 2.5*cm]
        )
        class_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a5490')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('ALIGN', (1, 1), (1, -1), 'LEFT'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), 
             [colors.white, colors.HexColor('#f9f9f9')]),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(class_table)
        
        if len(df_sorted) > 20:
            story.append(Spacer(1, 0.3*cm))
            story.append(Paragraph(
                f"<i>Affichage des 20 premiers étudiants sur {len(df_sorted)}</i>",
                self.normal_style
            ))
        
        # Distribution des mentions
        story.append(Spacer(1, 1*cm))
        story.append(Paragraph("DISTRIBUTION DES MENTIONS", self.header_style))
        
        mention_counts = df_moyennes['mention'].value_counts()
        mention_data = [['Mention', 'Nombre', 'Pourcentage']]
        
        for mention, count in mention_counts.items():
            pct = (count / len(df_moyennes) * 100)
            mention_data.append([
                mention,
                str(count),
                f"{pct:.1f} %"
            ])
        
        mention_table = Table(mention_data, colWidths=[6*cm, 5*cm, 5*cm])
        mention_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a5490')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('PADDING', (0, 0), (-1, -1), 10),
        ]))
        story.append(mention_table)
        
        # Génération
        doc.build(story, onFirstPage=self._create_header_footer,
                  onLaterPages=self._create_header_footer)
        logger.info(f"✓ Rapport récapitulatif généré : {output_file}")
        
        return output_file


def main():
    """Fonction principale pour tester la génération"""
    # Données de test
    notes_data = {
        'etudiant': ['Alice Dupont'] * 4,
        'matiere': ['Mathématiques', 'Physique', 'Informatique', 'Anglais'],
        'note': [15.5, 13.0, 17.0, 14.5],
        'coefficient': [3, 2, 3, 2]
    }
    df_notes = pd.DataFrame(notes_data)
    
    moyennes_data = {
        'etudiant': ['Alice Dupont'],
        'moyenne_generale': [15.20],
        'mention': ['Bien'],
        'statut': ['Admis'],
        'rang': [1]
    }
    df_moyennes = pd.DataFrame(moyennes_data)
    
    indicators = {
        'nombre_etudiants': 50,
        'moyenne_classe': 13.5,
        'mediane_classe': 13.2,
        'ecart_type': 2.3,
        'note_min': 8.5,
        'note_max': 18.2,
        'taux_reussite': 85.0,
        'taux_excellence': 12.0
    }
    
    generator = BulletinGenerator()
    
    # Générer un bulletin
    generator.generate_bulletin(
        etudiant='Alice Dupont',
        notes_detail=df_notes,
        moyenne_generale=15.20,
        mention='Bien',
        statut='Admis',
        rang=1,
        indicators=indicators
    )
    
    # Générer le rapport récapitulatif
    generator.generate_summary_report(df_moyennes, indicators)
    
    print("✓ Bulletins et rapport générés avec succès!")


if __name__ == "__main__":
    main()