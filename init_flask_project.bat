@echo off
REM Script de inicialización para proyecto Flask con SQLite
REM Autor: Marcelinux
REM Fecha: 2026-03-21

setlocal enabledelayedexpansion

echo ========================================
echo  Inicializando proyecto Flask + SQLite
echo ========================================
echo.

REM Nombre del proyecto (se puede pasar como argumento)
set "PROJECT_NAME=%~1"
if "%PROJECT_NAME%"=="" set "PROJECT_NAME=flask_app"
set "VENV_NAME=venv"

echo Nombre del proyecto: %PROJECT_NAME%
echo.

REM Crear entorno virtual si no existe
if not exist "%VENV_NAME%" (
    echo.
    echo [*] Creando entorno virtual...
    python -m venv "%VENV_NAME%"
    echo [OK] Entorno virtual creado
) else (
    echo [!] El entorno virtual ya existe
)

REM Activar entorno virtual
echo.
echo [*] Activando entorno virtual...
call "%VENV_NAME%\Scripts\activate.bat"

REM Actualizar pip
echo.
echo [*] Actualizando pip...
python -m pip install --upgrade pip --quiet

REM Crear requirements.txt
echo.
echo [*] Creando requirements.txt...
(
echo Flask==3.0.0
echo Flask-SQLAlchemy==3.1.1
echo python-dotenv==1.0.0
) > requirements.txt

REM Instalar dependencias
echo.
echo [*] Instalando dependencias...
pip install -r requirements.txt --quiet

REM Crear estructura de directorios
echo.
echo [*] Creando estructura de directorios...
if not exist "templates" mkdir templates
if not exist "static" mkdir static
if not exist "static\css" mkdir static\css
if not exist "static\js" mkdir static\js
if not exist "static\img" mkdir static\img
if not exist "instance" mkdir instance

REM Crear archivo .env con SECRET_KEY generada
echo.
echo [*] Creando archivo .env...
python -c "import secrets; print('FLASK_APP=app.py\nFLASK_ENV=development\nSECRET_KEY=' + secrets.token_hex(16) + '\nDATABASE_URL=sqlite:///instance/database.db')" > .env

REM Crear archivo .gitignore
echo.
echo [*] Creando .gitignore...
(
echo # Entorno virtual
echo venv/
echo env/
echo ENV/
echo.
echo # Variables de entorno
echo .env
echo.
echo # Base de datos
echo *.db
echo *.sqlite
echo *.sqlite3
echo instance/
echo.
echo # Python
echo __pycache__/
echo *.py[cod]
echo *$py.class
echo *.so
echo .Python
echo.
echo # IDE
echo .vscode/
echo .idea/
echo *.swp
echo *.swo
echo.
echo # OS
echo .DS_Store
echo Thumbs.db
) > .gitignore

REM Crear archivo config.py
echo.
echo [*] Creando config.py...
(
echo import os
echo from dotenv import load_dotenv
echo.
echo # Cargar variables de entorno
echo load_dotenv^(^)
echo.
echo class Config:
echo     """Configuración base de la aplicación"""
echo     SECRET_KEY = os.environ.get^('SECRET_KEY'^) or 'dev-secret-key-change-in-production'
echo     SQLALCHEMY_DATABASE_URI = os.environ.get^('DATABASE_URL'^) or 'sqlite:///instance/database.db'
echo     SQLALCHEMY_TRACK_MODIFICATIONS = False
echo.
echo class DevelopmentConfig^(Config^):
echo     """Configuración para desarrollo"""
echo     DEBUG = True
echo.
echo class ProductionConfig^(Config^):
echo     """Configuración para producción"""
echo     DEBUG = False
echo.
echo config = {
echo     'development': DevelopmentConfig,
echo     'production': ProductionConfig,
echo     'default': DevelopmentConfig
echo }
) > config.py

REM Crear archivo models.py
echo.
echo [*] Creando models.py...
(
echo from datetime import datetime
echo from flask_sqlalchemy import SQLAlchemy
echo.
echo db = SQLAlchemy^(^)
echo.
echo class User^(db.Model^):
echo     """Modelo de ejemplo: Usuario"""
echo     __tablename__ = 'users'
echo.
echo     id = db.Column^(db.Integer, primary_key=True^)
echo     username = db.Column^(db.String^(80^), unique=True, nullable=False^)
echo     email = db.Column^(db.String^(120^), unique=True, nullable=False^)
echo     created_at = db.Column^(db.DateTime, default=datetime.utcnow^)
echo.
echo     def __repr__^(self^):
echo         return f'<User {self.username}>'
echo.
echo     def to_dict^(self^):
echo         """Convertir el objeto a diccionario"""
echo         return {
echo             'id': self.id,
echo             'username': self.username,
echo             'email': self.email,
echo             'created_at': self.created_at.isoformat^(^)
echo         }
) > models.py

REM Crear archivo app.py
echo.
echo [*] Creando app.py...
(
echo from flask import Flask, render_template, jsonify, request
echo from config import config
echo from models import db, User
echo.
echo def create_app^(config_name='development'^):
echo     """Factory pattern para crear la aplicación Flask"""
echo     app = Flask^(__name__^)
echo     app.config.from_object^(config[config_name]^)
echo.
echo     # Inicializar extensiones
echo     db.init_app^(app^)
echo.
echo     # Crear tablas en la base de datos
echo     with app.app_context^(^):
echo         db.create_all^(^)
echo.
echo     # Rutas
echo     @app.route^('/''^)
echo     def index^(^):
echo         """Página principal"""
echo         return render_template^('index.html'^)
echo.
echo     @app.route^('/api/users', methods=['GET', 'POST']^)
echo     def users^(^):
echo         """API para gestionar usuarios"""
echo         if request.method == 'GET':
echo             users = User.query.all^(^)
echo             return jsonify^([user.to_dict^(^) for user in users]^)
echo.
echo         elif request.method == 'POST':
echo             data = request.get_json^(^)
echo             new_user = User^(
echo                 username=data.get^('username'^),
echo                 email=data.get^('email'^)
echo             ^)
echo             db.session.add^(new_user^)
echo             db.session.commit^(^)
echo             return jsonify^(new_user.to_dict^(^)^), 201
echo.
echo     @app.route^('/api/users/<int:user_id>', methods=['GET', 'PUT', 'DELETE']^)
echo     def user_detail^(user_id^):
echo         """API para gestionar un usuario específico"""
echo         user = User.query.get_or_404^(user_id^)
echo.
echo         if request.method == 'GET':
echo             return jsonify^(user.to_dict^(^)^)
echo.
echo         elif request.method == 'PUT':
echo             data = request.get_json^(^)
echo             user.username = data.get^('username', user.username^)
echo             user.email = data.get^('email', user.email^)
echo             db.session.commit^(^)
echo             return jsonify^(user.to_dict^(^)^)
echo.
echo         elif request.method == 'DELETE':
echo             db.session.delete^(user^)
echo             db.session.commit^(^)
echo             return '', 204
echo.
echo     return app
echo.
echo if __name__ == '__main__':
echo     app = create_app^(^)
echo     app.run^(debug=True^)
) > app.py

REM Crear templates
echo.
echo [*] Creando templates HTML...
(
echo ^<!DOCTYPE html^>
echo ^<html lang="es"^>
echo ^<head^>
echo     ^<meta charset="UTF-8"^>
echo     ^<meta name="viewport" content="width=device-width, initial-scale=1.0"^>
echo     ^<title^>{% block title %}Flask App{% endblock %}^</title^>
echo     ^<link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}"^>
echo ^</head^>
echo ^<body^>
echo     ^<header^>
echo         ^<nav^>
echo             ^<h1^>Flask + SQLite App^</h1^>
echo         ^</nav^>
echo     ^</header^>
echo.
echo     ^<main^>
echo         {% block content %}{% endblock %}
echo     ^</main^>
echo.
echo     ^<footer^>
echo         ^<p^>^&copy; 2026 Flask App - Marcelinux^</p^>
echo     ^</footer^>
echo.
echo     ^<script src="{{ url_for('static', filename='js/main.js') }}"^>^</script^>
echo ^</body^>
echo ^</html^>
) > templates\base.html

(
echo {% extends "base.html" %}
echo.
echo {% block title %}Inicio - Flask App{% endblock %}
echo.
echo {% block content %}
echo ^<div class="container"^>
echo     ^<h2^>Bienvenido a Flask + SQLite^</h2^>
echo     ^<p^>Esta es una aplicación de ejemplo con Flask y SQLite.^</p^>
echo.
echo     ^<section id="users-section"^>
echo         ^<h3^>Usuarios^</h3^>
echo         ^<div id="users-list"^>^</div^>
echo.
echo         ^<form id="add-user-form"^>
echo             ^<h4^>Agregar Usuario^</h4^>
echo             ^<input type="text" id="username" placeholder="Nombre de usuario" required^>
echo             ^<input type="email" id="email" placeholder="Email" required^>
echo             ^<button type="submit"^>Agregar^</button^>
echo         ^</form^>
echo     ^</section^>
echo ^</div^>
echo {% endblock %}
) > templates\index.html

REM Crear CSS
echo.
echo [*] Creando estilos CSS...
(
echo * {
echo     margin: 0;
echo     padding: 0;
echo     box-sizing: border-box;
echo }
echo.
echo body {
echo     font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
echo     line-height: 1.6;
echo     color: #333;
echo     background-color: #f4f4f4;
echo }
echo.
echo header {
echo     background-color: #007bff;
echo     color: white;
echo     padding: 1rem 0;
echo     box-shadow: 0 2px 5px rgba^(0,0,0,0.1^);
echo }
echo.
echo header nav {
echo     max-width: 1200px;
echo     margin: 0 auto;
echo     padding: 0 2rem;
echo }
echo.
echo header h1 {
echo     font-size: 1.5rem;
echo }
echo.
echo main {
echo     max-width: 1200px;
echo     margin: 2rem auto;
echo     padding: 0 2rem;
echo }
echo.
echo .container {
echo     background: white;
echo     padding: 2rem;
echo     border-radius: 8px;
echo     box-shadow: 0 2px 10px rgba^(0,0,0,0.1^);
echo }
echo.
echo h2 {
echo     color: #007bff;
echo     margin-bottom: 1rem;
echo }
echo.
echo #users-section {
echo     margin-top: 2rem;
echo }
echo.
echo #users-list {
echo     margin: 1rem 0;
echo }
echo.
echo .user-item {
echo     background: #f8f9fa;
echo     padding: 1rem;
echo     margin: 0.5rem 0;
echo     border-radius: 5px;
echo     display: flex;
echo     justify-content: space-between;
echo     align-items: center;
echo }
echo.
echo form {
echo     margin-top: 2rem;
echo     padding: 1.5rem;
echo     background: #f8f9fa;
echo     border-radius: 5px;
echo }
echo.
echo form h4 {
echo     margin-bottom: 1rem;
echo }
echo.
echo input {
echo     width: 100%%;
echo     padding: 0.5rem;
echo     margin: 0.5rem 0;
echo     border: 1px solid #ddd;
echo     border-radius: 4px;
echo     font-size: 1rem;
echo }
echo.
echo button {
echo     background-color: #007bff;
echo     color: white;
echo     padding: 0.5rem 1.5rem;
echo     border: none;
echo     border-radius: 4px;
echo     cursor: pointer;
echo     font-size: 1rem;
echo     margin-top: 0.5rem;
echo }
echo.
echo button:hover {
echo     background-color: #0056b3;
echo }
echo.
echo .delete-btn {
echo     background-color: #dc3545;
echo     padding: 0.3rem 1rem;
echo }
echo.
echo .delete-btn:hover {
echo     background-color: #c82333;
echo }
echo.
echo footer {
echo     text-align: center;
echo     padding: 2rem 0;
echo     color: #666;
echo }
) > static\css\style.css

REM Crear JavaScript
echo.
echo [*] Creando JavaScript...
(
echo // Cargar usuarios al cargar la página
echo document.addEventListener^('DOMContentLoaded', ^(^) =^> {
echo     loadUsers^(^);
echo.
echo     // Manejar el formulario de agregar usuario
echo     document.getElementById^('add-user-form'^).addEventListener^('submit', addUser^);
echo }^);
echo.
echo // Cargar lista de usuarios
echo async function loadUsers^(^) {
echo     try {
echo         const response = await fetch^('/api/users'^);
echo         const users = await response.json^(^);
echo.
echo         const usersList = document.getElementById^('users-list'^);
echo         usersList.innerHTML = '';
echo.
echo         if ^(users.length === 0^) {
echo             usersList.innerHTML = '^<p^>No hay usuarios registrados.^</p^>';
echo             return;
echo         }
echo.
echo         users.forEach^(user =^> {
echo             const userDiv = document.createElement^('div'^);
echo             userDiv.className = 'user-item';
echo             userDiv.innerHTML = `
echo                 ^<div^>
echo                     ^<strong^>${user.username}^</strong^> - ${user.email}
echo                     ^<br^>^<small^>Creado: ${new Date^(user.created_at^).toLocaleString^(^)}^</small^>
echo                 ^</div^>
echo                 ^<button class="delete-btn" onclick="deleteUser^(${user.id}^)"^>Eliminar^</button^>
echo             `;
echo             usersList.appendChild^(userDiv^);
echo         }^);
echo     } catch ^(error^) {
echo         console.error^('Error al cargar usuarios:', error^);
echo     }
echo }
echo.
echo // Agregar nuevo usuario
echo async function addUser^(e^) {
echo     e.preventDefault^(^);
echo.
echo     const username = document.getElementById^('username'^).value;
echo     const email = document.getElementById^('email'^).value;
echo.
echo     try {
echo         const response = await fetch^('/api/users', {
echo             method: 'POST',
echo             headers: {
echo                 'Content-Type': 'application/json'
echo             },
echo             body: JSON.stringify^({ username, email }^)
echo         }^);
echo.
echo         if ^(response.ok^) {
echo             document.getElementById^('add-user-form'^).reset^(^);
echo             loadUsers^(^);
echo         } else {
echo             alert^('Error al agregar usuario'^);
echo         }
echo     } catch ^(error^) {
echo         console.error^('Error:', error^);
echo         alert^('Error al agregar usuario'^);
echo     }
echo }
echo.
echo // Eliminar usuario
echo async function deleteUser^(userId^) {
echo     if ^(!confirm^('¿Estás seguro de eliminar este usuario?'^)^) {
echo         return;
echo     }
echo.
echo     try {
echo         const response = await fetch^(`/api/users/${userId}`, {
echo             method: 'DELETE'
echo         }^);
echo.
echo         if ^(response.ok^) {
echo             loadUsers^(^);
echo         } else {
echo             alert^('Error al eliminar usuario'^);
echo         }
echo     } catch ^(error^) {
echo         console.error^('Error:', error^);
echo         alert^('Error al eliminar usuario'^);
echo     }
echo }
) > static\js\main.js

REM Crear README.md
echo.
echo [*] Creando README.md...
(
echo # Flask + SQLite Project
echo.
echo Proyecto Flask con SQLite inicializado automáticamente.
echo.
echo ## Estructura del Proyecto
echo.
echo ```
echo .
echo ├── app.py              # Aplicación principal Flask
echo ├── config.py           # Configuración de la aplicación
echo ├── models.py           # Modelos de base de datos
echo ├── requirements.txt    # Dependencias del proyecto
echo ├── .env               # Variables de entorno ^(no subir a git^)
echo ├── templates/         # Plantillas HTML
echo │   ├── base.html
echo │   └── index.html
echo ├── static/            # Archivos estáticos
echo │   ├── css/
echo │   │   └── style.css
echo │   ├── js/
echo │   │   └── main.js
echo │   └── img/
echo ├── instance/          # Base de datos SQLite
echo └── venv/             # Entorno virtual
echo ```
echo.
echo ## Instalación
echo.
echo El proyecto ya está inicializado. Para activar el entorno virtual:
echo.
echo ```cmd
echo venv\Scripts\activate
echo ```
echo.
echo ## Uso
echo.
echo 1. Activar el entorno virtual ^(ver arriba^)
echo 2. Ejecutar la aplicación:
echo.
echo ```cmd
echo python app.py
echo ```
echo.
echo 3. Abrir el navegador en: http://localhost:5000
echo.
echo ## API Endpoints
echo.
echo - `GET /api/users` - Obtener todos los usuarios
echo - `POST /api/users` - Crear un nuevo usuario
echo - `GET /api/users/^<id^>` - Obtener un usuario específico
echo - `PUT /api/users/^<id^>` - Actualizar un usuario
echo - `DELETE /api/users/^<id^>` - Eliminar un usuario
echo.
echo ## Dependencias
echo.
echo - Flask 3.0.0
echo - Flask-SQLAlchemy 3.1.1
echo - python-dotenv 1.0.0
echo.
echo ## Notas
echo.
echo - La base de datos SQLite se crea automáticamente en `instance/database.db`
echo - Las variables de entorno se configuran en `.env`
echo - No subir el archivo `.env` ni la carpeta `instance/` a git
) > README.md

echo.
echo ========================================
echo  PROYECTO CREADO EXITOSAMENTE!
echo ========================================
echo.
echo Directorio del proyecto: %PROJECT_NAME%
echo.
echo Para comenzar a trabajar:
echo   1. cd %PROJECT_NAME%
echo   2. venv\Scripts\activate
echo   3. python app.py
echo.
echo La aplicación estará disponible en: http://localhost:5000
echo.
echo Lee el archivo README.md para más información
echo.
pause
