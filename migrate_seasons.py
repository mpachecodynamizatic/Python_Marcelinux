"""
Script de migración para agregar tabla season_progress
Ejecuta este script UNA VEZ para crear la tabla de temporadas
"""
import sqlite3
import os

# Ruta a la base de datos
DB_PATH = os.path.join(os.path.dirname(__file__), 'instance', 'database.db')

def migrate():
    """Crear tabla season_progress"""

    if not os.path.exists(DB_PATH):
        print(f"[ERROR] Base de datos no encontrada en: {DB_PATH}")
        print("        Ejecuta app.py primero para crear la base de datos.")
        return

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Verificar si la tabla ya existe
        cursor.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table' AND name='season_progress'
        """)

        if cursor.fetchone():
            print("[OK] La tabla 'season_progress' ya existe en la base de datos.")
            print("     No es necesario migrar.")
            conn.close()
            return

        # Crear la tabla
        print("[INFO] Creando tabla 'season_progress'...")
        cursor.execute("""
            CREATE TABLE season_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content_id INTEGER NOT NULL,
                season_number INTEGER NOT NULL,
                episodes_watched INTEGER DEFAULT 0,
                total_episodes INTEGER NOT NULL,
                completed BOOLEAN DEFAULT 0,
                completed_at DATETIME,
                FOREIGN KEY (content_id) REFERENCES content (id) ON DELETE CASCADE,
                UNIQUE (content_id, season_number)
            )
        """)

        # Crear índices
        cursor.execute("""
            CREATE INDEX idx_content_season
            ON season_progress (content_id, season_number)
        """)

        conn.commit()
        conn.close()

        print("[OK] Migracion completada exitosamente!")
        print("     La tabla 'season_progress' ha sido creada.")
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
    print("MIGRACION DE BASE DE DATOS - Temporadas")
    print("=" * 60)
    print()

    migrate()

    print()
    print("=" * 60)
