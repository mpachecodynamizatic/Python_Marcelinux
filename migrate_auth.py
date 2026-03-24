"""
Script de migracion para sistema de autenticacion
Ejecuta este script UNA VEZ para:
1. Agregar columnas password_hash e is_admin a tabla users
2. Agregar columna user_id a tabla content
"""
import sqlite3
import os

# Ruta a la base de datos
DB_PATH = os.path.join(os.path.dirname(__file__), 'instance', 'database.db')

def migrate():
    """Ejecutar migracion de autenticacion"""

    if not os.path.exists(DB_PATH):
        print(f"[ERROR] Base de datos no encontrada en: {DB_PATH}")
        print("        Ejecuta app.py primero para crear la base de datos.")
        return

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        print("[INFO] Iniciando migracion de autenticacion...")
        print()

        # ===== PASO 1: Actualizar tabla users =====
        print("[PASO 1] Actualizando tabla 'users'...")

        # Verificar columnas existentes
        cursor.execute("PRAGMA table_info(users)")
        columns = [col[1] for col in cursor.fetchall()]

        # Agregar password_hash si no existe
        if 'password_hash' not in columns:
            print("  -> Agregando columna 'password_hash'...")
            cursor.execute("ALTER TABLE users ADD COLUMN password_hash VARCHAR(256)")
            print("     [OK] Columna 'password_hash' agregada")
        else:
            print("  -> Columna 'password_hash' ya existe")

        # Agregar is_admin si no existe
        if 'is_admin' not in columns:
            print("  -> Agregando columna 'is_admin'...")
            cursor.execute("ALTER TABLE users ADD COLUMN is_admin BOOLEAN DEFAULT 0")
            print("     [OK] Columna 'is_admin' agregada")
        else:
            print("  -> Columna 'is_admin' ya existe")

        # Agregar created_at si no existe
        if 'created_at' not in columns:
            print("  -> Agregando columna 'created_at'...")
            cursor.execute("ALTER TABLE users ADD COLUMN created_at DATETIME DEFAULT CURRENT_TIMESTAMP")
            print("     [OK] Columna 'created_at' agregada")
        else:
            print("  -> Columna 'created_at' ya existe")

        print()

        # ===== PASO 2: Actualizar tabla content =====
        print("[PASO 2] Actualizando tabla 'content'...")

        # Verificar columnas existentes
        cursor.execute("PRAGMA table_info(content)")
        columns = [col[1] for col in cursor.fetchall()]

        # Agregar user_id si no existe
        if 'user_id' not in columns:
            print("  -> Agregando columna 'user_id'...")
            # Primero agregar la columna sin NOT NULL
            cursor.execute("ALTER TABLE content ADD COLUMN user_id INTEGER")
            print("     [OK] Columna 'user_id' agregada")
            print()
            print("  [INFO] IMPORTANTE: Ejecuta 'init_admin.py' para crear usuario admin")
            print("         y asignar contenido existente a ese usuario.")
        else:
            print("  -> Columna 'user_id' ya existe")

        print()

        # Commit cambios
        conn.commit()
        conn.close()

        print("=" * 60)
        print("[OK] Migracion completada exitosamente!")
        print()
        print("SIGUIENTE PASO:")
        print("  Ejecuta: python init_admin.py")
        print("  Para crear el usuario admin y asignar contenido existente")
        print("=" * 60)

    except sqlite3.Error as e:
        print(f"[ERROR] Error durante la migracion: {e}")
        if conn:
            conn.close()
    except Exception as e:
        print(f"[ERROR] Error inesperado: {e}")
        if conn:
            conn.close()

if __name__ == '__main__':
    print("=" * 60)
    print("MIGRACION DE BASE DE DATOS - Sistema de Autenticacion")
    print("=" * 60)
    print()

    migrate()
