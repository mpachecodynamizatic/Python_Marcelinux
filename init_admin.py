"""
Script de inicializacion para crear usuario admin
Ejecuta este script UNA VEZ despues de migrate_auth.py para:
1. Crear usuario admin (username: admin, password: admin123)
2. Asignar todo el contenido existente al usuario admin
"""
import os
import sys

# Configurar paths antes de importar
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INSTANCE_PATH = os.path.join(BASE_DIR, 'instance')
if not os.path.exists(INSTANCE_PATH):
    os.makedirs(INSTANCE_PATH)

# Importar Flask app
from app import create_app
from models import db, User, Content

def init_admin():
    """Crear usuario admin y asignar contenido"""

    app = create_app()

    with app.app_context():
        print("[INFO] Verificando usuario admin...")

        # Verificar si ya existe el admin
        admin = User.query.filter_by(username='admin').first()

        if admin:
            print("[INFO] Usuario 'admin' ya existe.")
            print(f"       Email: {admin.email}")
            print(f"       Es admin: {admin.is_admin}")
        else:
            # Crear usuario admin
            print("[INFO] Creando usuario 'admin'...")
            admin = User(
                username='admin',
                email='admin@cinetracker.local',
                is_admin=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("[OK] Usuario 'admin' creado exitosamente!")
            print("     Username: admin")
            print("     Password: admin123")
            print("     Email: admin@cinetracker.local")

        print()

        # Asignar contenido sin usuario al admin
        print("[INFO] Verificando contenido sin asignar...")
        unassigned_content = Content.query.filter(
            (Content.user_id == None) | (Content.user_id == 0)
        ).all()

        if unassigned_content:
            print(f"[INFO] Encontrados {len(unassigned_content)} items sin asignar")
            print(f"       Asignando al usuario 'admin'...")

            for content in unassigned_content:
                content.user_id = admin.id

            db.session.commit()
            print(f"[OK] {len(unassigned_content)} items asignados al admin")
        else:
            print("[OK] No hay contenido sin asignar")

        print()

        # Resumen
        total_users = User.query.count()
        total_content = Content.query.count()
        admin_content = Content.query.filter_by(user_id=admin.id).count()

        print("=" * 60)
        print("[OK] Inicializacion completada!")
        print()
        print("RESUMEN:")
        print(f"  Total usuarios: {total_users}")
        print(f"  Total contenido: {total_content}")
        print(f"  Contenido de admin: {admin_content}")
        print()
        print("CREDENCIALES DE ACCESO:")
        print("  Usuario: admin")
        print("  Password: admin123")
        print()
        print("Ahora puedes ejecutar: python app.py")
        print("=" * 60)

if __name__ == '__main__':
    print("=" * 60)
    print("INICIALIZACION - Usuario Administrador")
    print("=" * 60)
    print()

    try:
        init_admin()
    except Exception as e:
        print(f"[ERROR] Error durante la inicializacion: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
