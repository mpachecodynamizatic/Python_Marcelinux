# Script de Inicialización de Proyecto Flask + SQLite (Windows)

## Descripción

Script automatizado para crear un proyecto Flask completo con SQLite en Windows, incluyendo:

- ✅ Creación automática de entorno virtual
- ✅ Instalación de dependencias (Flask, SQLAlchemy)
- ✅ Estructura completa de proyecto
- ✅ Modelos de base de datos de ejemplo
- ✅ API REST funcional
- ✅ Frontend con HTML, CSS y JavaScript
- ✅ Configuración de desarrollo y producción
- ✅ Archivos .gitignore y .env configurados

## Versiones disponibles

### 1. Script Batch (.bat) - CMD/PowerShell
El más compatible, funciona en cualquier terminal de Windows.

### 2. Script PowerShell (.ps1) - Recomendado
Más moderno con colores y mejor formato de salida.

## Uso

### Opción 1: PowerShell (Recomendado)

```powershell
# Con nombre personalizado
.\init_flask_project.ps1 mi_proyecto

# Con nombre por defecto (flask_app)
.\init_flask_project.ps1
```

**Nota:** Si tienes problemas de permisos en PowerShell, ejecuta:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Opción 2: CMD con Batch

```cmd
REM Con nombre personalizado
init_flask_project.bat mi_proyecto

REM Con nombre por defecto (flask_app)
init_flask_project.bat
```

## Lo que hace el script

1. **Crea la estructura del proyecto:**
   ```
   mi_proyecto/
   ├── app.py              # Aplicación Flask principal
   ├── config.py           # Configuración
   ├── models.py           # Modelos SQLAlchemy
   ├── requirements.txt    # Dependencias
   ├── .env               # Variables de entorno
   ├── .gitignore         # Ignorar archivos en git
   ├── README.md          # Documentación del proyecto
   ├── templates/         # Plantillas HTML
   │   ├── base.html
   │   └── index.html
   ├── static/            # Archivos estáticos
   │   ├── css/style.css
   │   ├── js/main.js
   │   └── img/
   ├── instance/          # Base de datos SQLite
   └── venv/             # Entorno virtual Python
   ```

2. **Configura el entorno virtual:**
   - Crea el entorno virtual
   - Activa el entorno
   - Actualiza pip
   - Instala todas las dependencias

3. **Genera archivos de configuración:**
   - `.env` con secret key generada aleatoriamente
   - `config.py` con configuraciones de desarrollo y producción
   - `.gitignore` para proteger archivos sensibles

4. **Crea un modelo de ejemplo:**
   - Tabla `users` con campos: id, username, email, created_at
   - Métodos de serialización incluidos

5. **API REST funcional:**
   - `GET /api/users` - Listar usuarios
   - `POST /api/users` - Crear usuario
   - `GET /api/users/<id>` - Ver usuario
   - `PUT /api/users/<id>` - Actualizar usuario
   - `DELETE /api/users/<id>` - Eliminar usuario

6. **Frontend interactivo:**
   - Página principal con lista de usuarios
   - Formulario para agregar usuarios
   - Botones para eliminar usuarios
   - Estilos CSS modernos
   - JavaScript con fetch API

## Después de ejecutar el script

1. **Entrar al directorio del proyecto:**
   ```cmd
   cd mi_proyecto
   ```

2. **Activar el entorno virtual:**

   En PowerShell:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

   En CMD:
   ```cmd
   venv\Scripts\activate.bat
   ```

3. **Ejecutar la aplicación:**
   ```cmd
   python app.py
   ```

4. **Abrir en el navegador:**
   ```
   http://localhost:5000
   ```

## Requisitos previos

- Python 3.7 o superior instalado
- pip instalado
- Windows 10/11
- PowerShell 5.1 o superior (viene preinstalado en Windows 10/11)

## Características del proyecto generado

### Seguridad
- Secret key generada aleatoriamente
- Variables de entorno separadas
- .gitignore configurado para proteger datos sensibles

### Base de datos
- SQLite para desarrollo rápido
- SQLAlchemy ORM para gestión de datos
- Migrations preparadas para Flask-Migrate (opcional)

### Arquitectura
- Factory pattern en app.py
- Configuración modular
- Separación de concerns (modelos, vistas, configuración)

### Frontend
- Plantillas Jinja2
- CSS moderno y responsive
- JavaScript vanilla (sin dependencias)
- API REST consumida con fetch

## Personalización

Después de crear el proyecto, puedes:

1. **Agregar más modelos** en `models.py`
2. **Crear nuevas rutas** en `app.py`
3. **Agregar plantillas** en `templates/`
4. **Personalizar estilos** en `static/css/`
5. **Agregar funcionalidad JS** en `static/js/`

## Extensiones recomendadas

Para agregar más funcionalidad, considera instalar:

```bash
pip install Flask-Migrate      # Migraciones de base de datos
pip install Flask-Login        # Autenticación de usuarios
pip install Flask-WTF          # Formularios con validación
pip install Flask-CORS         # CORS para APIs
pip install Flask-Mail         # Envío de emails
```

## Soporte

Este script ha sido creado para facilitar el inicio rápido de proyectos Flask.
Para más información sobre Flask: https://flask.palletsprojects.com/

## Autor

Marcelinux - 2026

## Licencia

Libre para uso personal y comercial.
