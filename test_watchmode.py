"""
Script de prueba para verificar Watchmode API
"""
from dotenv import load_dotenv
load_dotenv()  # Cargar variables de entorno del .env

from services.watchmode_client import get_watchmode_client

print("=" * 60)
print("TEST: Watchmode API")
print("=" * 60)

try:
    client = get_watchmode_client()
    print("[OK] Cliente Watchmode creado correctamente")

    # Test 1: Buscar una película conocida
    print("\n--- Test 1: Buscar película 'The Matrix' ---")
    movie_results = client.search_title("The Matrix", type='movie')
    if movie_results:
        print(f"[OK] Encontrados {len(movie_results)} resultados")
        if len(movie_results) > 0:
            first = movie_results[0]
            print(f"    Primer resultado: {first.get('name')} (ID: {first.get('id')})")

            # Obtener fuentes de streaming
            print(f"\n    Obteniendo fuentes de streaming...")
            sources = client.get_streaming_sources(first.get('id'))
            if sources:
                print(f"    [OK] Encontradas {len(sources)} fuentes")
                for source in sources[:5]:  # Mostrar primeras 5
                    print(f"        - {source.get('name')} ({source.get('type')})")
            else:
                print(f"    [WARN] No se encontraron fuentes de streaming")
    else:
        print("[ERROR] No se encontraron resultados")

    # Test 2: Buscar una serie conocida
    print("\n--- Test 2: Buscar serie 'Breaking Bad' ---")
    tv_results = client.search_title("Breaking Bad", type='tv')
    if tv_results:
        print(f"[OK] Encontrados {len(tv_results)} resultados")
        if len(tv_results) > 0:
            first = tv_results[0]
            print(f"    Primer resultado: {first.get('name')} (ID: {first.get('id')})")

            # Obtener fuentes de streaming
            print(f"\n    Obteniendo fuentes de streaming...")
            sources = client.get_streaming_sources(first.get('id'))
            if sources:
                print(f"    [OK] Encontradas {len(sources)} fuentes")
                for source in sources[:5]:  # Mostrar primeras 5
                    print(f"        - {source.get('name')} ({source.get('type')})")
            else:
                print(f"    [WARN] No se encontraron fuentes de streaming")
    else:
        print("[ERROR] No se encontraron resultados")

    # Test 3: Método combinado
    print("\n--- Test 3: Método combinado get_availability_by_title ---")
    availability = client.get_availability_by_title("Inception", year=2010, type='movie', region='US')
    if availability:
        print(f"[OK] Título: {availability.get('title')}")
        print(f"    Año: {availability.get('year')}")
        print(f"    Fuentes: {len(availability.get('sources', []))}")
        for source in availability.get('sources', [])[:5]:
            print(f"        - {source.get('name')} ({source.get('type')}) - Region: {source.get('region')}")
    else:
        print("[ERROR] No se pudo obtener disponibilidad")

except Exception as e:
    print(f"[ERROR FATAL] {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("FIN DEL TEST")
print("=" * 60)
