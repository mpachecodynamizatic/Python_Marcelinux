import os
from config import Config

print("=" * 50)
print("DEBUG: Verificación de Base de Datos")
print("=" * 50)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
print(f"BASE_DIR: {BASE_DIR}")

INSTANCE_PATH = os.path.join(BASE_DIR, 'instance')
print(f"INSTANCE_PATH: {INSTANCE_PATH}")
print(f"¿Existe instance/?: {os.path.exists(INSTANCE_PATH)}")

if not os.path.exists(INSTANCE_PATH):
    os.makedirs(INSTANCE_PATH)
    print(f"✓ Carpeta creada")

db_uri = Config.SQLALCHEMY_DATABASE_URI
print(f"\nDATABASE_URI: {db_uri}")

# Extraer la ruta del archivo de la URI
if db_uri.startswith('sqlite:///'):
    db_file_path = db_uri.replace('sqlite:///', '')
    print(f"Ruta del archivo DB: {db_file_path}")
    print(f"¿Existe el archivo?: {os.path.exists(db_file_path)}")

    # Verificar el directorio padre
    parent_dir = os.path.dirname(db_file_path)
    print(f"Directorio padre: {parent_dir}")
    print(f"¿Existe el directorio padre?: {os.path.exists(parent_dir)}")

    # Intentar crear el archivo manualmente
    try:
        import sqlite3
        conn = sqlite3.connect(db_file_path)
        conn.close()
        print(f"✓ SQLite puede crear el archivo directamente")
        print(f"✓ Archivo creado en: {db_file_path}")
    except Exception as e:
        print(f"✗ Error al crear archivo: {e}")
