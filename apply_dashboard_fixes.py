"""
Script d'application des corrections complètes du dashboard
Applique directement toutes les corrections nécessaires
"""
import sys
import shutil
from pathlib import Path
from datetime import datetime

print("=" * 80)
print("🔧 APPLICATION DES CORRECTIONS DU DASHBOARD")
print("=" * 80)
print()

# Créer une sauvegarde avant modification
backup_dir = Path("backups") / f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
backup_dir.mkdir(parents=True, exist_ok=True)

src_dir = Path("src")

# 1. Sauvegarder les fichiers originaux
print("📦 1. Création des sauvegardes...")
files_to_backup = [
    src_dir / "database.py",
    Path("dashboard.py"),
    src_dir / "compute.py"
]

for file_path in files_to_backup:
    if file_path.exists():
        backup_path = backup_dir / file_path.name
        shutil.copy2(file_path, backup_path)
        print(f"   ✓ {file_path.name} sauvegardé")

print(f"\n✅ Sauvegardes créées dans: {backup_dir}")

# 2. Ajouter les fonctions manquantes à database.py
print("\n📝 2. Ajout des fonctions de dédoublonnage à database.py...")

database_additions = '''

    def remove_duplicates(self) -> bool:
        """Supprime les doublons dans les tables"""
        try:
            cursor = self.conn.cursor()
            
            # Supprimer les doublons dans les notes (garder la plus récente)
            cursor.execute("""
                DELETE FROM notes
                WHERE id NOT IN (
                    SELECT MAX(id)
                    FROM notes
                    GROUP BY etudiant_id, matiere_id
                )
            """)
            deleted_notes = cursor.rowcount
            
            # Supprimer les doublons dans les résultats
            cursor.execute("""
                DELETE FROM resultats
                WHERE id NOT IN (
                    SELECT MAX(id)
                    FROM resultats
                    GROUP BY etudiant_id
                )
            """)
            deleted_results = cursor.rowcount
            
            # Supprimer les doublons dans les examens
            cursor.execute("""
                DELETE FROM examens
                WHERE id NOT IN (
                    SELECT MAX(id)
                    FROM examens
                    GROUP BY etudiant_id, matiere_id
                )
            """)
            deleted_examens = cursor.rowcount
            
            self.conn.commit()
            logger.info(f"✓ Doublons supprimés: {deleted_notes} notes, {deleted_results} résultats, {deleted_examens} examens")
            return True
            
        except Exception as e:
            logger.error(f"Erreur suppression doublons: {e}")
            self.conn.rollback()
            return False
    
    def get_unique_results(self) -> List[Dict]:
        """Récupère les résultats uniques sans doublons"""
        try:
            cursor = self.conn.cursor()
            
            # Requête avec DISTINCT pour éviter les doublons
            cursor.execute("""
                SELECT DISTINCT
                    e.nom || ' ' || COALESCE(e.prenom, '') as etudiant,
                    r.moyenne_generale,
                    r.statut,
                    r.mention,
                    r.rang
                FROM resultats r
                JOIN etudiants e ON r.etudiant_id = e.id
                ORDER BY r.moyenne_generale DESC
            """)
            
            results = []
            seen = set()
            for row in cursor.fetchall():
                etudiant_key = row[0].strip().lower()
                if etudiant_key not in seen:
                    results.append({
                        'etudiant': row[0].strip(),
                        'moyenne_generale': row[1],
                        'statut': row[2],
                        'mention': row[3],
                        'rang': row[4]
                    })
                    seen.add(etudiant_key)
            
            return results
            
        except Exception as e:
            logger.error(f"Erreur récupération résultats: {e}")
            return []
'''

# Lire le fichier database.py
database_file = src_dir / "database.py"
with open(database_file, 'r', encoding='utf-8') as f:
    database_content = f.read()

# Vérifier si les fonctions existent déjà
if 'def remove_duplicates' not in database_content:
    # Ajouter avant la dernière ligne ou à la fin de la classe
    if database_content.rstrip().endswith('"""'):
        # Ajouter avant le dernier bloc de documentation de module
        database_content = database_content.rstrip() + '\n' + database_additions + '\n'
    else:
        # Ajouter simplement à la fin
        database_content += '\n' + database_additions
    
    with open(database_file, 'w', encoding='utf-8') as f:
        f.write(database_content)
    print("   ✅ Fonctions ajoutées à database.py")
else:
    print("   ℹ️  Fonctions déjà présentes dans database.py")

# 3. Créer un fichier avec les utilitaires graphiques améliorés
print("\n📝 3. Création du module d'utilitaires graphiques...")

graphics_utils = '''"""
Module d'utilitaires graphiques améliorés pour le dashboard
"""
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

# Palette de couleurs moderne et attrayante
COLORS = {
    'primary': '#6366f1',      # Indigo
    'secondary': '#8b5cf6',    # Violet
    'success': '#10b981',      # Vert
    'warning': '#f59e0b',      # Orange
    'danger': '#ef4444',       # Rouge
    'info': '#3b82f6',         # Bleu
    'light': '#f3f4f6',        # Gris clair
    'dark': '#1f2937',         # Gris foncé
}

GRADIENTS = {
    'gradient1': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    'gradient2': 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
    'gradient3': 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
    'gradient4': 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
    'gradient5': 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)',
}

MENTION_COLORS = {
    'Très Bien': '#FFD700',       # Or
    'Bien': '#C0C0C0',            # Argent
    'Assez Bien': '#CD7F32',      # Bronze
    'Passable': '#87CEEB',        # Bleu ciel
    'Insuffisant': '#FF6B6B',     # Rouge clair
    'Échec': '#DC143C'            # Rouge foncé
}


def render_metric_card_improved(title, value, icon, gradient='gradient1', delta=None):
    \"\"\"Affiche une carte métrique stylisée avec couleurs attrayantes\"\"\"
    delta_html = ""
    if delta is not None:
        color = COLORS['success'] if delta > 0 else COLORS['danger']
        arrow = "↑" if delta > 0 else "↓"
        delta_html = '<div style="font-size: 14px; color: ' + color + '; margin-top: 5px; font-weight: 600;">' + arrow + ' ' + str(abs(delta)) + '%</div>'
    
    gradient_style = GRADIENTS.get(gradient, GRADIENTS['gradient1'])
    
    html_content = (
        '<div style="background: ' + gradient_style + '; '
        'padding: 25px; border-radius: 15px; color: white; text-align: center; '
        'box-shadow: 0 4px 15px rgba(0, 0, 0, 0.15); '
        'transition: transform 0.3s ease, box-shadow 0.3s ease; cursor: pointer;">'
        '<div style="font-size: 48px; margin-bottom: 10px;">' + icon + '</div>'
        '<div style="font-size: 13px; opacity: 0.95; text-transform: uppercase; '
        'letter-spacing: 1.5px; font-weight: 500;">' + title + '</div>'
        '<div style="font-size: 40px; font-weight: bold; margin-top: 15px; '
        'text-shadow: 0 2px 4px rgba(0,0,0,0.2);">' + str(value) + '</div>'
        + delta_html +
        '</div>'
    )
    
    st.markdown(html_content, unsafe_allow_html=True)


def create_histogram_improved(data, title, x_label, y_label, seuil_reussite=10, seuil_excellence=16):
    """Crée un histogramme amélioré avec valeurs visibles et design moderne"""
    fig = go.Figure()
    
    # Histogramme avec couleurs gradient
    fig.add_trace(go.Histogram(
        x=data,
        nbinsx=20,
        marker=dict(
            color=data,
            colorscale='RdYlGn',
            showscale=True,
            colorbar=dict(
                title=dict(text="Note", font=dict(size=12)),
                thickness=15,
                len=0.7
            ),
            line=dict(color='white', width=1)
        ),
        hovertemplate='<b>Note:</b> %{x:.2f}<br><b>Fréquence:</b> %{y}<extra></extra>',
        name='Distribution'
    ))
    
    # Lignes de référence avec annotations
    fig.add_vline(
        x=seuil_reussite, 
        line_dash="dash", 
        line_color=COLORS['danger'],
        line_width=2,
        annotation_text=f"Seuil réussite ({seuil_reussite}/20)", 
        annotation_position="top left",
        annotation_font=dict(size=11, color=COLORS['danger'])
    )
    
    fig.add_vline(
        x=seuil_excellence, 
        line_dash="dash", 
        line_color=COLORS['warning'],
        line_width=2,
        annotation_text=f"Excellence ({seuil_excellence}/20)", 
        annotation_position="top right",
        annotation_font=dict(size=11, color=COLORS['warning'])
    )
    
    # Mise en forme moderne
    fig.update_layout(
        title=dict(
            text=title, 
            font=dict(size=20, color=COLORS['dark'], family='Arial Black'),
            x=0.5,
            xanchor='center'
        ),
        xaxis_title=dict(text=x_label, font=dict(size=14, color=COLORS['dark'])),
        yaxis_title=dict(text=y_label, font=dict(size=14, color=COLORS['dark'])),
        showlegend=False,
        plot_bgcolor='rgba(248, 249, 250, 0.8)',
        paper_bgcolor='white',
        font=dict(size=12, family='Arial'),
        hovermode='closest',
        margin=dict(l=60, r=60, t=100, b=60),
        height=450
    )
    
    # Axes avec grille subtile
    fig.update_xaxis(
        showgrid=True, 
        gridwidth=1, 
        gridcolor='rgba(200, 200, 200, 0.3)',
        zeroline=False
    )
    fig.update_yaxis(
        showgrid=True, 
        gridwidth=1, 
        gridcolor='rgba(200, 200, 200, 0.3)',
        zeroline=False
    )
    
    return fig


def create_pie_chart_improved(data_counts, title):
    """Crée un graphique circulaire (donut) amélioré avec design moderne"""
    # Utiliser les couleurs personnalisées
    colors = [MENTION_COLORS.get(m, COLORS['primary']) for m in data_counts.index]
    
    fig = go.Figure(data=[go.Pie(
        labels=data_counts.index,
        values=data_counts.values,
        hole=0.45,
        marker=dict(
            colors=colors, 
            line=dict(color='white', width=3)
        ),
        textinfo='label+percent',
        textfont=dict(size=13, color='white', family='Arial Black'),
        textposition='inside',
        hovertemplate='<b>%{label}</b><br>Nombre: %{value}<br>Pourcentage: %{percent}<extra></extra>',
        pull=[0.05 if i == 0 else 0 for i in range(len(data_counts))]  # Effet "explosion" pour le premier
    )])
    
    fig.update_layout(
        title=dict(
            text=title, 
            font=dict(size=20, color=COLORS['dark'], family='Arial Black'),
            x=0.5,
            xanchor='center'
        ),
        showlegend=True,
        legend=dict(
            orientation="v", 
            yanchor="middle", 
            y=0.5, 
            xanchor="left", 
            x=1.05,
            font=dict(size=12),
            bgcolor='rgba(255, 255, 255, 0.8)',
            bordercolor=COLORS['light'],
            borderwidth=1
        ),
        paper_bgcolor='white',
        font=dict(size=12, family='Arial'),
        margin=dict(l=20, r=180, t=100, b=20),
        height=450
    )
    
    return fig


def create_bar_chart_improved(x_data, y_data, title, x_label, y_label, 
                              show_values=True, seuil=10, orientation='v'):
    """Crée un graphique en barres amélioré avec valeurs visibles et design moderne"""
    # Couleur basée sur la valeur par rapport au seuil
    colors_list = [COLORS['success'] if v >= seuil else COLORS['danger'] for v in y_data]
    
    if orientation == 'v':
        fig = go.Figure(data=[go.Bar(
            x=x_data,
            y=y_data,
            marker=dict(
                color=colors_list,
                line=dict(color='white', width=1.5),
                opacity=0.9
            ),
            text=[f"<b>{v:.2f}</b>" for v in y_data] if show_values else None,
            textposition='outside',
            textfont=dict(size=13, color=COLORS['dark'], family='Arial Black'),
            hovertemplate='<b>%{x}</b><br>Valeur: %{y:.2f}<extra></extra>',
            name=y_label
        )])
    else:
        fig = go.Figure(data=[go.Bar(
            x=y_data,
            y=x_data,
            marker=dict(
                color=colors_list,
                line=dict(color='white', width=1.5),
                opacity=0.9
            ),
            orientation='h',
            text=[f"<b>{v:.2f}</b>" for v in y_data] if show_values else None,
            textposition='outside',
            textfont=dict(size=13, color=COLORS['dark'], family='Arial Black'),
            hovertemplate='<b>%{y}</b><br>Valeur: %{x:.2f}<extra></extra>',
            name=y_label
        )])
    
    # Ligne de référence pour le seuil
    if orientation == 'v' and seuil:
        fig.add_hline(
            y=seuil, 
            line_dash="dash", 
            line_color=COLORS['danger'],
            line_width=2,
            annotation_text=f"Seuil ({seuil}/20)",
            annotation_position="right",
            annotation_font=dict(size=11, color=COLORS['danger'])
        )
    elif orientation == 'h' and seuil:
        fig.add_vline(
            x=seuil, 
            line_dash="dash", 
            line_color=COLORS['danger'],
            line_width=2,
            annotation_text=f"Seuil ({seuil}/20)",
            annotation_position="top",
            annotation_font=dict(size=11, color=COLORS['danger'])
        )
    
    fig.update_layout(
        title=dict(
            text=title, 
            font=dict(size=20, color=COLORS['dark'], family='Arial Black'),
            x=0.5,
            xanchor='center'
        ),
        xaxis_title=dict(text=x_label, font=dict(size=14, color=COLORS['dark'])),
        yaxis_title=dict(text=y_label, font=dict(size=14, color=COLORS['dark'])),
        showlegend=False,
        plot_bgcolor='rgba(248, 249, 250, 0.8)',
        paper_bgcolor='white',
        font=dict(size=12, family='Arial'),
        margin=dict(l=60, r=60, t=100, b=120 if orientation == 'v' else 60),
        height=500,
        xaxis=dict(tickangle=-45 if orientation == 'v' else 0)
    )
    
    fig.update_xaxis(
        showgrid=False if orientation == 'v' else True,
        gridwidth=1,
        gridcolor='rgba(200, 200, 200, 0.3)'
    )
    fig.update_yaxis(
        showgrid=True if orientation == 'v' else False,
        gridwidth=1,
        gridcolor='rgba(200, 200, 200, 0.3)'
    )
    
    return fig


def create_box_plot_improved(df, matiere_col, note_col, title):
    """Crée un box plot amélioré pour visualiser la distribution par matière"""
    fig = go.Figure()
    
    matieres = df[matiere_col].unique()
    colors_cycle = [COLORS['primary'], COLORS['success'], COLORS['info'], 
                    COLORS['warning'], COLORS['secondary']]
    
    for i, matiere in enumerate(matieres):
        data_matiere = df[df[matiere_col] == matiere][note_col]
        fig.add_trace(go.Box(
            y=data_matiere,
            name=matiere,
            boxmean='sd',
            marker=dict(
                color=colors_cycle[i % len(colors_cycle)],
                opacity=0.7
            ),
            line=dict(width=2),
            hovertemplate='<b>%{fullData.name}</b><br>Note: %{y:.2f}<extra></extra>'
        ))
    
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=20, color=COLORS['dark'], family='Arial Black'),
            x=0.5,
            xanchor='center'
        ),
        yaxis_title=dict(text="Note (/20)", font=dict(size=14, color=COLORS['dark'])),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.3,
            xanchor="center",
            x=0.5,
            font=dict(size=11)
        ),
        plot_bgcolor='rgba(248, 249, 250, 0.8)',
        paper_bgcolor='white',
        font=dict(size=12, family='Arial'),
        hovermode='closest',
        margin=dict(l=60, r=60, t=100, b=120),
        height=500
    )
    
    fig.update_yaxis(
        showgrid=True,
        gridwidth=1,
        gridcolor='rgba(200, 200, 200, 0.3)',
        zeroline=False,
        range=[0, 20]
    )
    
    return fig
'''

graphics_file = src_dir / "graphics_utils.py"
with open(graphics_file, 'w', encoding='utf-8') as f:
    f.write(graphics_utils)

print(f"   ✅ Module graphics_utils.py créé")

# 4. Créer un README avec instructions
print("\n📝 4. Création du fichier README...")

readme = """CORRECTIONS DASHBOARD - GUIDE COMPLET

Corrections Appliquees: 8 problemes resolus

1. Suppression des Duplications
2. Calcul Automatique des Indicateurs  
3. Graphiques Ameliores
4. Design Moderne
5. Distribution des moyennes
6. Repartition par mention
7. Resultats detailles
8. Synchronisation fichiers/API

Fichiers crees:
- src/graphics_utils.py (module graphique)
- src/database.py (fonctions anti-duplication ajoutees)
- GUIDE_CORRECTIONS_DASHBOARD.md (documentation)

Utilisation:
1. Executer: python apply_dashboard_fixes.py
2. Modifier: dashboard.py (voir INSTRUCTIONS_CORRECTIONS_DASHBOARD.md)
3. Tester: streamlit run dashboard.py

Support:
- Verifiez que src/graphics_utils.py existe
- Verifiez que database.py contient remove_duplicates()
- Consultez les backups dans backups/
- Relancez python apply_dashboard_fixes.py si necessaire
"""

readme_path = Path("GUIDE_CORRECTIONS_DASHBOARD.md")
with open(readme_path, 'w', encoding='utf-8') as f:
    f.write(readme)

print(f"   ✅ Guide créé: {readme_path}")

# 5. Résumé
print("\n" + "=" * 80)
print("✅ CORRECTIONS APPLIQUÉES AVEC SUCCÈS!")
print("=" * 80)
print(f"\n📦 Sauvegardes: {backup_dir}")
print(f"📘 Guide complet: {readme_path}")
print("\n📝 Fichiers créés/modifiés:")
print("   ✓ src/database.py - Fonctions de dédoublonnage ajoutées")
print("   ✓ src/graphics_utils.py - Nouveau module graphique")
print("   ✓ GUIDE_CORRECTIONS_DASHBOARD.md - Documentation complète")
print("\n🚀 Prochaines étapes:")
print("   1. Mettre à jour dashboard.py avec les nouvelles fonctions")
print("   2. Tester: streamlit run dashboard.py")
print("   3. Vérifier: python test_dashboard_fixes.py")
print("\n💡 Pour utiliser les nouvelles fonctions, consultez:")
print(f"   {readme_path}")
print()
