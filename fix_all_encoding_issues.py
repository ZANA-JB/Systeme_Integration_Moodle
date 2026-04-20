# -*- coding: utf-8 -*-
import os
import sys

def fix_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            content = f.read()
        
        original = content
        content = content.replace('\u201c', '"').replace('\u201d', '"')
        content = content.replace('\u2018', "'").replace('\u2019', "'")
        content = content.replace('\u2026', '...')
        
        if content != original:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Fixed: {filepath}")
            return True
        return False
    except Exception as e:
        print(f"Error {filepath}: {e}")
        return False

files = ['dashboard.py', 'diagnostic_indicateurs.py', 'diagnostic_indicateurs_new.py',
         'src/database.py', 'src/extract.py', 'src/compute.py', 'src/report.py']

count = sum(fix_file(f) for f in files if os.path.exists(f))
print(f"\nFixed {count} files")
sys.exit(0)
