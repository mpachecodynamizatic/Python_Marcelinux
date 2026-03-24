"""
Test de obtención de detalles de series
"""
from dotenv import load_dotenv
load_dotenv()

from services.tmdb_client import get_tmdb_client

print("=" * 60)
print("TEST: Obtener detalles de series")
print("=" * 60)

try:
    tmdb = get_tmdb_client()
    print("[OK] Cliente TMDb creado")

    # Test 1: Breaking Bad (serie muy conocida)
    print("\n--- Test 1: Breaking Bad ---")
    breaking_bad_id = 1396  # ID de Breaking Bad en TMDb
    details = tmdb.get_details(breaking_bad_id, 'tv')

    if details:
        print(f"[OK] Título: {details.get('title')}")
        print(f"    Media Type: {details.get('media_type')}")
        print(f"    Año: {details.get('year')}")
        print(f"    Runtime: {details.get('runtime')} min")
        print(f"    Rating: {details.get('rating')}")
        print(f"    Géneros: {details.get('genres')}")
        print(f"    IMDb ID: {details.get('imdb_id')}")
        print(f"    Cast: {details.get('cast')[:100]}...")
    else:
        print("[ERROR] No se pudieron obtener detalles")

    # Test 2: Game of Thrones
    print("\n--- Test 2: Game of Thrones ---")
    got_id = 1399
    details = tmdb.get_details(got_id, 'tv')

    if details:
        print(f"[OK] Título: {details.get('title')}")
        print(f"    Media Type: {details.get('media_type')}")
        print(f"    Año: {details.get('year')}")
        print(f"    Runtime: {details.get('runtime')} min")
        print(f"    Rating: {details.get('rating')}")
    else:
        print("[ERROR] No se pudieron obtener detalles")

    # Test 3: Película para comparar
    print("\n--- Test 3: Inception (película) ---")
    inception_id = 27205
    details = tmdb.get_details(inception_id, 'movie')

    if details:
        print(f"[OK] Título: {details.get('title')}")
        print(f"    Media Type: {details.get('media_type')}")
        print(f"    Año: {details.get('year')}")
        print(f"    Runtime: {details.get('runtime')} min")
        print(f"    Rating: {details.get('rating')}")
        print(f"    Director: {details.get('directors')}")
    else:
        print("[ERROR] No se pudieron obtener detalles")

except Exception as e:
    print(f"[ERROR FATAL] {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("FIN DEL TEST")
print("=" * 60)
