"""Online SQLite backup (via the backup API, safe while app is running) and integrity-checked restore."""
import sqlite3, shutil, os, datetime

def backup_online(db_path: str, backup_dir: str = "backups") -> str:
    """Uses sqlite3's online backup API: consistent copy even while the app writes."""
    os.makedirs(backup_dir, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    dest_path = os.path.join(backup_dir, f"{os.path.splitext(os.path.basename(db_path))[0]}_{stamp}.db")
    src = sqlite3.connect(db_path)
    dst = sqlite3.connect(dest_path)
    try:
        with dst:
            src.backup(dst)
    finally:
        src.close()
        dst.close()
    return dest_path

def restore(backup_path: str, db_path: str) -> None:
    """Integrity-check the backup, then atomically replace the live database."""
    chk = sqlite3.connect(backup_path)
    try:
        result = chk.execute("PRAGMA integrity_check").fetchone()[0]
        if result != "ok":
            raise ValueError(f"Backup failed integrity check: {result}")
    finally:
        chk.close()
    shutil.copy2(backup_path, db_path + ".restore-tmp")
    os.replace(db_path + ".restore-tmp", db_path)

def list_backups(backup_dir: str = "backups"):
    return sorted(f for f in os.listdir(backup_dir) if f.endswith(".db")) if os.path.isdir(backup_dir) else []