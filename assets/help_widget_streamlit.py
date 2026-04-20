"""
Widget Streamlit - 'Besoin d'aide ?'
À intégrer dans votre application Streamlit

Usage:
------
import streamlit as st
from help_widget_streamlit import show_help_widget

show_help_widget()
"""

import streamlit as st
from datetime import datetime

def show_help_widget():
    """Affiche le widget 'Besoin d'aide ?' dans Streamlit"""
    
    st.markdown("---")
    
    # En-tête
    col1, col2 = st.columns([1, 4])
    with col1:
        st.markdown("## ❓", unsafe_allow_html=True)
    with col2:
        st.markdown("### Besoin d'aide ?")
    
    # Alerte de sécurité
    st.warning(
        "**⚠️ Information de sécurité :** Vérifiez que vous utilisez le bon "
        "**nom d'utilisateur** et **mot de passe**. Les mots de passe sont sensibles à la casse."
    )
    
    # Boutons principaux
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button(
            "📚 Documentation Complète",
            use_container_width=True,
            key="help_doc_btn"
        ):
            st.markdown(
                "[Accéder à la documentation](./assets/documentation_page.html)",
                unsafe_allow_html=True
            )
            st.info("Ouverture de la documentation dans une nouvelle fenêtre...")
    
    with col2:
        if st.button(
            "💬 Support Technique",
            use_container_width=True,
            key="help_support_btn"
        ):
            st.markdown(
                "[Accéder au support](./assets/support_page.html)",
                unsafe_allow_html=True
            )
            st.info("Ouverture du support dans une nouvelle fenêtre...")
    
    # Questions courantes
    st.markdown("### ❓ Questions Courantes")
    
    with st.expander("Comment se connecter ?"):
        st.markdown("""
        1. Entrez votre **identifiant** ou **email**
        2. Entrez votre **mot de passe** (sensible à la casse)
        3. Cliquez sur **Connexion**
        
        ⚠️ Si vous oubliez votre mot de passe, cliquez sur **Mot de passe oublié ?**
        """)
    
    with st.expander("J'ai oublié mon mot de passe"):
        st.markdown("""
        1. Cliquez sur **Mot de passe oublié ?** à la connexion
        2. Entrez votre **email**
        3. Suivez les instructions envoyées par email
        4. Créez un nouveau mot de passe sécurisé
        
        **Assistance :** [Contact support](mailto:support@2ie.bf)
        """)
    
    with st.expander("Je ne peux pas me connecter"):
        st.markdown("""
        **Vérifications :**
        - ✓ Identifiant et mot de passe corrects
        - ✓ Majuscules/minuscules correctes (sensible à la casse)
        - ✓ Pas d'espaces au début ou à la fin
        - ✓ Compte activé
        
        **Solutions :**
        1. Réinitialisez votre mot de passe
        2. Videz le cache du navigateur
        3. Testez avec un autre navigateur
        
        **Besoin d'aide ?** [Contactez le support](mailto:support@2ie.bf)
        """)
    
    with st.expander("Comment importer des données ?"):
        st.markdown("""
        **Administrateur :**
        1. Allez au **Dashboard Admin**
        2. Section **Import Données**
        3. Sélectionnez le fichier CSV
        4. Vérifiez les en-têtes
        5. Cliquez **Importer**
        
        📖 [Guide complet](./assets/documentation_page.html#donnees)
        """)
    
    # Informations de contact
    st.markdown("### 📞 Nous Contacter")
    
    contact_col1, contact_col2 = st.columns(2)
    
    with contact_col1:
        st.markdown("""
        **📧 Email**
        - Support: [support@2ie.bf](mailto:support@2ie.bf)
        - Bugs: [bugs@2ie.bf](mailto:bugs@2ie.bf)
        """)
    
    with contact_col2:
        st.markdown("""
        **📱 Téléphone & Chat**
        - Tél: [+226 50 48 00 00](tel:+22650480000) (poste 2024)
        - Slack: #support-notes-2ie
        """)
    
    # Infos support
    st.info(
        "⏰ **Heures de support :** Lun-Ven, 08:00 - 17:00\n"
        "⚡ **Temps de réponse :** Email 2h • Chat 15 min • Téléphone immédiat"
    )
    
    # Ressources additionnelles
    st.markdown("### 📚 Ressources Additionnelles")
    
    resource_col1, resource_col2 = st.columns(2)
    
    with resource_col1:
        st.markdown("""
        **📖 [Documentation Complète](./assets/DOCUMENTATION_COMPLETE.md)**
        
        Guide technique complet au format Markdown
        """)
    
    with resource_col2:
        st.markdown("""
        **❓ [FAQ Détaillée](./assets/FAQ_COMPLET.md)**
        
        Réponses détaillées aux questions fréquentes
        """)
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #888; font-size: 0.8em;'>
        Système de Gestion des Notes 2IE<br>
        © 2024 Institut International d'Ingénierie de l'Eau et de l'Environnement<br>
        <a href='https://www.2ie-edu.org' style='color: #4a9eff; text-decoration: none;'>www.2ie-edu.org</a>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_help_sidebar():
    """Affiche le widget 'Besoin d'aide ?' dans la sidebar"""
    
    with st.sidebar:
        st.markdown("---")
        st.markdown("### ❓ Besoin d'aide ?")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📚 Doc", use_container_width=True, key="sidebar_doc"):
                st.info("Ouvrir la documentation dans cette fenêtre")
        
        with col2:
            if st.button("💬 Support", use_container_width=True, key="sidebar_support"):
                st.info("Ouvrir le support dans cette fenêtre")
        
        # Contacts rapides
        with st.expander("📞 Contacts", expanded=False):
            st.markdown("""
            📧 **support@2ie.bf**
            🐛 **bugs@2ie.bf**
            📱 **+226 50 48 00 00**
            💬 **#support-notes-2ie**
            """)


if __name__ == "__main__":
    st.set_page_config(page_title="Aide", layout="wide")
    st.title("Besoin d'aide ?")
    show_help_widget()
