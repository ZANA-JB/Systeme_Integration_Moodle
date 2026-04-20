# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, 'src')

print("Testing imports...")
try:
    from database import ResultsDatabase
    print("OK")
except Exception as e:
    print(f"ERROR: {e}")
    sys.exit(1)
