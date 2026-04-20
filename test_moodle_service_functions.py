#!/usr/bin/env python3
"""
Testeur des fonctions exposées par le service externe Moodle.

Usage:
  py -3 test_moodle_service_functions.py [base_url] [token]

Le script appelle, une par une, les fonctions suivantes et enregistre
les réponses dans `moodle_api_test_results.json` :
  - core_course_get_contents
  - core_enrol_get_users_courses
  - core_user_get_users_by_field
  - gradereport_user_get_grade_items
  - mod_assign_get_submissions

Il n'effectue aucune écriture côté Moodle.
"""

import sys
import json
import logging
from urllib.parse import urljoin
import requests

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger('moodle_service_tester')

DEFAULT_BASE = 'http://localhost/moodle'
DEFAULT_TOKEN = '8c1276186a0e5c1b8ce00d99120034f3'

FUNCTIONS_TO_TEST = [
    'core_course_get_contents',
    'core_enrol_get_users_courses',
    'core_user_get_users_by_field',
    'gradereport_user_get_grade_items',
    'mod_assign_get_submissions'
]


def call_moodle_rest(base_url, token, wsfunction, params=None, timeout=10):
    endpoint = urljoin(base_url if base_url.endswith('/') else base_url + '/', 'webservice/rest/server.php')
    data = {'wstoken': token, 'wsfunction': wsfunction, 'moodlewsrestformat': 'json'}
    if params:
        data.update(params)
    try:
        r = requests.post(endpoint, data=data, timeout=timeout)
    except Exception as e:
        return {'ok': False, 'http_error': str(e)}
    try:
        j = r.json()
    except Exception:
        return {'ok': False, 'http_status': r.status_code, 'text': r.text[:2000]}
    # If Moodle returns an exception structure
    if isinstance(j, dict) and ('exception' in j or 'errorcode' in j or 'error' in j):
        return {'ok': False, 'moodle_error': j}
    return {'ok': True, 'response': j}


def main(base, token):
    logger.info(f"Base: {base} -- Token: {token[:8]}...")
    results = {}

    # For some functions we need sample parameters to avoid empty/invalid calls.
    # We'll attempt safe/default params where applicable.
    # core_course_get_contents requires courseid -> try course id 1
    # core_enrol_get_users_courses requires userid -> try userid 2
    # core_user_get_users_by_field requires field -> we'll call with field='id' value='2'
    # gradereport_user_get_grade_items requires userid -> try userid 2
    # mod_assign_get_submissions requires assignmentids[] -> try [1]

    sample_params = {
        'core_course_get_contents': {'courseid': 1},
        'core_enrol_get_users_courses': {'userid': 2},
        'core_user_get_users_by_field': {'field': 'id', 'values[0]': '2'},
        'gradereport_user_get_grade_items': {'userid': 2},
        'mod_assign_get_submissions': {'assignmentids[0]': 1}
    }

    for fn in FUNCTIONS_TO_TEST:
        logger.info(f"Testing {fn} ...")
        params = sample_params.get(fn)
        res = call_moodle_rest(base, token, fn, params=params)
        results[fn] = res
        if not res.get('ok'):
            if 'moodle_error' in res:
                logger.error(f"{fn}: Moodle error -> {json.dumps(res['moodle_error'], ensure_ascii=False)}")
            else:
                logger.error(f"{fn}: HTTP/problem -> {res}")
        else:
            # Log a short summary
            body = res.get('response')
            summary = None
            if isinstance(body, list):
                summary = f"list len={len(body)}"
            elif isinstance(body, dict):
                summary = f"dict keys={list(body.keys())}"
            else:
                summary = str(type(body))
            logger.info(f"{fn}: OK -> {summary}")

    # Save results
    out_file = 'moodle_api_test_results.json'
    with open(out_file, 'w', encoding='utf-8') as f:
        json.dump({'base': base, 'token_masked': token[:8] + '...', 'results': results}, f, ensure_ascii=False, indent=2)
    logger.info(f"Résultats sauvegardés dans {out_file}")


if __name__ == '__main__':
    base = DEFAULT_BASE
    token = DEFAULT_TOKEN
    if len(sys.argv) >= 2:
        base = sys.argv[1]
    if len(sys.argv) >= 3:
        token = sys.argv[2]
    main(base, token)
