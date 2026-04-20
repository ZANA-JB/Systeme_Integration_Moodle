with open(r'C:\Users\hp\projet_moodle_auto\dashboard.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
    
print(f"Nombre total de lignes: {len(lines)}")
print("\nDernières 10 lignes:")
print("=" * 60)
for i, line in enumerate(lines[-10:], start=len(lines)-9):
    print(f"{i:4d}: {line}", end='')
