# Flask + SQLite Project

Proyecto Flask con SQLite inicializado automáticamente.

## Estructura del Proyecto

```
.
├── app.py              # Aplicación principal Flask
├── config.py           # Configuración de la aplicación
├── models.py           # Modelos de base de datos
├── requirements.txt    # Dependencias del proyecto
├── .env               # Variables de entorno (no subir a git)
├── templates/         # Plantillas HTML
│   ├── base.html
│   └── index.html
├── static/            # Archivos estáticos
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── main.js
│   └── img/
├── instance/          # Base de datos SQLite
└── venv/             # Entorno virtual
```

## Instalación

El proyecto ya está inicializado. Para activar el entorno virtual:

```cmd
venv\Scripts\activate
```

## Uso

1. Activar el entorno virtual (ver arriba)
2. Ejecutar la aplicación:

```cmd
python app.py
```

3. Abrir el navegador en: http://localhost:5000

## API Endpoints

- `GET /api/users` - Obtener todos los usuarios
- `POST /api/users` - Crear un nuevo usuario
- `GET /api/users/<id>` - Obtener un usuario específico
- `PUT /api/users/<id>` - Actualizar un usuario
- `DELETE /api/users/<id>` - Eliminar un usuario

## Dependencias

- Flask 3.0.0
- Flask-SQLAlchemy 3.1.1
- python-dotenv 1.0.0

## Notas

- La base de datos SQLite se crea automáticamente en `instance/database.db`
- Las variables de entorno se configuran en `.env`
- No subir el archivo `.env` ni la carpeta `instance/` a git
