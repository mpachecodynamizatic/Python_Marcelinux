"""
Script de migración para agregar campo personal_rating
Ejecuta este script UNA VEZ para actualizar tu base de datos existente
"""
import sqlite3
import os

# Ruta a la base de datos
DB_PATH = os.path.join(os.path.dirname(__file__), 'instance', 'database.db')

def migrate():
    """Agregar columna personal_rating a la tabla content"""

    if not os.path.exists(DB_PATH):
        print(f"[ERROR] Base de datos no encontrada en: {DB_PATH}")
        print("        Ejecuta app.py primero para crear la base de datos.")
        return

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Verificar si la columna ya existe
        cursor.execute("PRAGMA table_info(content)")
        columns = [col[1] for col in cursor.fetchall()]

        if 'personal_rating' in columns:
            print("[OK] La columna 'personal_rating' ya existe en la base de datos.")
            print("     No es necesario migrar.")
            conn.close()
            return

        # Agregar la columna
        print("[INFO] Agregando columna 'personal_rating' a la tabla 'content'...")
        cursor.execute("""
            ALTER TABLE content
            ADD COLUMN personal_rating FLOAT
        """)

        conn.commit()
        conn.close()

        print("[OK] Migracion completada exitosamente!")
        print("     La columna 'personal_rating' ha sido agregada.")
        print("")
        print("     Ahora puedes ejecutar: python app.py")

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
    print("MIGRACION DE BASE DE DATOS - CineTracker")
    print("=" * 60)
    print()

    migrate()

    print()
    print("=" * 60)
