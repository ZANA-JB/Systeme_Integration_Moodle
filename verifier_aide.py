#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de vérification - Aide et Support
Valide que tous les fichiers d'aide sont en place et accessibles
"""

import os
import sys
from pathlib import Path

def check_files():
    """Vérifie que tous les fichiers d'aide existent"""
    
    print("="*50)
    print("✅ VÉRIFICATION AIDE ET SUPPORT")
    print("="*50)
    print()
    
    base_path = Path(__file__).parent
    
    files_to_check = {
        "src/main.py": "Fichier principal (modifié)",
        "assets/documentation_page.html": "Page de documentation",
        "assets/support_page.html": "Page de support",
        "assets/index.html": "Page d'index",
        "assets/help_config.env": "Configuration d'URLs",
        "assets/URLs_AIDE_README.md": "Guide d'URLs",
        "assets/DOCUMENTATION_COMPLETE.md": "Markdown documentation",
        "assets/FAQ_COMPLET.md": "FAQ complète",
        "LANCER_SERVEUR_AIDE.bat": "Script serveur local",
        "README_INSTALLATION_AIDE.md": "Ce guide",
    }
    
    all_ok = True
    
    for file_path, description in files_to_check.items():
        full_path = base_path / file_path
        exists = full_path.exists()
        status = "✅" if exists else "❌"
        
        print(f"{status} {file_path}")
        if not exists:
            all_ok = False
            print(f"   → {description} (MANQUANT)")
        else:
            size_kb = full_path.stat().st_size / 1024
            print(f"   → {description} ({size_kb:.1f} KB)")
    
    print()
    print("="*50)
    
    if all_ok:
        print("✅ TOUS LES FICHIERS SONT EN PLACE!")
        print()
        print("📖 PROCHAINES ÉTAPES:")
        print()
        print("1. Testez localement:")
        print("   py LANCER_SERVEUR_AIDE.bat")
        print()
        print("2. Accédez aux pages:")
        print("   http://localhost:8888/assets/")
        print()
        print("3. Lancez l'app:")
        print("   py -m streamlit run main.py")
        print()
        print("4. Vérifiez le lien 'Besoin d'aide?' sur la connexion")
        print()
        return 0
    else:
        print("❌ CERTAINS FICHIERS MANQUENT!")
        print()
        print("Veuillez relancer le script d'installation.")
        return 1

def check_file_content():
    """Vérifie que le contenu des fichiers est correct"""
    
    print()
    print("="*50)
    print("✅ VÉRIFICATION DU CONTENU")
    print("="*50)
    print()
    
    base_path = Path(__file__).parent
    
    # Vérifier que src/main.py contient les bons liens
    main_py = base_path / "src" / "main.py"
    if main_py.exists():
        content = main_py.read_text(encoding='utf-8')
        
        checks = {
            "https://help.2ie.bf/documentation/": "Lien documentation",
            "https://help.2ie.bf/support/": "Lien support",
            "📚 Documentation": "Texte documentation",
            "💬 Support Technique": "Texte support",
        }
        
        print("✅ Contenu de src/main.py:")
        for check_text, description in checks.items():
            found = check_text in content
            status = "✅" if found else "❌"
            print(f"  {status} {description}")
    
    # Vérifier les fichiers HTML
    html_files = [
        ("assets/documentation_page.html", "Documentation HTML"),
        ("assets/support_page.html", "Support HTML"),
    ]
    
    print()
    print("✅ Fichiers HTML:")
    for file_path, description in html_files:
        full_path = base_path / file_path
        if full_path.exists():
            content = full_path.read_text(encoding='utf-8')
            has_sections = "<section" in content
            has_nav = "<nav" in content or "onclick" in content
            status = "✅" if (has_sections and has_nav) else "⚠️"
            print(f"  {status} {description}")

def display_urls():
    """Affiche les URLs à utiliser"""
    
    print()
    print("="*50)
    print("🔗 URLS À UTILISER")
    print("="*50)
    print()
    
    print("📍 EN DÉVELOPPEMENT (local):")
    print("  Documentation: http://localhost:8888/assets/documentation_page.html")
    print("  Support:       http://localhost:8888/assets/support_page.html")
    print("  Index:         http://localhost:8888/assets/")
    print()
    
    print("📍 EN PRODUCTION:")
    print("  Documentation: https://help.2ie.bf/documentation/")
    print("  Support:       https://help.2ie.bf/support/")
    print("  Index:         https://help.2ie.bf/")
    print()

def main():
    """Exécute la vérification complète"""
    
    result = check_files()
    
    if result == 0:
        check_file_content()
        display_urls()
        
        print()
        print("="*50)
        print("📞 COORDONNÉES SUPPORT")
        print("="*50)
        print()
        print("Email:    support@2ie.bf")
        print("Téléphone: +226 50 48 00 00 (Poste 2024)")
        print("Chat:     #support-notes-2ie")
        print()
    
    return result

if __name__ == "__main__":
    sys.exit(main())
