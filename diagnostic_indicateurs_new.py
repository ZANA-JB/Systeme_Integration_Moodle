# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, 'src')

from database import ResultsDatabase
import sqlite3

def print_section(title):
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def check_database():
    try:
        db = ResultsDatabase("data/resultats.db")
        conn = db.get_connection()
        cursor = conn.cursor()
        
        print_section("DIAGNOSTIC DE LA BASE DE DONNEES")
        
        # 1. Verifier les notes
        cursor.execute("SELECT COUNT(*) FROM notes_ue")
        nb_notes = cursor.fetchone()[0]
        print(f"\n[1] Notes dans notes_ue: {nb_notes}")
        
        if nb_notes > 0:
            cursor.execute("SELECT COUNT(DISTINCT etudiant_id) FROM notes_ue")
            nb_etudiants = cursor.fetchone()[0]
            print(f"    -> {nb_etudiants} etudiants differents")
            
            cursor.execute("SELECT COUNT(DISTINCT ue_id) FROM notes_ue")
            nb_ues = cursor.fetchone()[0]
            print(f"    -> {nb_ues} UE differentes")
            
            cursor.execute("SELECT AVG(note) FROM notes_ue WHERE note IS NOT NULL")
            moy_notes = cursor.fetchone()[0]
            print(f"    -> Moyenne des notes: {moy_notes:.2f}/20")
        else:
            print("    [X] PROBLEME: Aucune note en base !")
            print("    [!] Solution: Importer les fichiers CSV via le dashboard")
            conn.close()
            return False
        
        # 2. Verifier les bulletins
        print(f"\n[2] Bulletins consolides:")
        cursor.execute("SELECT COUNT(*) FROM bulletins_consolides")
        nb_bulletins = cursor.fetchone()[0]
        print(f"    -> Total: {nb_bulletins}")
        
        cursor.execute("SELECT COUNT(*) FROM bulletins_consolides WHERE moyenne_generale IS NOT NULL")
        nb_avec_moy = cursor.fetchone()[0]
        print(f"    -> Avec moyenne: {nb_avec_moy}")
        
        cursor.execute("SELECT COUNT(*) FROM bulletins_consolides WHERE moyenne_generale > 0")
        nb_valides = cursor.fetchone()[0]
        print(f"    -> Valides (>0): {nb_valides}")
        
        if nb_valides == 0 and nb_notes > 0:
            print("    [X] PROBLEME: Notes presentes mais bulletins vides !")
            print("    [!] Solution: Executer CORRIGER_INDICATEURS.bat")
            conn.close()
            return False
        elif nb_valides > 0:
            print("    [OK] Les bulletins sont OK")
            
            # Afficher un exemple
            cursor.execute("""
                SELECT e.nom, b.moyenne_generale, b.mention
                FROM bulletins_consolides b
                JOIN etudiants e ON b.etudiant_id = e.id
                WHERE b.moyenne_generale > 0
                LIMIT 1
            """)
            exemple = cursor.fetchone()
            if exemple:
                print(f"    Exemple: {exemple[0]} -> {exemple[1]:.2f}/20 ({exemple[2]})")
        
        # 3. Tester le calcul des indicateurs
        print(f"\n[3] Test du calcul des indicateurs:")
        try:
            indicators = db.calculer_indicateurs_performance()
            
            if indicators and indicators.get('nombre_etudiants', 0) > 0:
                print(f"    [OK] Calcul reussi !")
                print(f"    -> Etudiants: {indicators['nombre_etudiants']}")
                print(f"    -> Moyenne: {indicators['moyenne_classe']:.2f}/20")
                print(f"    -> Taux reussite: {indicators['taux_reussite']:.1f}%")
                print(f"    -> Taux excellence: {indicators['taux_excellence']:.1f}%")
                conn.close()
                return True
            else:
                print(f"    [X] PROBLEME: Calcul echoue ou vide")
                print(f"    [!] Resultat: {indicators}")
                print(f"    [!] Solution: Executer CORRIGER_INDICATEURS.bat")
                conn.close()
                return False
        except Exception as e:
            print(f"    [X] ERREUR lors du calcul: {str(e)}")
            print(f"    [!] Solution: Executer CORRIGER_INDICATEURS.bat")
            conn.close()
            return False
        
    except Exception as e:
        print(f"\n[X] ERREUR: {str(e)}")
        return False

def main():
    print("=" * 70)
    print(" " * 20 + "DIAGNOSTIC DES INDICATEURS")
    print("=" * 70)
    
    success = check_database()
    
    print_section("RESUME")
    
    if success:
        print("\n[OK] TOUT FONCTIONNE CORRECTEMENT !")
        print("\n[!] Vous pouvez lancer le dashboard :")
        print("   -> run_streamlit.bat")
        print("   -> Les indicateurs devraient s'afficher correctement")
    else:
        print("\n[X] DES PROBLEMES ONT ETE DETECTES")
        print("\n[!] Pour corriger :")
        print("   1. Si aucune note en base:")
        print("      -> Lancer le dashboard (run_streamlit.bat)")
        print("      -> Se connecter en admin")
        print("      -> Importer les fichiers CSV")
        print("\n   2. Si notes presentes mais bulletins vides:")
        print("      -> Executer: CORRIGER_INDICATEURS.bat")
        print("\n   3. Si le probleme persiste:")
        print("      -> Lire: CORRECTION_INDICATEURS.md")
    
    print("\n" + "="*70 + "\n")

if __name__ == "__main__":
    main()
