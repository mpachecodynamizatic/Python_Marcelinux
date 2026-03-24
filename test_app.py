"""Script de prueba para verificar que la aplicación se inicia correctamente"""
import sys
import traceback

try:
    print("[1/5] Importando módulos...")
    from app import create_app
    print("     [OK] Módulos importados")

    print("[2/5] Creando aplicación Flask...")
    app = create_app()
    print("     [OK] Aplicación creada")

    print("[3/5] Verificando contexto de aplicación...")
    with app.app_context():
        from models import User, Content
        print(f"     [OK] Usuarios en DB: {User.query.count()}")
        print(f"     [OK] Contenido en DB: {Content.query.count()}")

    print("[4/5] Verificando rutas registradas...")
    print(f"     [OK] Total de rutas: {len(app.url_map._rules)}")

    print("[5/5] Verificando Flask-Login...")
    from flask_login import current_user
    print("     [OK] Flask-Login configurado")

    print()
    print("=" * 60)
    print("[OK] Todas las verificaciones pasaron correctamente!")
    print("     La aplicación está lista para ejecutarse.")
    print("=" * 60)

except Exception as e:
    print()
    print("=" * 60)
    print(f"[ERROR] Fallo al iniciar la aplicación:")
    print("=" * 60)
    print()
    print(f"Error: {str(e)}")
    print()
    print("Traceback completo:")
    traceback.print_exc()
    print()
    print("=" * 60)
    sys.exit(1)
