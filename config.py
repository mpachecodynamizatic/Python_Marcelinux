import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Obtener ruta base del proyecto
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    """Configuración base de la aplicación"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'

    # Usar ruta absoluta para la base de datos
    db_path = os.path.join(BASE_DIR, 'instance', 'database.db')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or f'sqlite:///{db_path}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # API Keys para servicios externos
    TMDB_API_KEY = os.environ.get('TMDB_API_KEY')
    WATCHMODE_API_KEY = os.environ.get('WATCHMODE_API_KEY')
    OMDB_API_KEY = os.environ.get('OMDB_API_KEY')

    @staticmethod
    def validate_api_keys():
        """Validar que las API keys requeridas estén configuradas"""
        required_keys = ['TMDB_API_KEY', 'OMDB_API_KEY', 'WATCHMODE_API_KEY']
        missing = [key for key in required_keys if not os.environ.get(key)]

        if missing:
            print(f"⚠️  WARNING: API keys faltantes: {', '.join(missing)}")
            print("   Algunas funcionalidades pueden no funcionar correctamente.")
            return False
        return True

class DevelopmentConfig(Config):
    """Configuración para desarrollo"""
    DEBUG = True

class ProductionConfig(Config):
    """Configuración para producción"""
    DEBUG = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
