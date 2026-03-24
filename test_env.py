"""
Test de variables de entorno
"""
import os
print("=" * 60)
print("TEST: Variables de Entorno ANTES de load_dotenv")
print("=" * 60)
print(f"TMDB_API_KEY: {os.environ.get('TMDB_API_KEY', 'NO CONFIGURADA')}")
print(f"OMDB_API_KEY: {os.environ.get('OMDB_API_KEY', 'NO CONFIGURADA')}")
print(f"WATCHMODE_API_KEY: {os.environ.get('WATCHMODE_API_KEY', 'NO CONFIGURADA')}")

print("\n" + "=" * 60)
print("Cargando .env con dotenv...")
print("=" * 60)
from dotenv import load_dotenv
load_dotenv()

print("\n" + "=" * 60)
print("TEST: Variables de Entorno DESPUÉS de load_dotenv")
print("=" * 60)
print(f"TMDB_API_KEY: {os.environ.get('TMDB_API_KEY', 'NO CONFIGURADA')}")
print(f"OMDB_API_KEY: {os.environ.get('OMDB_API_KEY', 'NO CONFIGURADA')}")
print(f"WATCHMODE_API_KEY: {os.environ.get('WATCHMODE_API_KEY', 'NO CONFIGURADA')}")

print("\n" + "=" * 60)
print("TEST: Importando config")
print("=" * 60)
from config import Config
print(f"Config.TMDB_API_KEY: {Config.TMDB_API_KEY}")
print(f"Config.OMDB_API_KEY: {Config.OMDB_API_KEY}")
print(f"Config.WATCHMODE_API_KEY: {Config.WATCHMODE_API_KEY}")

print("\n" + "=" * 60)
print("TEST: Creando clientes")
print("=" * 60)
try:
    from services.tmdb_client import get_tmdb_client
    tmdb = get_tmdb_client()
    print("[OK] TMDb client creado")
except Exception as e:
    print(f"[ERROR] TMDb client: {e}")

try:
    from services.omdb_client import get_omdb_client
    omdb = get_omdb_client()
    print("[OK] OMDb client creado")
except Exception as e:
    print(f"[ERROR] OMDb client: {e}")

try:
    from services.watchmode_client import get_watchmode_client
    watchmode = get_watchmode_client()
    print("[OK] Watchmode client creado")
except Exception as e:
    print(f"[ERROR] Watchmode client: {e}")
