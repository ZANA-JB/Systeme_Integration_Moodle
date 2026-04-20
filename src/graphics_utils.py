"""
Module d'utilitaires graphiques pour le dashboard
Compatibilité avec Plotly et Streamlit
"""
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st
import pandas as pd

# Palette de couleurs moderne
COLORS = {
    'primary': '#6366f1',  # Indigo
    'secondary': '#8b5cf6', # Violet
    'success': '#10b981',  # Vert
    'warning': '#f59e0b',  # Orange
    'danger': '#ef4444',   # Rouge
    'info': '#3b82f6',     # Bleu
    'dark': '#1f2937',     # Gris foncé
    'light': '#f3f4f6',    # Gris clair
}

# Couleurs pour les mentions
MENTION_COLORS = {
    'Très Bien': '#FFD700',    # Or
    'Bien': '#C0C0C0',         # Argent
    'Assez Bien': '#CD7F32',   # Bronze
    'Passable': '#87CEEB',     # Bleu ciel
    'Échec': '#FF6B6B'         # Rouge
}

def render_metric_card(title, value, icon, delta=None):
    """Affiche une carte métrique stylisée"""
    delta_html = ""
    if delta:
        color = "green" if delta > 0 else "red"
        delta_html = f'<div style="color: {color};">{"↑" if delta > 0 else "↓"} {abs(delta)}%</div>'
    
    st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 20px; border-radius: 10px; color: white; text-align: center;">
            <div style="font-size: 40px;">{icon}</div>
            <div style="font-size: 14px;">{title}</div>
            <div style="font-size: 32px; font-weight: bold;">{value}</div>
            {delta_html}
        </div>
    """, unsafe_allow_html=True)


def render_metric_card(title, value, icon, delta=None):
    """Affiche une carte métrique stylisée"""
    delta_html = ""
    if delta:
        color = "green" if delta > 0 else "red"
        delta_html = f'<div style="color: {color};">{"↑" if delta > 0 else "↓"} {abs(delta)}%</div>'
    
    st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 20px; border-radius: 10px; color: white; text-align: center;">
            <div style="font-size: 40px;">{icon}</div>
            <div style="font-size: 14px;">{title}</div>
            <div style="font-size: 32px; font-weight: bold;">{value}</div>
            {delta_html}
        </div>
    """, unsafe_allow_html=True)


def create_histogram_improved(data, title, x_label, y_label, seuil_reussite=10, seuil_excellence=16):
    """Crée un histogramme amélioré avec valeurs visibles et design moderne"""
    fig = go.Figure()
    
    # Histogramme avec couleurs
    fig.add_trace(go.Histogram(
        x=data,
        nbinsx=20,
        marker=dict(
            color=COLORS['primary'],
            line=dict(color='white', width=1)
        ),
        hovertemplate='<b>Note:</b> %{x:.2f}<br><b>Fréquence:</b> %{y}<extra></extra>',
        name='Distribution'
    ))
    
    # Lignes de référence
    fig.add_vline(
        x=seuil_reussite, 
        line_dash="dash", 
        line_color=COLORS['danger'],
        line_width=2,
        annotation_text=f"Seuil réussite ({seuil_reussite}/20)", 
        annotation_position="top left"
    )
    
    fig.add_vline(
        x=seuil_excellence, 
        line_dash="dash", 
        line_color=COLORS['warning'],
        line_width=2,
        annotation_text=f"Excellence ({seuil_excellence}/20)", 
        annotation_position="top right"
    )
    
    # Mise en forme
    fig.update_layout(
        title=title,
        xaxis_title=x_label,
        yaxis_title=y_label,
        showlegend=False,
        plot_bgcolor='rgba(248, 249, 250, 0.8)',
        paper_bgcolor='white',
        hovermode='closest',
        margin=dict(l=60, r=60, t=100, b=60),
        height=450
    )
    
    return fig


def create_pie_chart_improved(data_counts, title):
    """Crée un graphique circulaire (donut) amélioré"""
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
        textposition='inside',
        hovertemplate='<b>%{label}</b><br>Nombre: %{value}<br>Pourcentage: %{percent}<extra></extra>',
        pull=[0.05 if i == 0 else 0 for i in range(len(data_counts))]
    )])
    
    fig.update_layout(
        title=title,
        showlegend=True,
        plot_bgcolor='white',
        paper_bgcolor='white',
        margin=dict(l=20, r=180, t=100, b=20),
        height=450
    )
    
    return fig


def create_bar_chart_improved(x_data, y_data, title, x_label, y_label, 
                              show_values=True, seuil=10, orientation='v'):
    """Crée un graphique en barres amélioré"""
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
            text=[f"{v:.2f}" for v in y_data] if show_values else None,
            textposition='outside',
            hovertemplate='<b>%{x}</b><br>Valeur: %{y:.2f}<extra></extra>',
            name=y_label
        )])
        
        # Ligne de référence pour le seuil
        if seuil:
            fig.add_hline(
                y=seuil, 
                line_dash="dash", 
                line_color=COLORS['danger'],
                line_width=2,
                annotation_text=f"Seuil ({seuil}/20)",
                annotation_position="right"
            )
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
            text=[f"{v:.2f}" for v in y_data] if show_values else None,
            textposition='outside',
            hovertemplate='<b>%{y}</b><br>Valeur: %{x:.2f}<extra></extra>',
            name=y_label
        )])
        
        if seuil:
            fig.add_vline(
                x=seuil, 
                line_dash="dash", 
                line_color=COLORS['danger'],
                line_width=2,
                annotation_text=f"Seuil ({seuil}/20)",
                annotation_position="top"
            )
    
    fig.update_layout(
        title=title,
        xaxis_title=x_label,
        yaxis_title=y_label,
        showlegend=False,
        plot_bgcolor='rgba(248, 249, 250, 0.8)',
        paper_bgcolor='white',
        margin=dict(l=60, r=60, t=100, b=120 if orientation == 'v' else 60),
        height=500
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
        title=title,
        yaxis_title="Note (/20)",
        showlegend=True,
        plot_bgcolor='rgba(248, 249, 250, 0.8)',
        paper_bgcolor='white',
        hovermode='closest',
        margin=dict(l=60, r=60, t=100, b=120),
        height=500
    )
    
    return fig
