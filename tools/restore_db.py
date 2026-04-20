import shutil, pathlib, sys
p = pathlib.Path('data')
current = p / 'resultats.db'
backup_source = p / 'resultats_backup_before_fix_20251115145420.db'
if not backup_source.exists():
    print('Backup source not found:', backup_source)
    sys.exit(2)
# create a timestamped backup of current
if current.exists():
    dst = p / ('resultats.db.bak_before_restore')
    shutil.copy2(current, dst)
    print('Preserved current DB to', dst)
# copy the good backup into place
shutil.copy2(backup_source, current)
print('Restored', backup_source.name, '->', current.name)
print('New file size:', current.stat().st_size)
