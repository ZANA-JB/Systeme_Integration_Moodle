# 📖 Centre d'Aide - Système de Gestion des Notes 2IE

## 🆘 Problèmes de Connexion

### Q1: "Identifiants incorrects" - Impossible de me connecter

**Causes possibles:**
1. **Nom d'utilisateur ou mot de passe erroné**
   - Vérifiez que vous utilisez le bon identifiant
   - Les mots de passe sont sensibles à la casse (majuscules/minuscules)
   - Pas d'espaces inutiles avant ou après

2. **Compte désactivé**
   - Contactez l'administrateur système
   - Votre compte peut avoir été désactivé temporairement

3. **Erreur de frappe**
   - Utilisez la fonction "Afficher le mot de passe" pour vérifier
   - Assurez-vous de ne pas avoir la touche Majuscules activée par erreur

**Solution:**
```
1. Vérifiez que CAPS LOCK n'est pas activé
2. Effacez complètement les champs et retapez
3. Réessayez 3 fois avec un délai de 30 secondes
4. Si toujours bloqué, contactez le support
```

---

### Q2: "Compte inexistant" - Mon compte n'existe pas

**Causes possibles:**
1. Vous n'avez pas encore été créé dans le système
2. Votre compte a été supprimé
3. Mauvaise université/institution

**Solution:**
```
Contactez l'administrateur pour créer votre compte
Email: support@2ie.bf
Il vous fournira vos identifiants après vérification
```

---

### Q3: "Erreur de connexion au serveur"

**Cela signifie:**
- Le serveur est temporairement indisponible
- Problème de connexion réseau
- Maintenance en cours

**À faire:**
1. Attendez 5-10 minutes et réessayez
2. Vérifiez votre connexion Internet
3. Essayez un autre navigateur (Chrome, Firefox)
4. Videz le cache de votre navigateur (Ctrl+Shift+Delete)

---

## 🔐 Gestion des Mots de Passe

### Q4: Comment réinitialiser mon mot de passe?

**Procédure:**
1. Allez sur la page de connexion
2. Cliquez sur "Mot de passe oublié?"
3. Entrez votre nom d'utilisateur
4. Recevez un lien de réinitialisation par email
5. Suivez le lien et créez un nouveau mot de passe
6. Reconnectez-vous avec votre nouveau mot de passe

⏱️ **Délai:** Vous recevrez l'email dans les 5 minutes

---

### Q5: Je n'ai pas reçu l'email de réinitialisation

**Vérifications:**
1. Regardez dans le dossier "Spam" ou "Junk"
2. Vérifiez que votre email est correct dans le système
3. Attendez 5 minutes (délai de traitement)
4. Assurez-vous d'avoir spécifié le bon username

**Si toujours rien:**
```
Contactez le support avec:
- Votre nom complet
- Votre nom d'utilisateur
- Votre adresse email
```

---

### Q6: Modification du mot de passe - Bonnes pratiques

**Règles de sécurité:**
- Minimum 8 caractères
- Au moins 1 majuscule, 1 minuscule, 1 chiffre
- Ne pas utiliser votre nom ou username
- Changer régulièrement (tous les 3 mois)
- Ne jamais partager votre mot de passe

---

## 📊 Synchronisation des Notes

### Q7: Comment se synchronisent les notes?

**Processus automatique:**
```
1. Les notes sont importées depuis Moodle
2. Elles sont normalisées sur /20
3. Les coefficients/pondérations sont appliqués
4. Les moyennes sont calculées
5. Les bulletins sont générés
6. Mise à jour en temps réel du dashboard
```

**Fréquence:** Chaque jour à 2h00 du matin (UTC+1)

---

### Q8: Je ne vois pas mes notes - Où sont mes données?

**Vérifications:**
1. **Avez-vous importé des données?**
   - Admin: Allez dans "Import Multi-Fichiers CSV"
   - Allez dans la section "API Moodle" de la barre latérale

2. **Vos notes sont-elles dans Moodle?**
   - Connectez-vous à Moodle et vérifiez
   - Si vides, contactez votre enseignant

3. **Le fichier CSV est-il au bon format?**
   - Colonnes requises: Nom étudiant, Matière, Note
   - Format: UTF-8 ou UTF-8 avec BOM
   - Extension: .csv, .xlsx, ou .xls

4. **Attendez quelques minutes**
   - La génération des bulletins peut prendre du temps
   - Cliquez sur "Rafraîchir" pour forcer la mise à jour

---

### Q9: Erreur lors de l'import - "Format invalide"

**Causes possibles:**
1. Encoding incorrect (utiliser UTF-8)
2. Colonnes manquantes
3. Caractères spéciaux non supportés
4. En-têtes mal formatés

**Solution:**
```
1. Ouvrez votre fichier CSV dans Excel
2. Enregistrez-le en UTF-8 (Enregistrer sous > CSV UTF-8)
3. Vérifiez les colonnes:
   - Colonne A: Nom étudiant (format: "Prénom Nom")
   - Colonne B: Matière/UE
   - Colonne C: Note (0-20 ou 0-100)
   - Colonne D: Coefficient (optionnel, défaut: 1)
4. Supprimez les lignes vides
5. Réessayez l'import
```

---

## 👥 Rôles et Permissions

### Q10: Quels sont les différents rôles?

**1. Administrateur 👨‍💼**
- Import de données (CSV, Excel, API Moodle)
- Gestion des utilisateurs
- Configuration du système
- Génération automatique des bulletins
- Visualisation de toutes les données
- Exports statistiques

**2. Enseignant 👨‍🏫**
- Consultation des résultats de sa classe
- Génération de bulletins par étudiant
- Visualisation des statistiques par matière
- Export des données de la classe
- Identification des étudiants en difficulté

**3. Étudiant 🎓**
- Consultation de ses propres notes
- Visualisation de sa performance
- Comparaison avec la moyenne de classe
- Téléchargement de son bulletin
- Consultation de ses statistiques personnelles

---

### Q11: Je dois changer mon rôle - Comment faire?

**Procédure:**
```
Contactez l'administrateur avec:
- Votre rôle actuel
- Le rôle demandé (Administrateur/Enseignant/Étudiant)
- Justification (changement de poste, etc.)

L'administrateur effectuera la modification
```

---

## 📈 Utilisation du Dashboard

### Q12: Comment fonctionne le dashboard?

**Vue Admin:**
- Voir tous les étudiants et leurs notes
- Statistiques globales (moyennes, taux réussite, etc.)
- Graphiques de distribution
- Génération de bulletins en lot
- Exports en CSV/Excel

**Vue Enseignant:**
- Voir les étudiants de sa classe
- Statistiques par matière
- Identification automatique des étudiants en difficulté
- Génération de bulletins
- Historique des modifications

**Vue Étudiant:**
- Mon profil et mes notes
- Ma performance vs classe
- Mes statistiques personnelles
- Mon bulletin PDF
- Conseils d'amélioration

---

### Q13: Que signifient les mentions?

| Mention | Moyenne | Signification |
|---------|---------|---------------|
| 🏆 Très Bien | 16-20 | Excellent - Distinction |
| ✨ Bien | 14-15,99 | Très bon résultat |
| ⭐ Assez Bien | 12-13,99 | Bon résultat |
| 👍 Passable | 10-11,99 | Résultat satisfaisant |
| ⚠️ Échec | 0-9,99 | En dessous du seuil |

**Seuil de réussite:** 10/20 (Admis)
**Seuil d'excellence:** 16/20 (Distinction)

---

### Q14: Que signifient les taux?

- **Taux de réussite:** % d'étudiants avec moyenne ≥ 10/20
- **Taux d'excellence:** % d'étudiants avec moyenne ≥ 16/20
- **Taux d'échec:** % d'étudiants avec moyenne < 10/20

---

## 🔧 Problèmes Techniques

### Q15: Le PDF du bulletin ne s'ouvre pas

**Causes possibles:**
1. Lecteur PDF non installé
2. Navigateur qui bloque les téléchargements
3. Fichier corrompu

**Solutions:**
1. Installez Adobe Reader ou un lecteur PDF gratuit
2. Désactivez le bloqueur de pop-ups/téléchargements
3. Téléchargez à nouveau le bulletin
4. Essayez avec un autre navigateur

---

### Q16: Mon navigateur est lent ou plante

**À essayer:**
1. **Videz le cache:**
   - Chrome/Edge: Ctrl+Shift+Delete
   - Firefox: Ctrl+Shift+Delete

2. **Désactivez les extensions:**
   - Publicités, VPN, etc. peuvent ralentir
   - Testez en mode navigation privée

3. **Mettez à jour votre navigateur**
   - Les anciennes versions peuvent avoir des problèmes

4. **Essayez un autre navigateur:**
   - Chrome, Firefox, Edge, Safari

---

### Q17: Erreur "Données non disponibles"

**Cela signifie:**
- Les données ne sont pas encore chargées
- La base de données est vide
- Un calcul est en cours

**À faire:**
1. Cliquez sur le bouton "Rafraîchir"
2. Attendez 30 secondes
3. Rechargez la page (F5)
4. Contactez le support si ça persiste

---

## 📞 Support Technique

### Contact Direct

**Email:** support@2ie.bf  
**Téléphone:** +226 50 48 00 00 (poste 2024)  
**Horaires:** Lundi-Vendredi, 8h00 - 17h00 (UTC+1)

### Chats/Conversations

**Teams/Slack:** canal #support-notes-2ie  
**Réponse moyenne:** < 2 heures en heures de bureau

### Portail d'Aide En Ligne

**URL:** https://help.2ie.bf/notes-moodle/  
**Disponible 24/7** avec ressources auto-service

---

### Rapporter un Bug

**Fournissez:**
1. Description précise du problème
2. Heure et date du problème
3. Votre rôle (Admin/Enseignant/Étudiant)
4. Navigateur et version utilisés
5. Messages d'erreur exacts (captures d'écran)

**Email:** bugs@2ie.bf  
**Délai de réponse:** 24 heures

---

## 📚 Ressources Supplémentaires

### Documentation Complète
- [Guide d'Administration](https://help.2ie.bf/admin/)
- [Guide Enseignant](https://help.2ie.bf/teacher/)
- [Guide Étudiant](https://help.2ie.bf/student/)
- [Tutoriels Vidéo](https://youtube.com/2ie-notes)

### Formation
- **Webinaire d'introduction:** Jeudi 10h00
- **Sessions de formation:** Sur demande
- **Documentation par email:** support@2ie.bf

### Mises à Jour
- **Newsletter:** Abonnez-vous pour les nouvelles fonctionnalités
- **Changelog:** https://help.2ie.bf/changelog/
- **Statut du système:** https://status.2ie.bf/

---

## ✅ Vérification Rapide

Avant de contacter le support, vérifiez:
- [ ] Votre connexion Internet fonctionne
- [ ] Votre navigateur est à jour
- [ ] Vous utilisez les bons identifiants
- [ ] Les données ont été importées
- [ ] Vous avez attendu quelques minutes après un import
- [ ] Vous avez essayé de rafraîchir la page

---

**Dernière mise à jour:** 11/02/2026  
**Version:** 1.0  
**Langue:** Français
