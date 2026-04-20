# 📚 Guide Complet - Système de Gestion des Notes Moodle 5.0

## 🎯 Vue d'Ensemble

Ce système permet l'**extraction automatique des notes depuis Moodle 5.0**, le calcul de moyennes par étudiant et par cohorte, la génération de bulletins PDF et la visualisation via un tableau de bord interactif. **Optimisé pour Moodle 5.0+** avec support complet des plugins institutionnels.

### 🔑 Points Forts du Système
- ✅ **Compatible Moodle 5.0** - Version actuelle pour déploiement institutionnel
- ✅ **Extraction API directe** - Connexion temps réel avec votre Moodle
- ✅ **Multi-formats** - CSV, Excel, ou API selon vos besoins
- ✅ **Gestion des cohortes** - Filtrage automatique par promotion/groupe
- ✅ **Base de données centralisée** - SQLite avec support multi-utilisateurs
- ✅ **Mise à jour automatique** - Synchronisation programmable des notes
- ✅ **Bulletins PDF professionnels** - Génération en lot avec personnalisation
- ✅ **Tableaux de bord interactifs** - Vue Admin, Enseignant, Étudiant
- ✅ **Gestion des utilisateurs** - Authentification sécurisée avec rôles

---

## ✨ Fonctionnalités Principales

### 1. 🌐 Extraction des Notes via API Moodle

#### Formats Supportés
- **API Directe** : Connexion temps réel à Moodle 5.0 via Web Services
- **CSV** : Import de fichiers CSV (UTF-8 avec BOM pour Excel)
- **Excel** : Import de fichiers .xlsx et .xls avec multi-feuilles

#### Caractéristiques de l'API
- ✅ Compatible Moodle 5.0+ (testé jusqu'à 5.5)
- ✅ Extraction par cours/Unité d'Enseignement (UE)
- ✅ Filtrage par cohorte(s)
- ✅ Récupération automatique des coefficients/pondérations
- ✅ Support multi-cohortes et multi-UE
- ✅ Mise à jour automatique programmable
- ✅ Gestion des permissions et rôles Moodle
- ✅ Normalisation automatique sur /20

### 2. 📊 Calcul des Moyennes et Indicateurs

#### Par Étudiant
- Moyenne générale pondérée par coefficient
- Moyenne simple (sans coefficients)
- Statut (Admis/Ajourné avec seuil configurable)
- Mention (Très Bien ≥16, Bien ≥14, Assez Bien ≥12, Passable ≥10, Échec <10)
- Rang dans la cohorte/classe
- Position relative (pourcentile)

#### Par Unité d'Enseignement (UE)
- Moyenne de classe
- Médiane et quartiles
- Taux de réussite (≥10/20)
- Taux d'excellence (≥16/20)
- Nombre d'étudiants en difficulté (<10)
- Distribution des notes (histogramme)
- Écart-type et variance
- Min/Max

#### Par Cohorte
- Statistiques globales comparatives
- Comparaison inter-cohortes
- Taux d'excellence par cohorte
- Taux d'échec par cohorte
- Effectifs et répartition

### 3. 🗄️ Base de Données Centralisée

#### Structure
```
- utilisateurs (admin, enseignants, étudiants)
- etudiants (données étudiants + liaison utilisateur)
- matieres (UE avec coefficients)
- notes (notes individuelles)
- resultats (moyennes consolidées)
- indicateurs (statistiques globales)
- imports (historique des imports)
- logs_connexion (traçabilité)
```

#### Avantages
- ✅ Consolidation des données multi-UE
- ✅ Historique complet
- ✅ Traçabilité des modifications
- ✅ Performances optimales (SQLite)

### 4. 🔄 Système de Mise à Jour Automatique

#### Configuration
1. Définir l'URL Moodle et le token
2. Sélectionner les cours/UE à synchroniser
3. Choisir la fréquence (30 min à 24h)
4. Activer la synchronisation automatique

#### Fonctionnalités
- ✅ Mise à jour programmée
- ✅ Détection automatique des nouvelles notes
- ✅ Calcul automatique des moyennes
- ✅ Historique des mises à jour
- ✅ Export des logs en CSV

### 5. 📄 Génération de Bulletins PDF

#### Modèles Disponibles
- **Bulletin Individuel** : Pour un étudiant
- **Bulletin Global** : Pour tous les étudiants
- **Format Personnalisable** : En-tête, logo, couleurs

#### Contenu
- Informations personnelles
- Notes détaillées par UE
- Moyennes avec coefficients
- Graphiques de performance
- Position dans la cohorte
- Observations et conseils

#### Options d'Export
- PDF individuel
- PDF batch (tous les étudiants)
- Téléchargement direct depuis l'interface

### 6. 🎨 Tableau de Bord Interactif

#### Interface Administrateur
- Vue d'ensemble complète
- Statistiques globales
- Gestion des utilisateurs
- Configuration API Moodle
- Mise à jour automatique
- Export multi-formats
- Génération de bulletins

#### Interface Enseignant
- Vue sur ses cours/UE
- Statistiques de classe
- Identification des étudiants en difficulté
- Export des résultats
- Bulletins de ses étudiants

#### Interface Étudiant
- Vue personnalisée
- Ses notes détaillées
- Comparaison avec la moyenne
- Graphiques de performance
- Points forts / axes d'amélioration
- Téléchargement de son bulletin

---

## 🚀 Installation et Configuration

### 1. Prérequis
```bash
Python 3.8 ou supérieur
Moodle 5.0 avec Web Services activés
```

### 2. Installation des Dépendances
```bash
pip install -r requirements.txt
```

### 3. Configuration Moodle 5.0

#### Étape 1 : Activer les Web Services
1. Administration → **Fonctions avancées**
2. Cocher **"Activer les web services"**
3. Enregistrer

#### Étape 2 : Activer le Protocole REST
1. Administration → **Plugins** → **Web services** → **Gérer les protocoles**
2. Activer **"REST protocol"**

#### Étape 3 : Créer un Service Externe
1. Administration → **Web services** → **Services externes** → **Ajouter**
2. Nom : "Extraction Notes"
3. Ajouter les fonctions suivantes :
   - `core_webservice_get_site_info`
   - `core_course_get_courses`
   - `core_enrol_get_enrolled_users`
   - `gradereport_user_get_grade_items` (Moodle 5.0)
   - `core_grades_get_grades`
   - `core_cohort_get_cohorts`
   - `core_cohort_get_cohort_members`

#### Étape 4 : Générer un Token
1. Administration → **Web services** → **Gérer les jetons**
2. **Créer un jeton** pour votre utilisateur
3. Sélectionner le service "Extraction Notes"
4. **Copier le token généré** (à conserver précieusement)

### 4. Configuration de l'Application

#### Mode Développement (Fichiers CSV/Excel)
```bash
python src/main.py
# ou
.\run_streamlit.bat
```

#### Mode Production (Base de Données)
```bash
python src/init_production_data.py  # Initialisation
.\DEMARRAGE_PRODUCTION.bat         # Lancement
```

---

## 📖 Guide d'Utilisation

### Pour l'Administrateur

#### 1. Connexion
- **Username:** `admin`
- **Password:** `admin123` (à changer en production)

#### 2. Configuration API Moodle
1. Aller dans **⚙️ Configuration** (sidebar)
2. Saisir l'**URL Moodle** : `https://votre-moodle.com`
3. Saisir le **Token d'authentification**
4. *(Optionnel)* Saisir les **IDs des cours/UE** : `123, 456, 789`
5. *(Optionnel)* Filtrer par **cohorte** : `L3-INFO-2024`
6. Cliquer sur **🧪 Tester Connexion**
7. Si OK, cliquer sur **🔄 Extraire et Importer**

#### 3. Gestion des Utilisateurs
1. Aller dans **👥 Gestion des Utilisateurs**
2. **Ajouter un utilisateur** :
   - Nom d'utilisateur (unique)
   - Nom et prénom
   - Email
   - **Rôle** (Administrateur/Enseignant/Étudiant)
   - Mot de passe
3. **Supprimer un utilisateur** (avec confirmation)

#### 4. Mise à Jour Automatique
1. Aller dans **🔄 Mise à Jour Automatique**
2. Configurer les paramètres Moodle
3. Choisir la **fréquence** (ex: toutes les heures)
4. **Activer** la mise à jour automatique
5. Sauvegarder

#### 5. Export des Données
- **CSV (UTF-8)** : Compatible Excel
- **Excel avec statistiques** : Plusieurs feuilles
- **Bulletins PDF** : Génération batch

### Pour l'Enseignant

#### 1. Connexion
- **Username:** Fourni par l'admin
- **Password:** Fourni par l'admin

#### 2. Visualisation
- Vue d'ensemble de ses cours/UE
- Statistiques de performance
- Liste de tous ses étudiants

#### 3. Identification des Étudiants en Difficulté
- Section **⚠ Étudiants Nécessitant une Attention**
- Filtres par statut et recherche
- Export des résultats

### Pour l'Étudiant

#### 1. Connexion
- **Username:** Fourni par l'admin
- **Password:** Fourni par l'admin

#### 2. Consultation
- **Ses notes** par UE
- **Sa moyenne** générale
- **Son classement** dans la cohorte
- **Comparaison** avec la moyenne de classe

#### 3. Analyse Personnalisée
- **Points forts** : UE au-dessus de la moyenne
- **Axes d'amélioration** : UE en dessous de la moyenne
- **Conseils personnalisés** selon la performance

#### 4. Bulletin
- Téléchargement de son bulletin PDF
- Graphiques de performance
- Détail par UE

---

## 🔧 Configuration Avancée

### Gestion des Coefficients par UE

#### Méthode 1 : Depuis Moodle
Les coefficients sont automatiquement récupérés depuis Moodle si configurés dans les paramètres de notation du cours.

#### Méthode 2 : Manuellement
```python
# Dans compute.py
coefficients = {
    'Mathématiques': 3.0,
    'Physique': 2.5,
    'Informatique': 2.0,
    'Anglais': 1.5
}
```

### Personnalisation des Bulletins

#### Modifier l'En-tête
```python
# Dans report.py
def generate_bulletin(...):
    # Modifier le logo
    logo_path = "path/to/logo.png"
    
    # Modifier les couleurs
    color_primary = colors.HexColor("#1E40AF")
    color_secondary = colors.HexColor("#3B82F6")
```

### Adaptation des Mentions

```python
# Dans compute.py
def calculate_mention(moyenne):
    if moyenne >= 16:
        return "Très Bien"
    elif moyenne >= 14:
        return "Bien"
    elif moyenne >= 12:
        return "Assez Bien"
    elif moyenne >= 10:
        return "Passable"
    else:
        return "Échec"
```

---

## 🔒 Sécurité

### Bonnes Pratiques

1. **Mots de passe** :
   - Changer les mots de passe par défaut
   - Utiliser des mots de passe forts
   - Minimum 8 caractères

2. **Token Moodle** :
   - Ne jamais partager le token
   - Restreindre les fonctions API au minimum nécessaire
   - Régénérer périodiquement

3. **Base de données** :
   - Sauvegardes régulières
   - Restriction d'accès aux fichiers
   - Logs d'accès activés

4. **Déploiement** :
   - Utiliser HTTPS en production
   - Configurer un pare-feu
   - Limiter les accès réseau

---

## 📊 Formats d'Export

### CSV
- Encodage : UTF-8 avec BOM
- Compatible : Excel, Google Sheets
- Séparateur : Virgule

### Excel
- Format : .xlsx (Office 2007+)
- Feuilles multiples :
  - Notes détaillées
  - Statistiques par UE
  - Statistiques par cohorte

### PDF
- Format : A4
- Police : Helvetica
- Compression activée

---

## 🐛 Dépannage

### Problème : Connexion API échoue

**Solutions** :
1. Vérifier l'URL Moodle (sans `/` à la fin)
2. Vérifier le token (copier-coller complet)
3. Vérifier que les Web Services sont activés
4. Vérifier les fonctions autorisées dans le service

### Problème : Aucune note extraite

**Solutions** :
1. Vérifier que les cours ont des notes saisies
2. Vérifier les IDs de cours
3. Vérifier les permissions utilisateur Moodle
4. Consulter les logs Moodle

### Problème : Rôle utilisateur incorrect

**Solutions** :
1. En mode production, vérifier la base de données SQLite
2. Supprimer et recréer l'utilisateur
3. Rafraîchir la page après création

### Problème : Bulletin PDF vide

**Solutions** :
1. Vérifier que l'étudiant a des notes
2. Vérifier le nom exact de l'étudiant
3. Consulter les logs d'erreur

---

## 📞 Support et Contact

### Documentation
- **README.md** : Guide principal
- **GUIDE_API.md** : API Moodle en détail
- **MODE_PRODUCTION.md** : Guide de déploiement

### Fichiers de Diagnostic
```bash
.\DIAGNOSTIC_PRODUCTION.bat  # Génère un rapport complet
```

### Logs
- Application : Console Streamlit
- Base de données : `data/resultats.db.log`
- Mises à jour : `data/update_log.csv`

---

## 🎓 Cas d'Usage

### Université / École Supérieure
- Gestion multi-cohortes (L1, L2, L3, M1, M2)
- Extraction par semestre
- Bulletins officiels
- Statistiques par département

### Centre de Formation
- Suivi individuel des apprenants
- Évaluations continues
- Rapports de progression
- Certificats de formation

### Lycée / Collège
- Bulletins trimestriels
- Notes par matière
- Conseils de classe
- Statistiques par classe

---

## 🔮 Fonctionnalités Futures

- [ ] Graphiques interactifs avancés
- [ ] Export Word pour les bulletins
- [ ] API REST pour intégrations externes
- [ ] Module de prédiction de performances
- [ ] Application mobile (consultation)
- [ ] Multi-langue (FR, EN, ES)
- [ ] Notifications par email
- [ ] Intégration avec d'autres LMS (Canvas, Blackboard)

---

## 📜 Licence

Ce projet est destiné à un usage éducatif et institutionnel.

---

## 👨‍💻 Auteur

Système développé pour automatiser la gestion des notes académiques avec Moodle 5.0.

**Version** : 2.0  
**Date** : Janvier 2025  
**Compatible** : Moodle 5.0, Python 3.8+

---

## 🙏 Remerciements

- Communauté Moodle pour la documentation API
- Bibliothèques open-source utilisées
- Équipes pédagogiques pour les retours

---

**🎯 Objectif** : Simplifier la gestion des notes et améliorer le suivi pédagogique !
