"""
Script para inicializar la base de datos
"""
import os
from app import create_app
from models import db

# Crear directorio instance si no existe
os.makedirs('instance', exist_ok=True)

# Crear app y tablas
app = create_app()

with app.app_context():
    # Crear todas las tablas
    db.create_all()
    print("✅ Tablas creadas correctamente")

    # Mostrar tablas creadas
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    tables = inspector.get_table_names()
    print(f"\n📋 Tablas en la base de datos: {', '.join(tables)}")

    # Mostrar columnas de la tabla content
    if 'content' in tables:
        columns = inspector.get_columns('content')
        print(f"\n📊 Columnas en la tabla 'content':")
        for col in columns:
            print(f"   - {col['name']}: {col['type']}")
