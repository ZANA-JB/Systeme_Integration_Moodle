# -*- coding: utf-8 -*-
import os

files = [
    'dashboard.py',
    'diagnostic_indicateurs.py', 
    'diagnostic_indicateurs_new.py',
    'DIAGNOSTIQUER_INDICATEURS.bat'
]

for f in files:
    if not os.path.exists(f):
        continue
    try:
        with open(f, 'rb') as file:
            data = file.read()
        
        text = data.decode('utf-8-sig', errors='ignore')
        
        text = text.replace('\u201c', '"')
        text = text.replace('\u201d', '"')
        text = text.replace('\u2018', "'")
        text = text.replace('\u2019', "'")
        
        with open(f, 'w', encoding='utf-8') as file:
            file.write(text)
        
        print('OK: ' + f)
    except Exception as e:
        print('ERR: ' + f + ' - ' + str(e))

print('\nDone')
