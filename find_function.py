# -*- coding: utf-8 -*-
with open("src/database.py", "r", encoding="utf-8") as f:
    content = f.read()

start = content.find("def calculer_indicateurs_performance")
if start > 0:
    # Trouver la fin (prochaine fonction ou fin de fichier)
    end = content.find("\n    def ", start + 10)
    if end < 0:
        end = content.find("\ndef ", start + 10)
    if end < 0:
        end = len(content)
    
    function_code = content[start:min(start+3000, end)]
    print(function_code)
else:
    print("Function not found!")
