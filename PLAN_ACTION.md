# 📘 PLAN D'ACTION - UTILISATION DU SYSTÈME RESTAURÉ

## 🎯 Objectif
Mettre en place et tester complètement le système de gestion des notes Moodle restauré.

---

## ÉTAPE 1: Vérification (5 minutes)

### 1.1 Lancer la vérification complète du système
```bash
cd C:\Users\hp\projet_moodle_auto
python VERIFY_RESTORATION.py
```

**Résultats attendus:**
```
✅ DATABASE
✅ AUTH
✅ BULLETINS
✅ INDICATORS
✅ DASHBOARDS
✅ PIPELINE
```

### 1.2 Vérifier que Python est installé
```bash
python --version
pip --version
```

### 1.3 Vérifier les dépendances
```bash
pip list | find "streamlit"
pip list | find "pandas"
pip list | find "plotly"
```

Si des packages manquent:
```bash
pip install streamlit pandas plotly requests
```

---

## ÉTAPE 2: Démarrage du système (2 minutes)

### 2.1 Option A - Démarrage automatisé
```bash
python START_SYSTEM.py
```

### 2.2 Option B - Démarrage direct
```bash
streamlit run dashboard.py
```

**Page d'accueil devrait s'ouvrir à:** http://localhost:8501

### 2.3 Attendre le chargement
- Streamlit affiche un message: "You can now view your Streamlit app in your browser"
- Attendre ~2-3 secondes que la page se charge complètement

---

## ÉTAPE 3: Test Admin (5 minutes)

### 3.1 Connexion Admin
- **Username:** `admin`
- **Password:** `admin123`
- Cliquer: "🚀 Se connecter"

**Résultat attendu:** 
- ✅ Message "✅ Connexion réussie!"
- ✅ Confettis à l'écran
- ✅ Dashboard Admin s'affiche

### 3.2 Explorer Dashboard Admin
Vous devriez voir:
- 📊 **Indicateurs principaux** (moyenne classe, taux réussite, excellence)
- 📁 **Import CSV** - Section pour télécharger des fichiers
- 👥 **Gestion utilisateurs** - Voir/créer des utilisateurs
- 📄 **Générer bulletins** - Options export

### 3.3 Test de navigation
- Cliquer sur les différents onglets
- Vérifier qu'aucune erreur ne s'affiche
- Vérifier que les indicateurs affichent 0 (normal, pas de données yet)

---

## ÉTAPE 4: Import de données de test (10 minutes)

### 4.1 Obtenir un fichier CSV de test
Utilisez un fichier au format:
```
Étudiant,Matière,Note,Coefficient
Jean Dupont,Mathématiques,15,3
Jean Dupont,Français,14,2
Marie Martin,Mathématiques,18,3
Marie Martin,Français,16,2
```

Ou créer avec Python:
```python
import pandas as pd

data = {
    'Étudiant': ['Jean Dupont', 'Jean Dupont', 'Marie Martin', 'Marie Martin'],
    'Matière': ['Maths', 'Français', 'Maths', 'Français'],
    'Note': [15, 14, 18, 16],
    'Coefficient': [3, 2, 3, 2]
}

df = pd.DataFrame(data)
df.to_csv('test_data.csv', index=False)
```

### 4.2 Importer le fichier CSV
1. Rester sur Dashboard Admin
2. Section "📁 Cliquez ici pour sélectionner..."
3. Sélectionner votre CSV
4. Cliquer "🚀 Lancer l'Import Multi-Fichiers"

**Vous devriez voir:**
```
Statistiques d'import:
- Fichiers traités: 1
- Réussis: 1
- Notes importées: 4
- UEs: Maths, Français
```

### 4.3 Attendre la génération des données
- Barre de progression: "Génération des bulletins consolidés..."
- Puis: "Calcul des indicateurs de performance..."
- Puis: "✅ Import terminé !"

### 4.4 Vérifier l'affichage des données
Après le rerun automatique:
```
✅ IMPORT RÉUSSI !

📝 Notes Importées: 4
📋 Bulletins Générés: 2
📊 Moyenne Classe: 15.75/20
👥 Étudiants: 2
✅ Taux Réussite: 100.0%
🏆 Taux Excellence: 50.0%
```

---

## ÉTAPE 5: Tester les autres dashboards (5 minutes)

### 5.1 Créer un utilisateur Enseignant
1. Admin Dashboard → Section "Gestion utilisateurs"
2. Ajouter utilisateur:
   - Username: `enseignant1`
   - Nom: `Martin`
   - Prénom: `Sophie`
   - Mot de passe: `pass123`
   - Rôle: **Enseignant**
3. Cliquer "Ajouter"

### 5.2 Tester Dashboard Enseignant
1. Déconnecter (Ctrl+C ou recharger page)
2. Login: `enseignant1 / pass123`
3. Vérifier que vous voyez:
   - Liste des étudiants
   - Notes par UE
   - Statistiques classe
   - (Pas l'import CSV)

### 5.3 Créer un utilisateur Étudiant
1. Admin → Ajouter utilisateur:
   - Username: `jean.dupont`
   - Nom: `Dupont`
   - Prénom: `Jean`
   - Mot de passe: `pass123`
   - Rôle: **Étudiant**

### 5.4 Tester Dashboard Étudiant
1. Login: `jean.dupont / pass123`
2. Vérifier que vous voyez:
   - Profil personnel
   - Vos notes
   - Votre ranking
   - Conseils personnalisés
   - (Pas les données des autres)

---

## ÉTAPE 6: Tests additionnels (10 minutes)

### 6.1 Test d'erreur - Mauvais mot de passe
1. Page login
2. Username: `admin`
3. Password: `wrongpassword`
4. Vérifier: "❌ Identifiants incorrects"

### 6.2 Test d'erreur - Utilisateur inexistant
1. Username: `nonexistent`
2. Password: `test123`
3. Vérifier: "❌ Identifiants incorrects"

### 6.3 Test rechargement données
1. Admin
2. Importer un autre CSV
3. Vérifier que les nouvelles données s'ajoutent

### 6.4 Test génération PDF
1. Admin Dashboard
2. Section "Générer bulletins PDF"
3. Cliquer "Générer pour tous les étudiants"
4. Vérifier qu'un PDF est créé

---

## ÉTAPE 7: Vérification de la base de données (optionnel)

### 7.1 Accès direct à la BD
```python
import sqlite3
conn = sqlite3.connect('data/resultats.db')
cursor = conn.cursor()

# Voir les utilisateurs
cursor.execute("SELECT * FROM utilisateurs")
print(cursor.fetchall())

# Voir les notes importées
cursor.execute("SELECT COUNT(*) FROM notes_ue")
print(f"Nombre de notes: {cursor.fetchone()[0]}")

# Voir les bulletins
cursor.execute("SELECT * FROM bulletins_consolides")
print(cursor.fetchall())

conn.close()
```

---

## ✅ CHECKLIST DE VÉRIFICATION COMPLÈTE

- [ ] `python VERIFY_RESTORATION.py` passe tous les tests
- [ ] Démarrage du dashboard OK (http://localhost:8501)
- [ ] Admin login fonctionne (admin / admin123)
- [ ] Dashboard Admin affiche les indicateurs
- [ ] Import CSV réussit
- [ ] Les données s'affichent après import
- [ ] Créer utilisateur Enseignant OK
- [ ] Enseignant voit ses données uniquement
- [ ] Créer utilisateur Étudiant OK
- [ ] Étudiant voit ses notes uniquement
- [ ] Erreurs gérées correctement
- [ ] Pas de crash lors de la navigation

---

## 🚨 TROUBLESHOOTING

### Problème: Erreur "Address already in use"
**Solution:**
```bash
# Trouver le processus qui utilise le port 8501
netstat -ano | find "8501"

# Arrêter le processus
taskkill /PID <PID> /F

# Relancer
streamlit run dashboard.py
```

### Problème: "Module streamlit not found"
**Solution:**
```bash
pip install streamlit --upgrade
pip install -r requirements.txt
```

### Problème: Database locked
**Solution:**
- Fermer streamlit (Ctrl+C)
- Attendre 5 secondes
- Relancer: `streamlit run dashboard.py`

### Problème: "Aucune donnée trouvée"
**Solutions:**
- Vérifier que le CSV a été importé
- Attendre la génération des bulletins (barre de progression)
- Rafraîchir la page (Ctrl+R ou F5)
- Vérifier que le CSV a au moins 2 colonnes: étudiant, note

### Problème: Les comptes de test ne fonctionnent pas
**Solutions:**
- Vérifier: database/resultats.db existe
- Lancer: `python VERIFY_RESTORATION.py`
- Vérifier qu'admin peut se connecter
- Recréer l'admin s'il manque

---

## 📞 CONTACT & SUPPORT

Si vous avez des problèmes:

1. **Consultez d'abord:**
   - RESTORATION_GUIDE.md
   - ROOT_CAUSE_ANALYSIS.md

2. **Lancez les diagnostiques:**
   - python VERIFY_RESTORATION.py
   - python test_pipeline.py

3. **Vérifiez les logs:**
   - Streamlit affiche les erreurs en temps réel
   - Consultez `data/app.log` si créé

---

## 🎯 RÉSUMÉ

Après avoir suivi ce guide:
✅ Le système est completement restauré
✅ Tous les 3 dashboards fonctionnent
✅ L'import CSV fonctionne
✅ Les données s'affichent correctement
✅ Les calculs sont automatiques

**Vous pouvez maintenant utiliser le système en production!** 🚀

---

**Temps total estimé: ~45 minutes**

- Vérification: 5 min
- Démarrage: 2 min
- Test Admin: 5 min
- Import données: 10 min
- Test autres dashboards: 5 min
- Tests additionnels: 10 min
- Vérification BD: 3 min

**Fin estimée: ~40 minutes**
