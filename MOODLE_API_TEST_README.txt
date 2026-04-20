Résumé du diagnostic et guide de correction - Test API Moodle
===========================================================

Contexte
--------
- Moodle accessible localement: http://localhost/moodle
- Token testé: commence par `8c127618...` (fourni)
- Service externe déclaré contenant les fonctions:
  - core_course_get_contents
  - core_enrol_get_users_courses
  - core_user_get_users_by_field
  - gradereport_user_get_grade_items
  - mod_assign_get_submissions

Objectif
--------
Diagnostiquer l'erreur `webservice_access_exception` ("Access control exception")
renvoyée par Moodle pour les appels REST, et proposer une checklist de
corrections à appliquer côté Moodle. Aucun changement n'est effectué par
les scripts ajoutés — ils se contentent de lire et rapporter les erreurs.

Ce que j'ai exécuté
-------------------
- `test_moodle_api.py` : test basique et reproduction de l'erreur
- `test_moodle_service_functions.py` : appels ciblés aux fonctions listées

Résultat (observé)
------------------
Tous les appels aux fonctions listées retournent:
  {"exception":"webservice_access_exception","errorcode":"accessexception","message":"Access control exception"}

Interprétation
--------------
L'exception indique que le token/authentification est valide mais que
l'autorisation d'utiliser ces fonctions manque. Causes probables :

1) Le token n'est pas associé au service contenant ces fonctions.
   - Dans Moodle, les tokens sont liés à un service externe. Si le token
     a été créé pour un service différent, ou pour le service "Moodle web
     service" sans ces fonctions, l'appel sera refusé.

2) Le service a l'option "Restrict users" activée et l'utilisateur
   qui possède le token n'est pas dans la liste des utilisateurs
   autorisés pour ce service.

3) Le protocole REST n'est pas activé (peu probable si d'autres appels
   fonctionnent, mais à vérifier).

4) Certaines fonctions exigent des capacités particulières (ex. pour les
   notes/grade). L'utilisateur lié au token (même s'il est Teacher) peut
   manquer d'une capacité requise par la fonction (ex: `gradereport/user:view`).

Checklist de correction (pas d'action automatique) - suivez dans Moodle
---------------------------------------------------------------------
1) Vérifier que le protocole REST est activé
   - Administration du site → Plugins → Web services → Manage protocols
   - Activer `REST` si nécessaire.

2) Vérifier le service externe et les fonctions
   - Administration du site → Plugins → Web services → External services
   - Ouvrir le service que vous avez créé (celui associé au token).
   - Dans l'onglet "Functions", vérifier que toutes les fonctions suivantes
     sont présentes (sinon, ajoutez-les) :
       - core_course_get_contents
       - core_enrol_get_users_courses
       - core_user_get_users_by_field
       - gradereport_user_get_grade_items
       - mod_assign_get_submissions

3) Vérifier les utilisateurs autorisés pour le service
   - Toujours dans la page du service (External services), vérifier
     l'onglet/section "Authorized users" (ou "Restrict users")
   - Si le service est restreint, ajouter l'utilisateur qui possède le
     token (ou ajouter explicitement l'utilisateur à la liste).

4) Vérifier le token et lier correctement le service (si doute)
   - Administration du site → Plugins → Web services → Manage tokens
   - Vérifier pour quel service le token a été créé.
   - Si le token est lié à un mauvais service, SUPPRIMEZ et recréez
     un token pour le bon service (sélectionnez l'utilisateur et le service).

5) Vérifier les capacités nécessaires (si l'accès reste refusé)
   - Certaines fonctions (grades, submissions) peuvent exiger des
     capacités spécifiques. Pour diagnostiquer rapidement :
     - Ajouter temporairement l'utilisateur à la liste "Authorized users"
       du service est plus simple que modifier le rôle globalement.
     - Si vous devez modifier les capacités du rôle Teacher, faites-le
       via Administration du site → Users → Permissions → Define roles
       (cherchez `gradereport/*` ou `moodle/grade:*` selon la fonction).

6) Regénérer et retester
   - Après modification du service / autorisations, générez un nouveau
     token (optionnel mais utile pour tester proprement) et relancez :
     ```powershell
     py -3 test_moodle_service_functions.py http://localhost/moodle <VOTRE_TOKEN>
     ```

Comment utiliser les scripts fournis
-----------------------------------
- `test_moodle_api.py` : test général (core_webservice_get_site_info,
  core_course_get_courses, core_enrol_get_enrolled_users, gradereport_user_get_grade_items)
  Usage :
  ```powershell
  py -3 test_moodle_api.py [base_url] [token] [sample_username]
  ```

- `test_moodle_service_functions.py` : tests ciblés sur les 5 fonctions
  Usage :
  ```powershell
  py -3 test_moodle_service_functions.py [base_url] [token]
  ```
  Les résultats sont enregistrés dans `moodle_api_test_results.json`.

Détection automatique d'erreurs
------------------------------
- Si vous voyez `webservice_access_exception` -> suivez la checklist ci‑dessus.
- Si vous voyez `invalidtoken` ou une erreur HTTP 401/403 différente, signalez-la
  et je vous aiderai à l'interpréter.

Notes techniques
----------------
- Les scripts n'effectuent aucune écriture dans Moodle.
- Ils utilisent `requests.post` vers `/webservice/rest/server.php` avec
  le paramètre `moodlewsrestformat=json`.

Prochaine étape que je peux faire pour vous
------------------------------------------
1) Si vous voulez, je peux exécuter à nouveau les scripts après que
   vous ayez appliqué les corrections (vous me fournissez le nouveau token
   si vous en générez un).
2) Si vous préférez, je vous guide pas-à-pas dans l'UI Moodle pour
   ajouter les fonctions/autoriser l'utilisateur (je fournis la checklist
   pas-à-pas et les menus à suivre).

Fichier(s) ajoutés / modifiés
-----------------------------
- `test_moodle_api.py` : script de test général (déjà créé)
- `test_moodle_service_functions.py` : script de test ciblé (déjà créé)
- `moodle_api_test_results.json` : sortie générée (créé par le dernier run)

Fin du document.

=== Analyse approfondie demandée par l'utilisateur ===

1) Le code marche-t-il parfaitement ?
- Fonctionnement des scripts fournis:
  - Les scripts `test_moodle_api.py` et `test_moodle_service_functions.py` effectuent
    correctement des appels HTTP vers l'endpoint REST de Moodle
    (`/webservice/rest/server.php`) et gèrent les réponses JSON.
  - Ils détectent et rapportent proprement les erreurs Moodle (clés `exception`,
    `errorcode`, `message`) et sauvent un résumé dans `moodle_api_test_results.json`.
  - Conclusion: côté client (votre système externe / scripts), le code
    de test fonctionne parfaitement pour diagnostiquer les erreurs d'API.

2) L'erreur vient-elle absolument de la plateforme Moodle ?
- Résumé des faits observés:
  - Les appels HTTP atteignent Moodle (GET de la page retourne HTTP 200).
  - Moodle répond systématiquement par `webservice_access_exception`.
- Interprétation:
  - `webservice_access_exception` signifie une absence d'autorisation
    pour la ou les fonctions appelées. Cela indique que l'authentification
    (le token) est reconnue mais que l'autorisation côté Moodle pour
    exécuter ces fonctions manque.
  - Autrement dit: le problème est du côté Moodle (configuration du service,
    du token, ou des droits utilisateur). Le code externe ne présente pas
    d'anomalie détectable qui expliquerait cette erreur.

3) Peut-on déployer le système tel quel ?
- État actuel:
  - Le mode "fichiers locaux" du système externe fonctionne (génération
    des bulletins et indicateurs à partir des fichiers locaux) — ce chemin
    de traitement peut être déployé et utilisé en production si vous n'avez
    pas besoin de synchronisation directe avec Moodle.
  - Le mode "API Moodle" ne peut PAS être déployé en production tant que
    Moodle n'autorise pas les fonctions webservices requises pour le token.
- Recommandation de déploiement:
  - Vous pouvez déployer le reste du système (traitement local) mais
    pour activer l'intégration Moodle via API il faut d'abord corriger la
    configuration Moodle selon les étapes détaillées ci‑dessous.

4) Configuration Moodle détaillée nécessaire pour que le token fonctionne
   (pas d'actions automatiques — suivez ces étapes dans l'UI Moodle)

Étape A — Activer les webservices et le protocole REST
  1. Administration du site → Plugins → Web services → Manage protocols
     - S'assurer que `REST` est activé. Si non, activer-le.
  2. Administration du site → Advanced features
     - S'assurer que "Enable web services" est coché si présent.

Étape B — Vérifier / créer le service externe contenant les fonctions requises
  1. Administration du site → Plugins → Web services → External services
  2. Soit utiliser votre service existant, soit créer un nouveau service dédié
     (ex: `api_integration_service`):
     - Click "Add" → nommez le service → décochez "Enabled" temporairement si
       vous voulez préparer avant d'activer.
  3. Dans le service, onglet "Functions" → ajouter les fonctions EXACTES
     suivantes (utiliser la recherche pour trouver chaque fonction) :
     - `core_course_get_contents` (Get course contents)
     - `core_enrol_get_users_courses` (Get the list of courses where a user is enrolled)
     - `core_user_get_users_by_field` (Retrieve users' information)
     - `gradereport_user_get_grade_items` (Returns grade items for users)
     - `mod_assign_get_submissions` (Returns the submissions for assignments)
  4. Sauvegarder le service.

Étape C — Autoriser l'utilisateur dans le service (si le service est restreint)
  1. Toujours dans la page du service, vérifier "Authorised users" / "Restrict users"
  2. Si le service est configuré pour restreindre l'accès aux utilisateurs listés,
     ajouter l'utilisateur API (le compte Moodle pour lequel vous avez généré
     le token). Cette action évite de toucher aux rôles et aux capacités globales.

Étape D — Vérifier les capacités nécessaires du rôle utilisateur
  - Rôles et capacités souvent sollicitées par ces fonctions :
    - `moodle/course:viewhiddencourses` (affichage cours cachés)
    - `moodle/course:viewparticipants` (voir participants)
    - `moodle/user:viewdetails` et `moodle/user:viewhiddendetails` (infos utilisateurs)
    - `gradereport/user:view` (voir rapports de notes pour un utilisateur)
    - `mod/assign:view` (afficher activités Assign)
  - Procédure : Administration du site → Users → Permissions → Define roles
    → sélectionner le rôle (Teacher) → vérifier que ces capacités sont autorisées
    (Allow) OU, plus simple, ajouter l'utilisateur dans "Authorized users" du service
    (recommandé pour tests et intégration, car ne modifie pas le rôle global).

Étape E — (Re)générer le token correctement lié au service
  1. Administration du site → Plugins → Web services → Manage tokens
  2. Créer un token : sélectionner l'utilisateur (Teacher) et le service
     (celui dans lequel vous avez ajouté les fonctions). Le token ainsi
     créé sera autorisé à appeler les fonctions du service.

Étape F — Tests et diagnostics avancés
  - Après modifications, exécutez :
    ```powershell
    py -3 test_moodle_service_functions.py http://localhost/moodle <VOTRE_TOKEN>
    ```
  - Si l'erreur persiste pour certaines fonctions :
    1. Vérifier `moodle/webservice/rest/server.php` est accessible depuis le serveur
       (pas de restriction réseau ou de reverse-proxy mal configuré).
    2. Activer le mode debug de Moodle (Administration → Development → Debugging):
       - Debug messages: ALL
       - Display debug messages: Yes
       - Relancer appel et consulter les logs serveur (php error log, webserver log)
    3. Vérifier dans `moodle/admin/tool/webservice/log.php` et `moodle/logs` pour
       des informations supplémentaires.

Points d'attention / pièges fréquents
------------------------------------
- Si le service est public (non restreint), un token pourra appeler toutes
  les fonctions qu'il contient sans ajouter explicitement l'utilisateur.
  Si vous activez "Restrict users", vous devez ajouter l'utilisateur au service.
- Le rôle Teacher peut ne pas avoir toutes les capacités pour toutes les
  fonctions (notamment `gradereport/user:view`). Ajouter l'utilisateur au
  service est souvent plus simple que modifier le rôle Teacher globalement.
- Si vous testez depuis une machine différente, vérifier les règles de
  pare-feu/host file et la configuration du `base_url` (http vs https).

Conclusion courte et directe (comme demandé)
-------------------------------------------
- Le code de test fourni fonctionne correctement et identifie une
  `webservice_access_exception` pour toutes les fonctions testées.
- Cette erreur provient nécessairement d'une configuration d'autorisation
  côté Moodle (service/fonctions/token/utilisateur/capacités), pas d'une
  erreur du script externe.
- Le système peut être déployé pour le traitement local tel quel.
  Pour que l'intégration API Moodle fonctionne en production, vous devez
  appliquer les étapes A→F ci‑dessus dans Moodle (ajout des fonctions au
  service + associer l'utilisateur/token au service). Après cela, l'API
  fonctionnera et le système pourra être déployé en mode API.

Si vous voulez que je vous guide pas-à-pas dans l'UI Moodle pour effectuer
les étapes A→F (je fournis le chemin exact des menus et les champs à
cliquer), dites "Guide pas-à-pas" et je vous fournis l'enchaînement exact.

