# -*- coding: utf-8 -*-
"""Vérifie que toutes les sections nécessaires sont présentes dans dashboard.py"""

def verify_dashboard_sections():
    with open('dashboard.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    print("=" * 70)
    print("VÉRIFICATION DES SECTIONS DU DASHBOARD")
    print("=" * 70)
    print()
    
    # Sections du dashboard Admin
    print("📊 DASHBOARD ADMIN:")
    admin_sections = [
        "Indicateurs Clés",
        "Statistiques Détaillées",
        "Distribution des Moyennes",
        "Répartition des Mentions",
        "Résultats Détaillés",
        "Génération des Bulletins PDF",
        "Export des Résultats"
    ]
    
    for section in admin_sections:
        if section in content:
            print(f"  ✅ {section}")
        else:
            print(f"  ❌ MANQUANT: {section}")
    
    print()
    print("👨‍🏫 DASHBOARD ENSEIGNANT:")
    teacher_sections = [
        "Statistiques Complémentaires",
        "Distribution des Notes",
        "Progression par Mention",
        "Liste des Étudiants",
        "Étudiants Nécessitant une Attention",
        "Export des Résultats"
    ]
    
    for section in teacher_sections:
        if section in content:
            print(f"  ✅ {section}")
        else:
            print(f"  ❌ MANQUANT: {section}")
    
    print()
    print("🎓 DASHBOARD ÉTUDIANT:")
    student_sections = [
        "Mon Profil",
        "Ma Performance vs Classe",
        "Mes Notes par Matière",
        "Analyse de Mes Performances",
        "Mon Bulletin"
    ]
    
    for section in student_sections:
        if section in content:
            print(f"  ✅ {section}")
        else:
            print(f"  ❌ MANQUANT: {section}")
    
    print()
    print("=" * 70)
    print("✅ VÉRIFICATION TERMINÉE")
    print("=" * 70)

if __name__ == "__main__":
    verify_dashboard_sections()
