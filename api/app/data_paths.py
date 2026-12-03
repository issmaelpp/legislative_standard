"""Ubicaciones únicas de los datos del repositorio, independientes del cwd."""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / 'data'
SOURCES_DIR = DATA_DIR / 'sources'
PUBLIC_DIR = DATA_DIR / 'public'
SCHEMAS_DIR = DATA_DIR / 'schemas'
DATABASE_DIR = DATA_DIR / 'database'
BACKUPS_DIR = DATA_DIR / 'backups'
REPORTS_DIR = DATA_DIR / 'reports'
STATIC_DIR = DATA_DIR / 'static'
SQLITE_PATH = DATABASE_DIR / 'legislative_standard.db'
