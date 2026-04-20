# 📚 Documentation Complète - Système de Gestion des Notes 2IE

**Version:** 1.0  
**Dernière mise à jour:** 11/02/2026  
**URL de cette documentation:** https://help.2ie.bf/notes-moodle

---

## Table des Matières

1. [Vue d'Ensemble](#vue-densemble)
2. [Guide de Démarrage Rapide](#guide-de-démarrage-rapide)
3. [Connexion et Authentification](#connexion-et-authentification)
4. [Guide Administrateur](#guide-administrateur)
5. [Guide Enseignant](#guide-enseignant)
6. [Guide Étudiant](#guide-étudiant)
7. [Synchronisation Moodle](#synchronisation-moodle)
8. [Gestion des Données](#gestion-des-données)
9. [Bulletins et Exports](#bulletins-et-exports)
10. [Troubleshooting](#troubleshooting)
11. [Contact et Support](#contact-et-support)

---

## Vue d'Ensemble

### Qu'est-ce que ce système?

Le **Système de Gestion des Notes 2IE** est une plateforme web intégrée permettant:
- ✅ L'importation automatique des notes depuis Moodle 5.0
- ✅ Le calcul des moyennes et statistiques
- ✅ La génération de bulletins PDF professionnels
- ✅ L'accès sécurisé aux données selon le rôle
- ✅ L'export de données en multiples formats

### Caractéristiques Principales

| Fonctionnalité | Détails |
|---|---|
| **Intégration Moodle** | API directe avec Moodle 5.0+ |
| **Import Données** | CSV, Excel, ou API en temps réel |
| **Calcul Automatique** | Moyennes pondérées, mentions, statistiques |
| **Bulletins** | Génération PDF professionnelle avec logo 2IE |
| **Dashboards** | Vues personnalisées par rôle |
| **Exports** | CSV, Excel, PDF, statistiques |
| **Sécurité** | Authentification par rôle, hash des mots de passe |
| **Scalabilité** | Base de données centralisée SQLite |

### Architecture Générale

```
┌─────────────────────────────────────────────────┐
│         NAVIGATEUR WEB (Interface)              │
├─────────────────────────────────────────────────┤
│    Streamlit (Frontend + Backend Léger)         │
├─────────────────────────────────────────────────┤
│    Services Python (Authentification, Calculs)  │
├─────────────────────────────────────────────────┤
│    Base de Données SQLite (Stockage)            │
├─────────────────────────────────────────────────┤
│    API Moodle (Synchronisation)                 │
└─────────────────────────────────────────────────┘
```

---

## Guide de Démarrage Rapide

### 1. Lancer l'Application

```bash
py -m streamlit run main.py
```

L'application s'ouvrira automatiquement dans votre navigateur à:
```
http://localhost:8501
```

### 2. Se Connecter

- **URL:** http://localhost:8501
- **Utiliser vos identifiants** fournis par l'administrateur
- **Après connexion:** Le dashboard s'affiche selon votre rôle

### 3. Pour l'Admin - Premier Import

1. Allez sur la page d'accueil
2. Sélectionnez vos fichiers CSV/Excel
3. Cliquez sur "Lancer l'Import Multi-Fichiers"
4. Attendez la fin du traitement
5. Le dashboard s'affiche automatiquement avec les données

### 4. Pour l'Enseignant/Étudiant

1. Connectez-vous avec vos identifiants
2. Consultez votre dashboard personnalisé
3. Téléchargez vos données si nécessaire

---

## Connexion et Authentification

### Page de Connexion

La page d'accueil affiche:
- Formulaire de connexion
- Comptes de démonstration (en développement)
- Section d'aide avec support technique

### Identifiants

Vous recevrez un email contenant:
- Nom d'utilisateur (unique)
- Mot de passe temporaire
- Lien pour changer de mot de passe

### Réinitialisation de Mot de Passe

**Processus:**
1. Cliquez sur "Mot de passe oublié?"
2. Entrez votre nom d'utilisateur
3. Recevez un lien par email (délai: 5 min)
4. Cliquez sur le lien
5. Créez un nouveau mot de passe
6. Reconnectez-vous

**Règles de sécurité:**
- Minimum 8 caractères
- Contenir: majuscules, minuscules, chiffres
- Unique (ne pas réutiliser d'anciens)
- À changer tous les 3 mois

### Sécurité de Connexion

- Les mots de passe sont **hashés** avec SHA-256
- Jamais stockés en clair
- Tentatives échouées sont **loggées**
- Sessions expirées après **24 heures d'inactivité**
- Connexions authentifiées par rôle

---

## Guide Administrateur

### Accès Admin

**Identifier votre rôle:**
```
Si vous avez accès à:
✓ Import de fichiers
✓ Gestion des utilisateurs
✓ Configuration système
→ Vous êtes administrateur
```

### Dashboard Administrateur

#### 1. Indicateurs Clés
```
📊 Statistiques globales:
- Nombre d'étudiants
- Moyenne de classe
- Taux de réussite (%)
- Taux d'excellence (%)
- Taux d'échec (%)
```

#### 2. Statistiques Détaillées
```
📈 Analyses statistiques:
- Note maximale/minimale
- Médiane et quartiles
- Écart-type
- Distribution des notes
```

#### 3. Visualisations
```
📊 Graphiques:
- Histogramme de distribution
- Pie chart des mentions
- Performance par matière
- Distribution par classe
```

#### 4. Gestion des Utilisateurs
```
👥 Ajouter/modifier/supprimer:
- Administrateurs
- Enseignants
- Étudiants
- Assigner les rôles
```

### Import de Données

#### Format Recommandé (CSV)

```csv
Nom,Matière,Note,Coefficient
Jean Dupont,Mathématiques,18,2
Jean Dupont,Physique,15,1.5
Marie Martin,Mathématiques,16,2
Marie Martin,Physique,17,1.5
```

**Format Excel:** Même structure avec colonnes

#### Étapes d'Import

1. **Cliquez sur "Import Multi-Fichiers"**
2. **Sélectionnez vos fichiers**
   - Formats acceptés: .csv, .xlsx, .xls
   - Encodage: UTF-8 (recommandé)
3. **Remplissez "Cohorte" (optionnel)**
   - Exemple: "L3-INFO-2025"
4. **Cliquez sur "Lancer l'Import"**
5. **Attendez la fin du traitement**
   - Vous verrez les statistiques importées
   - Les bulletins sont générés automatiquement

#### Gestion des Doublons

Le système détecte automatiquement:
```
✓ Doublons identiques → Ignore (pas d'action)
✓ Doublons partiels → Fusionne (mêmes notes)
✓ Données mises à jour → Remplace (nouvelles notes)
```

### Génération de Bulletins

#### Processus Automatique

1. **À chaque import:** Les bulletins sont générés automatiquement
2. **Stockage:** Dossier `output/bulletins/`
3. **Format:** PDF avec logo 2IE
4. **Contenu:**
   - Informations étudiant
   - Détail des notes par matière
   - Moyennes et mentions
   - Signature électronique

#### Téléchargement des Bulletins

```
Dashboard Admin → Section "Résultats"
              ↓
Sélectionnez l'étudiant
              ↓
Téléchargez le bulletin PDF
```

#### Modèle de Bulletin

```
┌─────────────────────────────────────┐
│   [LOGO 2IE]  BULLETIN DE NOTES 2IE │
└─────────────────────────────────────┘

INFORMATIONS ÉTUDIANT:
Nom: Jean Dupont
Date: 11/02/2026
Rang: 3ème

DÉTAIL PAR MATIÈRE:
Matière          Note    Coefficient
Mathématiques    18/20   2.0
Physique         15/20   1.5
Informatique     16/20   1.0

RÉSUMÉ:
Moyenne générale: 16.5/20
Mention: Très Bien
Statut: Admis
```

### Exports

#### Options d'Export

**1. Export CSV**
```
Contient: Toutes les données brutes
Format: Compatible Excel
Usage: Statistiques personnalisées
```

**2. Export Excel**
```
Contient: Données formatées + graphiques
Format: .xlsx avec plusieurs feuilles
Usage: Analyses détaillées
```

**3. Export Statistiques**
```
Contient: Résumés agrégés
Format: PDF
Usage: Rapports administratifs
```

### Synchronisation Moodle

#### Configuration API

1. **Allez dans:** Barre latérale → API Moodle
2. **Remplissez:**
   - URL Moodle: `https://your-moodle.com`
   - Token API: (obtenu dans Moodle)
   - Sélectionnez les cours
3. **Testez:** Bouton "Tester la connexion"
4. **Activez:** La synchronisation automatique

#### Fréquence de Sync

- **Défaut:** Quotidienne à 2h00 du matin
- **Configurable:** 30 min à 24h d'intervalle
- **Manuel:** Cliquez "Rafraîchir maintenant"

### Configuration du Système

#### Paramètres Admin

```
Seuil de réussite: 10/20 (configurable)
Seuil d'excellence: 16/20 (configurable)
Année académique: 2024-2025
Langue: Français / Anglais
```

---

## Guide Enseignant

### Accès Enseignant

**Identifier votre rôle:**
```
Si vous avez accès à:
✓ Vue des étudiants de votre classe
✓ Consultation des notes
✓ Génération de bulletins
→ Vous êtes enseignant
```

### Dashboard Enseignant

#### 1. Vue de Classe
```
Liste complète des étudiants avec:
- Noms
- Moyennes générales
- Mentions
- Statut (Admis/Ajourné)
```

#### 2. Statistiques de la Classe
```
📈 Statistiques:
- Moyenne de la classe
- Meilleur/pire étudiant
- Distribution des notes
- Taux de réussite
- Étudiants en difficulté
```

#### 3. Performance par Matière
```
📚 Pour chaque matière:
- Moyenne de la classe
- Médiane
- Notes min/max
- Distribution
- % de réussite
```

### Consultation des Résultats

#### Recherche d'Étudiant

```
1. Utilisez la barre de recherche
2. Tapez: Nom complet ou partiellement
3. Sélectionnez dans la liste
4. Voir le détail des notes
```

#### Détail des Notes

```
Pour chaque étudiant:
┌──────────────────────────────────┐
│ Nom: Jean Dupont                 │
│ Moyenne générale: 16.5/20        │
│ Mention: Très Bien               │
│ Rang: 3ème sur 50                │
├──────────────────────────────────┤
│ NOTES PAR MATIÈRE:               │
│ Mathématiques:     18/20 (×2)    │
│ Physique:          15/20 (×1.5)  │
│ Informatique:      16/20 (×1)    │
└──────────────────────────────────┘
```

### Génération de Bulletins

#### Pour Un Étudiant

1. **Sélectionnez l'étudiant**
2. **Cliquez "Télécharger Bulletin PDF"**
3. **Reçu en moins de 10 secondes**

#### En Lot

1. **Section "Génération Bulletins"**
2. **Sélectionnez la classe** (optionnel)
3. **Cliquez "Générer tous les bulletins"**
4. **Téléchargez le fichier ZIP**

### Identification des Étudiants en Difficulté

Le système identifie automatiquement:
```
⚠️ ALERTE ROUGE: Moyenne < 10/20
   → Aucune mention
   → Statut "Ajourné"

⚠️ ALERTE ORANGE: Moyenne 10-12/20
   → Mention "Passable"
   → Risque d'échec en session 2
```

### Communications

#### Contact Admin

Pour toute question ou problème:
- **Email:** support@2ie.bf
- **Téléphone:** +226 50 48 00 00 (Poste 2024)
- **Chat:** #support-notes-2ie

---

## Guide Étudiant

### Accès Étudiant

**Identifier votre rôle:**
```
Si vous avez accès à:
✓ Vos notes personnelles uniquement
✓ Votre bulletin PDF
✓ Vos statistiques
→ Vous êtes étudiant
```

### Dashboard Étudiant

#### 1. Mon Profil
```
Affiche:
- Votre nom complet
- Votre classe/promotion
- Année académique
- Date de dernière mise à jour
```

#### 2. Ma Performance
```
📊 Mes résultats:
- Moyenne générale: XX.X/20
- Mention: (Très Bien/Bien/etc.)
- Statut: Admis/Ajourné
- Rang dans la classe
```

#### 3. Comparaison Classe
```
Comparaison avec la moyenne:
- Votre moyenne: 16.5/20
- Moyenne classe: 13.2/20
- Différence: +3.3/20
- Position: Top 10% 🎯
```

#### 4. Mes Notes par Matière
```
Tableau détaillé:
Matière              Note    Coef   Position
Mathématiques        18/20   2      Très Bien
Physique             15/20   1.5    Bien
Informatique         16/20   1      Très Bien
Français             14/20   1      Bien
```

#### 5. Mon Bulletin PDF
```
Télécharger votre bulletin officiel:
- Format: PDF professionnel
- Contient: Logo 2IE
- Signature: Électronique
- Utilisation: Dossiers administratifs
```

#### 6. Conseils Personnalisés
```
Selon vos résultats:

Si moyenne ≥ 16: 🎓 Excellent travail!
  → Continuez ainsi
  → Envisagez des challenges supplémentaires

Si moyenne 10-16: 👍 Bon travail
  → Identifiez les matières à renforcer
  → Consultez votre enseignant pour aide

Si moyenne < 10: ⚠️ Résultats insuffisants
  → Rendez-vous immédiat avec enseignant
  → Plan d'action de rattrapage
  → Support pédagogique disponible
```

### Consultation des Notes

#### Recherche
```
Accès directe à:
1. Moyenne générale (page d'accueil)
2. Détail par matière (tableau)
3. Votre bulletin (téléchargement)
```

#### Interprétation des Mentions

| Mention | Intervalle | Signification |
|---------|-----------|---------------|
| 🏆 Très Bien | 16-20 | Excellent |
| ✨ Bien | 14-15,99 | Très bon |
| ⭐ Assez Bien | 12-13,99 | Bon |
| 👍 Passable | 10-11,99 | Satisfaisant |
| ⚠️ Échec | 0-9,99 | Insuffisant |

### Téléchargement des Documents

#### Bulletin PDF

```
1. Allez à "Mon Bulletin"
2. Cliquez "Télécharger PDF"
3. Fichier reçu en 5-10 secondes
4. Format: bulletin_[nom].pdf
```

#### Utilisation du Bulletin

- **Pour :** Dossiers administratifs, candidatures
- **Validité:** Toute l'année académique
- **Signature:** Approuvée numériquement

### Questions Fréquentes Étudiants

**Q1: Quand mes notes sont-elles mises à jour?**
- À chaque import par l'administrateur
- Automatiquement chaque jour à 2h00

**Q2: Mes notes sont différentes de Moodle?**
- Les notes peuvent être normalisées sur /20
- Les coefficients sont appliqués
- Les arrondis peuvent varier

**Q3: Comment contacter mon enseignant?**
- Via Moodle
- Via email (trouvé dans le système)
- Lors des heures de bureau

**Q4: Puis-je télécharger mes données?**
- Bulletin: Oui (PDF)
- Données brutes: Non (confidentialité)

---

## Synchronisation Moodle

### Configuration Initiale

#### Obtenir le Token API

1. **Connectez-vous à Moodle (Admin)**
2. **Allez à:** Administration → Utilisateurs → Comptes
3. **Créer une clé d'accès Web Service:**
   - Allez à "Web service access keys"
   - Générateur une nouvelle clé
   - Copier la clé

#### Configuration dans le Système

1. **Page "API Moodle"**
2. **Entrez:**
   - URL Moodle: `https://moodle.2ie.bf`
   - Token: (la clé copiée)
   - Cours à synchroniser: (select multiple)
3. **Testez la connexion**
4. **Activez la synchronisation**

### Extraction des Données

#### Données Synchronisées

```
De Moodle vers le système:
✓ Identité des étudiants
✓ Listes des cours/UE
✓ Notes et évaluations
✓ Coefficients/pondérations
✓ Dates de notation
✓ Statuts et rôles
```

#### Format de Normalisation

```
Notes en Moodle → Notes sur 20:
- Note Moodle: 85/100
- Conversion: (85/100) × 20 = 17/20
```

### Fréquence de Synchronisation

```
AUTOMATIQUE:
- Quotidienne à 2h00 du matin
- Configurable: 30 min à 24h

MANUEL:
- Bouton "Rafraîchir maintenant"
- Résultat: Immédiat (< 1 min)
```

### Gestion des Erreurs de Sync

#### Erreurs Communes

```
❌ "Connexion Moodle refusée"
   → Vérifiez l'URL Moodle
   → Vérifiez le token
   → Vérifiez la connexion réseau

❌ "Cours non trouvés"
   → Vérifiez que vous avez l'accès admin
   → Assurez-vous d'avoir sélectionné des cours

❌ "Erreur 403 - Accès interdit"
   → Le token n'a pas les permissions
   → Demandez à l'admin Moodle
```

---

## Gestion des Données

### Structure de la Base de Données

```
SQLite (resultats.db)
├── utilisateurs (Admin, Enseignants, Étudiants)
├── etudiants (Données étudiants)
├── unites_enseignement (Matières/UE)
├── notes_ue (Notes par étudiant-UE)
├── bulletins_consolides (Moyennes finales)
├── indicateurs_performance (Statistiques)
├── logs_connexion (Authentification)
└── imports (Historique)
```

### Sauvegarde et Restauration

#### Sauvegarde Automatique

```
Fréquence: Quotidienne à 3h00
Stockage: data/backups/
Rétention: 30 jours
```

#### Sauvegarde Manuelle

```
1. Admin → Configuration
2. Cliquez "Sauvegarder base de données"
3. Fichier téléchargé: backup_[date].db
```

#### Restauration

```
1. Admin → Configuration
2. Cliquez "Restaurer"
3. Sélectionnez le fichier backup
4. Confirmez (⚠️ Irréversible!)
```

### Archivage des Données

#### Archivage Annuel

```
Process:
1. Fin année académique
2. Export complet en CSV + PDF
3. Stockage: archive/
4. Nettoyage optionnel de la BD active
```

#### Conformité RGPD

```
✓ Consentement explicite pour stockage
✓ Droit d'accès aux données personnelles
✓ Droit à l'oubli (suppression)
✓ Droit de rectification
```

---

## Bulletins et Exports

### Format des Bulletins

#### Contenu du Bulletin

```
┌─────────────────────────────────────────────────┐
│                  2IE LOGO                       │
│           BULLETIN DE NOTES 2IE                 │
│       Année Universitaire 2024-2025             │
└─────────────────────────────────────────────────┘

│ Étudiant: Jean Dupont                           │
│ Date édition: 11/02/2026                        │
│ Rang: 3ème                                      │

DÉTAIL DES NOTES PAR MATIÈRE:
┌──────────────┬─────┬────┬──────────┐
│ Matière      │Note │Coef│Note×Coef │
├──────────────┼─────┼────┼──────────┤
│Mathématiques │ 18  │ 2  │   36     │
│Physique      │ 15  │1.5 │  22.5    │
│Informatique  │ 16  │ 1  │   16     │
└──────────────┴─────┴────┴──────────┘

RÉSUMÉ ACADÉMIQUE:
├─ Moyenne générale: 16.5/20
├─ Mention: Très Bien
├─ Statut: Admis
└─ Positif relatif: Top 10%

Signature électronique 2IE
```

### Options d'Export

#### 1. Export CSV

**Contenu:**
```csv
etudiant,matiere,note,coefficient
Jean Dupont,Mathématiques,18,2
Jean Dupont,Physique,15,1.5
```

**Utilisation:** Traitement personnalisé, statistiques

#### 2. Export Excel

**Contenu:** Données + Tableaux + Graphiques

**Feuilles incluses:**
- Notes brutes
- Moyennes
- Statistiques
- Graphiques

#### 3. Export Statistiques

**Contenu:** Résumés agrégés par classe/cours

**Format:** PDF ou Excel avec:
- Moyennes
- Distributions
- Performances
- Tendances

---

## Troubleshooting

### Problèmes de Connexion

#### Symptôme: "Page blanche après connexion"

**Causes possibles:**
1. Navigateur outdated
2. Cache corrompu
3. Session expirée

**Solutions:**
```
1. Videz le cache (Ctrl+Shift+Delete)
2. Essayez un autre navigateur
3. Reconnectez-vous
4. Redémarrez le serveur (admin)
```

#### Symptôme: "Erreur 401 - Non authentifié"

**Causes possibles:**
1. Token API expiré
2. Mots de passe synchronisés
3. Permissions insuffisantes

**Solutions:**
```
1. Régénérez le token API (Moodle)
2. Mettez à jour la configuration
3. Vérifiez les permissions admin
```

### Problèmes de Données

#### Symptôme: "Aucune donnée trouvée"

**Vérifications:**
```
1. L'admin a-t-il importé des fichiers?
2. Les fichiers CSV ont-ils le bon format?
3. Les étudiants sont-ils enregistrés?
4. Avez-vous attendu la génération (2-5 min)?
```

#### Symptôme: "Doublons dans les données"

**Solutions:**
```
1. Le système détecte les doublons auto
2. Pour forcer: Admin → Nettoyage données
3. Importer à nouveau des fichiers frais
4. Vérifier le format avant import
```

### Problèmes de Performance

#### Symptôme: "Application lente"

**Optimisations:**
```
1. Videz le cache navigateur
2. Fermez les onglets inutiles
3. Utilisez une connexion plus rapide
4. Réduisez le nombre de données affichées
```

#### Symptôme: "Timeout pendant import"

**Raisons:**
```
- Fichier trop volumineux (> 50 MB)
- Connexion réseau lente
- Serveur surchargé
```

**Solutions:**
```
1. Divisez le fichier en plusieurs
2. Réessayez à heures creuses
3. Contactez admin@2ie.bf
```

---

## Contact et Support

### 📞 Support Technique

**Email:** support@2ie.bf  
**Téléphone:** +226 50 48 00 00 (Poste 2024)  
**Horaires:** Lun-Ven, 8h00-17h00 UTC+1

### 💬 Chat Support

**Canal:** #support-notes-2ie (Teams/Slack)  
**Disponible:** Lun-Ven, 8h30-17h00

### 📋 Rapporter un Bug

**Email:** bugs@2ie.bf  
**Détails à fournir:**
1. Description du problème
2. Étapes pour reproduire
3. Navigateur/version
4. Messages d'erreur (captures)

### 📚 Ressources Additionnelles

- **Documentation:** https://help.2ie.bf/notes-moodle
- **FAQ:** https://help.2ie.bf/faq
- **Vidéos:** https://youtube.com/@2ie-notes
- **Status:** https://status.2ie.bf/

### 🔄 Mises à Jour et Nouvelles

- **Newsletter:** Inscription sur la page d'accueil
- **Changelog:** https://help.2ie.bf/changelog
- **Webinaires:** Jeudi 10h00 (sur inscription)

---

**Document créé par:** Support Technique 2IE  
**Dernière révision:** 11/02/2026  
**Version:** 1.0  
**Licence:** Confidentiel 2IE
