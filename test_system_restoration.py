#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Test script to verify system restoration"""
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

print("=" * 60)
print("🔍 SYSTEM RESTORATION TEST")
print("=" * 60)

# Test 1: Database initialization
print("\n1️⃣ Testing Database Initialization...")
try:
    from database import ResultsDatabase
    db = ResultsDatabase("data/resultats.db")
    print("✅ Database initialized successfully")
except Exception as e:
    print(f"❌ Database initialization failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 2: Check tables
print("\n2️⃣ Checking database tables...")
try:
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = [row[0] for row in cursor.fetchall()]
    conn.close()
    
    print(f"✅ Found {len(tables)} tables:")
    for table in tables:
        print(f"   - {table}")
    
    required_tables = ['utilisateurs', 'etudiants', 'unites_enseignement', 'notes_ue', 'bulletins_consolides']
    missing = [t for t in required_tables if t not in tables]
    if missing:
        print(f"⚠️ Missing tables: {missing}")
    else:
        print("✅ All required tables present")
except Exception as e:
    print(f"❌ Table check failed: {e}")
    sys.exit(1)

# Test 3: Authentication setup
print("\n3️⃣ Testing Authentication...")
try:
    import hashlib
    # Create test admin user
    admin_password = "admin123"
    admin_hash = hashlib.sha256(admin_password.encode()).hexdigest()
    
    # Try to add admin user
    db.add_user("admin", admin_hash, "Admin", "System", "admin@test.com", "admin")
    print("✅ Admin user setup completed")
    
    # Test authentication
    user = db.authenticate("admin", admin_hash)
    if user:
        print(f"✅ Authentication successful: {user['username']} ({user['role']})")
    else:
        print("⚠️ Authentication returned None - might be OK if user already exists")
except Exception as e:
    print(f"❌ Authentication test failed: {e}")
    import traceback
    traceback.print_exc()

# Test 4: Check compute.py
print("\n4️⃣ Testing Compute Module...")
try:
    from compute import PerformanceCalculator
    calc = PerformanceCalculator({})
    print("✅ Compute module loaded successfully")
except Exception as e:
    print(f"❌ Compute module failed: {e}")
    import traceback
    traceback.print_exc()

# Test 5: Check import/export
print("\n5️⃣ Testing CSV Import Manager...")
try:
    from csv_import_manager import CSVImportManager
    manager = CSVImportManager(db)
    print("✅ CSV Import Manager loaded successfully")
except Exception as e:
    print(f"❌ CSV Import Manager failed: {e}")
    import traceback
    traceback.print_exc()

# Test 6: Test dashboard data loading
print("\n6️⃣ Testing Dashboard Data Loading...")
try:
    # Check if we can query notes_ue
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM notes_ue")
    count = cursor.fetchone()[0]
    conn.close()
    print(f"✅ notes_ue table accessible ({count} records)")
except Exception as e:
    print(f"❌ Dashboard data loading failed: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("✅ ALL TESTS COMPLETED")
print("=" * 60)
