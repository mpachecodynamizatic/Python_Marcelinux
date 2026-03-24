"""Script para actualizar las plataformas de streaming en contenidos existentes"""
import sys
import json
import time
from app import create_app
from models import db, Content
from services.tmdb_client import TMDbClient
from services.watchmode_client import WatchmodeClient

def update_providers():
    """Actualiza provider_summary para todos los contenidos que no lo tienen"""
    app = create_app()

    # Verificar que las APIs estén configuradas
    if not app.config.get('TMDB_API_KEY'):
        print("ERROR: TMDB_API_KEY no configurada")
        return

    if not app.config.get('WATCHMODE_API_KEY'):
        print("WARNING: WATCHMODE_API_KEY no configurada - no se podrán obtener plataformas")

    with app.app_context():
        # Obtener contenidos sin provider_summary o con array vacío
        contents = Content.query.filter(
            (Content.provider_summary == None) |
            (Content.provider_summary == '') |
            (Content.provider_summary == '[]')
        ).all()

        if not contents:
            print("[OK] No hay contenidos para actualizar")
            return

        print(f"[INFO] Encontrados {len(contents)} contenidos sin informacion de plataformas")
        print(f"[INFO] Esto puede tardar unos minutos...\n")

        # Inicializar clientes
        tmdb = TMDbClient(app.config['TMDB_API_KEY'])
        watchmode = None
        if app.config.get('WATCHMODE_API_KEY'):
            watchmode = WatchmodeClient(app.config['WATCHMODE_API_KEY'])

        updated = 0
        failed = 0

        for i, content in enumerate(contents, 1):
            try:
                print(f"[{i}/{len(contents)}] Procesando: {content.title}...", end=" ")

                # Obtener detalles de TMDb
                tmdb_details = tmdb.get_details(content.external_id, content.media_type)
                if not tmdb_details:
                    print("[ERROR] No se pudo obtener info de TMDb")
                    failed += 1
                    continue

                # Intentar obtener plataformas de Watchmode si está disponible
                providers = []
                if watchmode:
                    # Primero intentar con el título actual (español)
                    availability = watchmode.get_availability_by_title(
                        tmdb_details.get('title'),
                        tmdb_details.get('year'),
                        content.media_type,
                        region='ES'  # España
                    )

                    # Si no se encuentra, intentar con el título original (inglés)
                    if not availability or not availability.get('sources'):
                        original_title = tmdb_details.get('original_title')
                        if original_title and original_title != tmdb_details.get('title'):
                            availability = watchmode.get_availability_by_title(
                                original_title,
                                tmdb_details.get('year'),
                                content.media_type,
                                region='ES'
                            )

                    if availability and availability.get('sources'):
                        # Extraer nombres únicos de plataformas
                        providers = list(set([
                            s.get('name') for s in availability['sources']
                            if s.get('name')
                        ]))[:5]

                # Si no hay proveedores o Watchmode no está disponible, usar un placeholder
                if providers:
                    provider_summary = json.dumps([{'name': p} for p in providers])
                    print(f"[OK] {len(providers)} plataforma(s): {', '.join(providers)}")
                else:
                    # Guardar un array vacío en lugar de null
                    provider_summary = json.dumps([])
                    print("[WARN]  Sin plataformas disponibles")

                # Actualizar en base de datos
                content.provider_summary = provider_summary
                db.session.commit()

                updated += 1

                # Pequeña pausa para no saturar las APIs
                time.sleep(0.3)

            except Exception as e:
                print(f"[ERROR] Error: {str(e)}")
                failed += 1
                db.session.rollback()
                continue

        print("\n" + "="*60)
        print(f"[OK] Actualización completada:")
        print(f"  - Actualizados: {updated}")
        print(f"  - Fallidos: {failed}")
        print("="*60)

if __name__ == '__main__':
    try:
        update_providers()
    except KeyboardInterrupt:
        print("\n\n[WARN]  Proceso interrumpido por el usuario")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] Error fatal: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
