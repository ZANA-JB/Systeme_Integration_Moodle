"""
Point d'entrée principal pour lancer l'application Streamlit
Permet de démarrer avec: py -m streamlit run main.py

Flux : main.py -> src/main.py (authentification) -> dashboard.py (dashboards)
"""
import sys
from pathlib import Path

# Ajouter le dossier src au path
src_dir = Path(__file__).parent / 'src'
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

# Importer et exécuter le système d'authentification de src/main.py
from main import main

if __name__ == "__main__":
    main()
