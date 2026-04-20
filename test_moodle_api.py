#!/usr/bin/env python3
"""
Script de test pour vérifier la connexion à l'API REST Moodle.

Usage (depuis la racine du projet):
  py -3 test_moodle_api.py

Le script :
 - teste que le serveur Moodle est joignable,
 - vérifie le token via plusieurs fonctions REST courantes,
 - récupère la liste des cours, puis les utilisateurs inscrits par cours,
 - tente de récupérer les notes pour un utilisateur repéré,
 - affiche des logs détaillés et signale explicitement les erreurs
   de type Access control exception (ou d'autres erreurs retournées
   par Moodle).

Ne modifie rien sur Moodle ni dans le système externe.
"""

import sys
import logging
import requests
import json
from urllib.parse import urljoin

DEFAULT_BASE = 'http://localhost/moodle'
# Remplacez par votre token si vous voulez autre chose ; le script utilisera
# la valeur fournie ci-dessous si elle n'est pas passée en argument.
DEFAULT_TOKEN = '8c1276186a0e5c1b8ce00d99120034f3'

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger('moodle_test')


def call_moodle_rest(base_url, token, wsfunction, params=None, timeout=10):
    """Appelle l'API REST Moodle et retourne (ok, response_json_or_text).
    ok: True si HTTP 200 et réponse JSON sans clé 'exception'.
    """
    if params is None:
        params = {}
    endpoint = urljoin(base_url if base_url.endswith('/') else base_url + '/', 'webservice/rest/server.php')
    data = {'wstoken': token, 'wsfunction': wsfunction, 'moodlewsrestformat': 'json'}
    # Flatten simple list params if provided (requests will handle lists)
    data.update(params)
    logger.info(f"→ Appel {wsfunction} -> {endpoint} (timeout={timeout}s)")
    try:
        r = requests.post(endpoint, data=data, timeout=timeout)
    except Exception as e:
        logger.error(f"Erreur de connexion HTTP vers {endpoint}: {e}")
        return False, {'error': str(e)}

    text = r.text
    try:
        j = r.json()
    except Exception:
        logger.warning(f"Réponse non-JSON (code {r.status_code}). Contenu: {text[:500]!r}")
        return False, {'http_status': r.status_code, 'text': text}

    # Moodle signale les erreurs via des clés comme 'exception' ou 'errorcode'
    if isinstance(j, dict) and ('exception' in j or 'errorcode' in j or 'error' in j):
        logger.error(f"Réponse Moodle indique une erreur pour {wsfunction}: {json.dumps(j, ensure_ascii=False)}")
        return False, j

    if r.status_code != 200:
        logger.error(f"HTTP {r.status_code} reçu pour {wsfunction}. Réponse: {json.dumps(j)[:500]}")
        return False, j

    logger.info(f"Réponse OK pour {wsfunction} (éléments récupérés: {len(j) if hasattr(j,'__len__') else 'n/a'})")
    return True, j


def test_token_and_endpoints(base_url, token, sample_username=None):
    logger.info(f"Base URL: {base_url}")
    logger.info(f"Token: {token[:8]}... (masqué)")

    # 1) Ping GET simple (serveur reachable)
    try:
        r = requests.get(base_url, timeout=5)
        logger.info(f"GET {base_url} -> HTTP {r.status_code}")
    except Exception as e:
        logger.error(f"Impossible de joindre {base_url}: {e}")
        return

    # 2) Tester core_webservice_get_site_info (généralement disponible)
    ok, res = call_moodle_rest(base_url, token, 'core_webservice_get_site_info')
    if not ok:
        _report_access_control(res)
    else:
        logger.info(f"Site info: {json.dumps(res, ensure_ascii=False)[:500]}")

    # 3) Lister les cours
    ok, courses = call_moodle_rest(base_url, token, 'core_course_get_courses')
    if not ok:
        _report_access_control(courses)
        return

    if not isinstance(courses, list):
        logger.warning('core_course_get_courses n a pas retourné une liste ; contenu:' + json.dumps(courses, ensure_ascii=False)[:500])
        return

    logger.info(f"Nombre de cours récupérés: {len(courses)}")

    # 4) Pour chaque cours, lister les utilisateurs inscrits (si permission)
    found_users = []
    for c in courses[:50]:  # limiter pour éviter surcharge
        cid = c.get('id') or c.get('courseid')
        cname = c.get('fullname') or c.get('shortname')
        logger.info(f"Traitement cours id={cid} nom={cname}")
        if not cid:
            continue
        ok_u, users = call_moodle_rest(base_url, token, 'core_enrol_get_enrolled_users', {'courseid': cid})
        if not ok_u:
            # Si accès refusé sur ce cours, continuer vers suivant
            _report_access_control(users, context=f'core_enrol_get_enrolled_users courseid={cid}')
            continue

        # users est une liste d'utilisateurs
        logger.info(f" - Utilisateurs inscrits: {len(users)}")
        for u in users:
            username = u.get('username')
            userid = u.get('id')
            fullname = u.get('fullname') or (u.get('firstname') + ' ' + u.get('lastname') if u.get('firstname') else '')
            found_users.append({'courseid': cid, 'course_name': cname, 'userid': userid, 'username': username, 'fullname': fullname})

    # Afficher un aperçu des utilisateurs trouvés
    logger.info(f"Total utilisateurs inspectés (liste brute): {len(found_users)}")
    for e in found_users[:20]:
        logger.info(f" - cours={e['courseid']} user={e['username']} id={e['userid']} nom={e['fullname']}")

    # 5) Si un username échantillon est fourni, chercher ses notes via gradereport_user_get_grade_items
    if sample_username:
        logger.info(f"Recherche de l utilisateur sample: {sample_username}")
        # trouver userid
        uid = None
        for e in found_users:
            if e.get('username') == sample_username or (e.get('fullname') and sample_username.lower() in e.get('fullname').lower()):
                uid = e.get('userid')
                break
        if uid is None:
            logger.warning(f"Utilisateur sample {sample_username} non trouvé dans les inscriptions récupérées")
        else:
            # tenter de récupérer les items de note pour l'utilisateur
            logger.info(f"Tenter gradereport_user_get_grade_items pour userid={uid}")
            ok_g, grades = call_moodle_rest(base_url, token, 'gradereport_user_get_grade_items', {'userid': uid})
            if not ok_g:
                _report_access_control(grades, context=f'gradereport_user_get_grade_items userid={uid}')
            else:
                logger.info(f"Grades reçues pour userid={uid}: {json.dumps(grades, ensure_ascii=False)[:1000]}")


def _report_access_control(resp, context=None):
    # Analyse une réponse d'erreur et met en évidence Access control exception
    try:
        if isinstance(resp, dict):
            if resp.get('exception'):
                logger.error(f"Exception Moodle détectée{(' pour ' + context) if context else ''}: {resp.get('exception')} - {resp.get('message')}")
            elif resp.get('errorcode'):
                logger.error(f"Erreur Moodle (errorcode){(' pour ' + context) if context else ''}: {json.dumps(resp, ensure_ascii=False)}")
            elif resp.get('error'):
                logger.error(f"Erreur Moodle: {resp.get('error')}")
            else:
                logger.error(f"Erreur inconnue Moodle: {json.dumps(resp, ensure_ascii=False)[:500]}")
        else:
            logger.error(f"Erreur non JSON reçue: {resp}")
    except Exception as e:
        logger.error(f"Impossible d'analyser la réponse d'erreur: {e} -- raw: {resp}")


if __name__ == '__main__':
    base = DEFAULT_BASE
    token = DEFAULT_TOKEN
    sample = None
    # Accept optional CLI args: base_url token sample_username
    if len(sys.argv) >= 2:
        base = sys.argv[1]
    if len(sys.argv) >= 3:
        token = sys.argv[2]
    if len(sys.argv) >= 4:
        sample = sys.argv[3]

    logger.info('=== Début test API Moodle ===')
    logger.info('Remarques: n effectue aucune écriture côté Moodle, uniquement des appels GET/POST via l API REST')
    test_token_and_endpoints(base, token, sample_username=sample)
    logger.info('=== Fin test API Moodle ===')
