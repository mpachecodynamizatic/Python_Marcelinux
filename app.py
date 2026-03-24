from flask import Flask, render_template, jsonify, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from datetime import datetime
from functools import wraps
import json
import os

# IMPORTANTE: Crear directorio instance/ ANTES de importar config
# porque config.py ya define la ruta de la base de datos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INSTANCE_PATH = os.path.join(BASE_DIR, 'instance')
if not os.path.exists(INSTANCE_PATH):
    os.makedirs(INSTANCE_PATH)
    print(f"[OK] Carpeta 'instance/' creada en: {INSTANCE_PATH}")

from config import config
from models import db, User, Content, SeasonProgress

# Decorador personalizado para rutas de admin
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Debes iniciar sesión para acceder.', 'warning')
            return redirect(url_for('login'))
        if not current_user.is_admin:
            flash('No tienes permisos de administrador.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

def create_app(config_name='development'):
    """Factory pattern para crear la aplicación Flask"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Inicializar extensiones
    db.init_app(app)

    # Inicializar Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message = 'Por favor inicia sesión para acceder a esta página.'
    login_manager.login_message_category = 'info'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Crear tablas si no existen
    with app.app_context():
        db.create_all()
        print("[OK] Base de datos inicializada correctamente")

    # Importar servicios
    from services.tmdb_client import get_tmdb_client
    from services.omdb_client import get_omdb_client
    from services.watchmode_client import get_watchmode_client

    # ===== RUTAS DE AUTENTICACIÓN =====

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        """Login de usuario"""
        if current_user.is_authenticated:
            return redirect(url_for('index'))

        if request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')
            remember = request.form.get('remember', False)

            user = User.query.filter_by(username=username).first()

            if user and user.check_password(password):
                login_user(user, remember=remember)
                flash(f'Bienvenido {user.username}!', 'success')

                # Redirigir a la página solicitada o al index
                next_page = request.args.get('next')
                return redirect(next_page) if next_page else redirect(url_for('index'))
            else:
                flash('Usuario o contraseña incorrectos', 'danger')

        return render_template('login.html')

    @app.route('/logout')
    @login_required
    def logout():
        """Logout de usuario"""
        logout_user()
        flash('Has cerrado sesión correctamente', 'info')
        return redirect(url_for('login'))

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        """Registro de nuevo usuario"""
        if current_user.is_authenticated:
            return redirect(url_for('index'))

        if request.method == 'POST':
            username = request.form.get('username')
            email = request.form.get('email')
            password = request.form.get('password')
            password2 = request.form.get('password2')

            # Validaciones
            if password != password2:
                flash('Las contraseñas no coinciden', 'danger')
                return render_template('register.html')

            if User.query.filter_by(username=username).first():
                flash('El nombre de usuario ya existe', 'danger')
                return render_template('register.html')

            if User.query.filter_by(email=email).first():
                flash('El email ya está registrado', 'danger')
                return render_template('register.html')

            # Crear usuario
            try:
                user = User(username=username, email=email)
                user.set_password(password)
                db.session.add(user)
                db.session.commit()

                flash('Cuenta creada exitosamente! Ya puedes iniciar sesión.', 'success')
                return redirect(url_for('login'))

            except Exception as e:
                db.session.rollback()
                flash(f'Error al crear la cuenta: {str(e)}', 'danger')
                return render_template('register.html')

        return render_template('register.html')

    # ===== RUTAS DE ADMINISTRACIÓN =====

    @app.route('/admin/users')
    @admin_required
    def admin_users():
        """Panel de administración de usuarios"""
        users = User.query.order_by(User.created_at.desc()).all()
        total_content = Content.query.count()
        return render_template('admin_users.html', users=users, total_content=total_content)

    @app.route('/admin/users/<int:user_id>/delete', methods=['POST'])
    @admin_required
    def admin_delete_user(user_id):
        """Eliminar usuario (solo admin)"""
        user = User.query.get_or_404(user_id)

        # No permitir eliminar al propio admin
        if user.is_admin:
            flash('No puedes eliminar una cuenta de administrador', 'danger')
            return redirect(url_for('admin_users'))

        try:
            db.session.delete(user)
            db.session.commit()
            flash(f'Usuario {user.username} eliminado correctamente', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error al eliminar usuario: {str(e)}', 'danger')

        return redirect(url_for('admin_users'))

    @app.route('/admin/users/create', methods=['GET', 'POST'])
    @admin_required
    def admin_create_user():
        """Crear nuevo usuario (solo admin)"""
        if request.method == 'POST':
            username = request.form.get('username')
            email = request.form.get('email')
            password = request.form.get('password')
            password2 = request.form.get('password2')
            is_admin = request.form.get('is_admin') == 'on'

            # Validaciones
            if password != password2:
                flash('Las contraseñas no coinciden', 'danger')
                return render_template('admin_create_user.html')

            if User.query.filter_by(username=username).first():
                flash('El nombre de usuario ya existe', 'danger')
                return render_template('admin_create_user.html')

            if User.query.filter_by(email=email).first():
                flash('El email ya está registrado', 'danger')
                return render_template('admin_create_user.html')

            # Crear usuario
            try:
                user = User(username=username, email=email, is_admin=is_admin)
                user.set_password(password)
                db.session.add(user)
                db.session.commit()

                flash(f'Usuario {username} creado exitosamente!', 'success')
                return redirect(url_for('admin_users'))

            except Exception as e:
                db.session.rollback()
                flash(f'Error al crear usuario: {str(e)}', 'danger')
                return render_template('admin_create_user.html')

        return render_template('admin_create_user.html')

    @app.route('/admin/users/<int:user_id>/edit', methods=['GET', 'POST'])
    @admin_required
    def admin_edit_user(user_id):
        """Editar usuario (solo admin)"""
        user = User.query.get_or_404(user_id)

        if request.method == 'POST':
            username = request.form.get('username')
            email = request.form.get('email')
            password = request.form.get('password')
            password2 = request.form.get('password2')
            is_admin = request.form.get('is_admin') == 'on'

            # Validar que el username no esté en uso por otro usuario
            existing_user = User.query.filter_by(username=username).first()
            if existing_user and existing_user.id != user_id:
                flash('El nombre de usuario ya está en uso', 'danger')
                return render_template('admin_edit_user.html', user=user)

            # Validar que el email no esté en uso por otro usuario
            existing_email = User.query.filter_by(email=email).first()
            if existing_email and existing_email.id != user_id:
                flash('El email ya está en uso', 'danger')
                return render_template('admin_edit_user.html', user=user)

            # Validar contraseñas si se proporcionan
            if password:
                if password != password2:
                    flash('Las contraseñas no coinciden', 'danger')
                    return render_template('admin_edit_user.html', user=user)
                user.set_password(password)

            # Actualizar datos
            try:
                user.username = username
                user.email = email
                user.is_admin = is_admin
                db.session.commit()

                flash(f'Usuario {username} actualizado correctamente', 'success')
                return redirect(url_for('admin_users'))

            except Exception as e:
                db.session.rollback()
                flash(f'Error al actualizar usuario: {str(e)}', 'danger')
                return render_template('admin_edit_user.html', user=user)

        return render_template('admin_edit_user.html', user=user)

    @app.route('/admin/export')
    @admin_required
    def admin_export_data():
        """Exportar todos los datos de usuarios y contenidos a JSON"""
        try:
            import json
            from datetime import datetime

            # Obtener todos los usuarios (sin incluir contraseñas)
            users_data = []
            for user in User.query.all():
                users_data.append({
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'is_admin': user.is_admin,
                    'created_at': user.created_at.isoformat() if user.created_at else None
                })

            # Obtener todo el contenido
            contents_data = []
            for content in Content.query.all():
                contents_data.append({
                    'user_id': content.user_id,
                    'external_id': content.external_id,
                    'title': content.title,
                    'media_type': content.media_type,
                    'status': content.status,
                    'added_at': content.added_at.isoformat() if content.added_at else None,
                    'watched_at': content.watched_at.isoformat() if content.watched_at else None,
                    'poster_url': content.poster_url,
                    'year': content.year,
                    'overview': content.overview,
                    'rating': content.rating,
                    'genre': content.genre,
                    'provider_summary': content.provider_summary,
                    'personal_rating': content.personal_rating
                })

            # Crear estructura de exportación
            export_data = {
                'version': '1.0',
                'exported_at': datetime.utcnow().isoformat(),
                'exported_by': current_user.username,
                'users': users_data,
                'contents': contents_data
            }

            # Crear respuesta JSON como descarga
            json_str = json.dumps(export_data, indent=2, ensure_ascii=False)

            response = app.make_response(json_str)
            response.headers['Content-Type'] = 'application/json'
            response.headers['Content-Disposition'] = f'attachment; filename=cinetracker_backup_{datetime.utcnow().strftime("%Y%m%d_%H%M%S")}.json'

            return response

        except Exception as e:
            flash(f'Error al exportar datos: {str(e)}', 'danger')
            return redirect(url_for('admin_users'))

    @app.route('/admin/import', methods=['POST'])
    @admin_required
    def admin_import_data():
        """Importar datos desde archivo JSON"""
        try:
            import json
            from datetime import datetime

            # Verificar que se subió un archivo
            if 'import_file' not in request.files:
                flash('No se seleccionó ningún archivo', 'danger')
                return redirect(url_for('admin_users'))

            file = request.files['import_file']

            if file.filename == '':
                flash('No se seleccionó ningún archivo', 'danger')
                return redirect(url_for('admin_users'))

            # Leer y parsear JSON
            try:
                data = json.load(file)
            except json.JSONDecodeError:
                flash('Archivo JSON inválido', 'danger')
                return redirect(url_for('admin_users'))

            # Validar estructura
            if 'version' not in data or 'users' not in data or 'contents' not in data:
                flash('Estructura de archivo inválida', 'danger')
                return redirect(url_for('admin_users'))

            # Opción de importación
            import_mode = request.form.get('import_mode', 'merge')  # 'merge' o 'replace'

            users_created = 0
            users_updated = 0
            contents_created = 0
            contents_skipped = 0

            # Mapeo de IDs antiguos a nuevos (para mantener relaciones)
            user_id_map = {}

            # Importar usuarios
            for user_data in data['users']:
                old_user_id = user_data['id']
                username = user_data['username']

                # Buscar si el usuario ya existe
                existing_user = User.query.filter_by(username=username).first()

                if existing_user:
                    user_id_map[old_user_id] = existing_user.id
                    # Actualizar email si es diferente
                    if existing_user.email != user_data['email']:
                        existing_user.email = user_data['email']
                        users_updated += 1
                else:
                    # Crear nuevo usuario con contraseña temporal
                    new_user = User(
                        username=username,
                        email=user_data['email'],
                        is_admin=user_data.get('is_admin', False)
                    )
                    new_user.set_password(f'temp{username}123')  # Contraseña temporal
                    db.session.add(new_user)
                    db.session.flush()  # Para obtener el ID
                    user_id_map[old_user_id] = new_user.id
                    users_created += 1

            # Importar contenidos
            for content_data in data['contents']:
                old_user_id = content_data['user_id']
                new_user_id = user_id_map.get(old_user_id)

                if not new_user_id:
                    contents_skipped += 1
                    continue

                # Verificar si el contenido ya existe para este usuario
                existing_content = Content.query.filter_by(
                    user_id=new_user_id,
                    external_id=content_data['external_id'],
                    media_type=content_data['media_type']
                ).first()

                if existing_content:
                    # Ya existe, skip
                    contents_skipped += 1
                    continue

                # Crear nuevo contenido
                new_content = Content(
                    user_id=new_user_id,
                    external_id=content_data['external_id'],
                    title=content_data['title'],
                    media_type=content_data['media_type'],
                    status=content_data['status'],
                    poster_url=content_data.get('poster_url'),
                    year=content_data.get('year'),
                    overview=content_data.get('overview'),
                    rating=content_data.get('rating'),
                    genre=content_data.get('genre'),
                    provider_summary=content_data.get('provider_summary'),
                    personal_rating=content_data.get('personal_rating')
                )

                # Parsear fechas
                if content_data.get('added_at'):
                    try:
                        new_content.added_at = datetime.fromisoformat(content_data['added_at'])
                    except:
                        pass

                if content_data.get('watched_at'):
                    try:
                        new_content.watched_at = datetime.fromisoformat(content_data['watched_at'])
                    except:
                        pass

                db.session.add(new_content)
                contents_created += 1

            # Guardar cambios
            db.session.commit()

            # Mensaje de éxito
            message = f'Importación completada: '
            message += f'{users_created} usuarios creados, '
            message += f'{users_updated} usuarios actualizados, '
            message += f'{contents_created} contenidos importados'
            if contents_skipped > 0:
                message += f', {contents_skipped} contenidos omitidos (duplicados)'

            flash(message, 'success')

            if users_created > 0:
                flash(f'IMPORTANTE: Los nuevos usuarios tienen contraseña temporal "tempUSERNAME123"', 'warning')

        except Exception as e:
            db.session.rollback()
            flash(f'Error al importar datos: {str(e)}', 'danger')

        return redirect(url_for('admin_users'))

    # ===== RUTAS DE PÁGINA (HTML) =====

    @app.route('/')
    @login_required
    def index():
        """Página principal con listas Pendientes/Vistas"""
        return render_template('index.html')

    @app.route('/search')
    @login_required
    def search_page():
        """Página de búsqueda"""
        return render_template('search.html')

    @app.route('/detail/<external_id>/<media_type>')
    @login_required
    def detail_page(external_id, media_type):
        """Página de detalle de contenido"""
        try:
            tmdb = get_tmdb_client()
            content_data = tmdb.get_details(external_id, media_type)

            if not content_data:
                return render_template('error.html', message="No se pudo obtener información del contenido"), 404

            # Enriquecer con datos de OMDb si tenemos IMDb ID
            imdb_id = content_data.get('imdb_id')
            if imdb_id:
                try:
                    omdb = get_omdb_client()
                    omdb_data = omdb.get_by_imdb_id(imdb_id)
                    if omdb_data:
                        # Agregar ratings adicionales si no están en TMDb
                        if not content_data.get('ratings'):
                            content_data['ratings'] = omdb_data.get('ratings', {})
                        # Agregar información complementaria
                        content_data['awards'] = omdb_data.get('awards')
                        content_data['box_office'] = omdb_data.get('box_office')
                except Exception as e:
                    print(f"Error obteniendo datos de OMDb: {e}")

            # Obtener fuentes de streaming de Watchmode
            content_data['streaming_sources'] = []
            try:
                # Preferir título original para mejor coincidencia en Watchmode
                search_title = content_data.get('original_title') or content_data.get('title')
                watchmode = get_watchmode_client()
                availability = watchmode.get_availability_by_title(
                    search_title,
                    year=content_data.get('year'),
                    type=media_type,
                    region='US'
                )
                if availability and availability.get('sources'):
                    content_data['streaming_sources'] = availability['sources']
            except Exception as e:
                print(f"Error obteniendo datos de Watchmode: {e}")

            # Verificar si está en biblioteca del usuario actual
            in_library = Content.query.filter_by(
                external_id=external_id,
                user_id=current_user.id
            ).first()

            return render_template('detail.html',
                                content=content_data,
                                in_library=in_library)

        except Exception as e:
            return render_template('error.html', message=str(e)), 500

    # ===== API RUTAS DE BIBLIOTECA =====

    @app.route('/api/content', methods=['GET'])
    @login_required
    def get_content():
        """Obtener contenido filtrado por status del usuario actual"""
        status = request.args.get('status', 'pending')

        if status not in ['pending', 'watched']:
            return jsonify({'error': 'Status inválido'}), 400

        contents = Content.query.filter_by(
            status=status,
            user_id=current_user.id
        ).order_by(Content.added_at.desc()).all()

        return jsonify([content.to_dict() for content in contents])

    @app.route('/api/content', methods=['POST'])
    @login_required
    def add_content():
        """Agregar nuevo contenido a la biblioteca del usuario actual"""
        data = request.get_json()

        # Validar campos requeridos
        required = ['external_id', 'media_type', 'title']
        if not all(field in data for field in required):
            return jsonify({'error': 'Faltan campos requeridos'}), 400

        # Verificar duplicados en la biblioteca del usuario
        existing = Content.query.filter_by(
            external_id=data['external_id'],
            user_id=current_user.id
        ).first()

        if existing:
            return jsonify({'error': 'El contenido ya está en tu biblioteca'}), 409

        # Crear nuevo contenido
        try:
            content = Content(
                user_id=current_user.id,
                external_id=data['external_id'],
                media_type=data['media_type'],
                title=data['title'],
                poster_url=data.get('poster_url'),
                year=data.get('year'),
                overview=data.get('overview'),
                rating=data.get('rating'),
                genre=data.get('genre'),
                provider_summary=data.get('provider_summary'),
                personal_rating=data.get('personal_rating'),
                status='pending'
            )

            db.session.add(content)
            db.session.commit()

            return jsonify(content.to_dict()), 201

        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    @app.route('/api/content/<int:content_id>', methods=['PUT'])
    @login_required
    def update_content(content_id):
        """Actualizar estado del contenido (marcar como visto) y/o calificación personal"""
        content = Content.query.filter_by(
            id=content_id,
            user_id=current_user.id
        ).first_or_404()

        data = request.get_json()
        new_status = data.get('status')
        personal_rating = data.get('personal_rating')

        # Actualizar status
        if new_status == 'watched' and content.status == 'pending':
            content.status = 'watched'
            content.watched_at = datetime.utcnow()
        elif new_status == 'pending' and content.status == 'watched':
            content.status = 'pending'
            content.watched_at = None

        # Actualizar calificación personal (0-5 o None para quitar)
        if personal_rating is not None:
            if personal_rating == 0:
                content.personal_rating = None  # Quitar calificación
            elif 0 < personal_rating <= 5:
                content.personal_rating = float(personal_rating)

        try:
            db.session.commit()
            return jsonify(content.to_dict())
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    @app.route('/api/content/<int:content_id>', methods=['DELETE'])
    @login_required
    def delete_content(content_id):
        """Eliminar contenido de la biblioteca del usuario"""
        content = Content.query.filter_by(
            id=content_id,
            user_id=current_user.id
        ).first_or_404()

        try:
            db.session.delete(content)
            db.session.commit()
            return '', 204
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    # ===== API RUTAS DE DISCOVER/TRENDING =====

    @app.route('/api/discover/trending', methods=['GET'])
    @login_required
    def get_trending():
        """Obtener contenido trending/novedades"""
        media_type = request.args.get('type', 'all')  # all, movie, tv
        time_window = request.args.get('window', 'week')  # day, week

        try:
            tmdb = get_tmdb_client()
            results = tmdb.get_trending(media_type, time_window)

            if results is None:
                return jsonify({'error': 'Servicio no disponible'}), 503

            return jsonify(results)

        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/api/discover/recommendations', methods=['GET'])
    @login_required
    def get_recommendations():
        """Obtener recomendaciones personalizadas basadas en contenido visto del usuario"""
        try:
            # Obtener contenido visto con mejor calificación personal del usuario actual
            watched_content = Content.query.filter(
                Content.user_id == current_user.id,
                Content.status == 'watched',
                Content.personal_rating >= 4.0
            ).order_by(Content.personal_rating.desc()).limit(3).all()

            # Si no hay contenido calificado alto, usar contenido visto reciente
            if not watched_content:
                watched_content = Content.query.filter_by(
                    user_id=current_user.id,
                    status='watched'
                ).order_by(Content.watched_at.desc()).limit(3).all()

            if not watched_content:
                # Si no hay contenido visto, devolver trending
                tmdb = get_tmdb_client()
                results = tmdb.get_trending('all', 'week')
                return jsonify(results[:12] if results else [])

            # Obtener recomendaciones basadas en contenido visto
            tmdb = get_tmdb_client()
            all_recommendations = []
            seen_ids = set()

            for content in watched_content:
                similar = tmdb.get_similar(content.external_id, content.media_type, limit=6)
                if similar:
                    for item in similar:
                        # Evitar duplicados
                        item_key = f"{item['id']}-{item['media_type']}"
                        if item_key not in seen_ids:
                            seen_ids.add(item_key)
                            all_recommendations.append(item)

            # Limitar a 12 recomendaciones
            return jsonify(all_recommendations[:12])

        except Exception as e:
            print(f"Error getting recommendations: {e}")
            return jsonify({'error': str(e)}), 500

    @app.route('/api/similar/<external_id>/<media_type>', methods=['GET'])
    def get_similar_content(external_id, media_type):
        """Obtener contenido similar a una película o serie"""
        try:
            tmdb = get_tmdb_client()

            # Obtener contenido similar de TMDb
            results = tmdb.get_similar(external_id, media_type)

            if results is None:
                return jsonify({'error': 'Servicio no disponible'}), 503

            return jsonify(results)

        except Exception as e:
            print(f"Error getting similar content: {e}")
            return jsonify({'error': str(e)}), 500

    # ===== API RUTAS DE TEMPORADAS =====

    @app.route('/api/content/<int:content_id>/seasons', methods=['GET'])
    @login_required
    def get_seasons(content_id):
        """Obtener progreso de temporadas de una serie del usuario"""
        content = Content.query.filter_by(
            id=content_id,
            user_id=current_user.id
        ).first_or_404()

        if content.media_type != 'tv':
            return jsonify({'error': 'Solo aplicable a series'}), 400

        seasons = SeasonProgress.query.filter_by(content_id=content_id)\
                                      .order_by(SeasonProgress.season_number)\
                                      .all()

        return jsonify([s.to_dict() for s in seasons])

    @app.route('/api/content/<int:content_id>/seasons', methods=['POST'])
    @login_required
    def create_season_progress(content_id):
        """Crear o actualizar progreso de temporada"""
        content = Content.query.filter_by(
            id=content_id,
            user_id=current_user.id
        ).first_or_404()

        if content.media_type != 'tv':
            return jsonify({'error': 'Solo aplicable a series'}), 400

        data = request.get_json()
        season_number = data.get('season_number')
        total_episodes = data.get('total_episodes')

        if not season_number or not total_episodes:
            return jsonify({'error': 'season_number y total_episodes requeridos'}), 400

        try:
            # Verificar si ya existe
            season = SeasonProgress.query.filter_by(
                content_id=content_id,
                season_number=season_number
            ).first()

            if season:
                return jsonify({'error': 'Temporada ya existe'}), 409

            # Crear nueva temporada
            season = SeasonProgress(
                content_id=content_id,
                season_number=season_number,
                total_episodes=total_episodes,
                episodes_watched=0,
                completed=False
            )

            db.session.add(season)
            db.session.commit()

            return jsonify(season.to_dict()), 201

        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    @app.route('/api/content/<int:content_id>/seasons/<int:season_number>', methods=['PUT'])
    @login_required
    def update_season_progress(content_id, season_number):
        """Actualizar episodios vistos de una temporada"""
        content = Content.query.filter_by(
            id=content_id,
            user_id=current_user.id
        ).first_or_404()

        if content.media_type != 'tv':
            return jsonify({'error': 'Solo aplicable a series'}), 400

        season = SeasonProgress.query.filter_by(
            content_id=content_id,
            season_number=season_number
        ).first_or_404()

        data = request.get_json()
        episodes_watched = data.get('episodes_watched')

        if episodes_watched is None:
            return jsonify({'error': 'episodes_watched requerido'}), 400

        try:
            season.episodes_watched = min(int(episodes_watched), season.total_episodes)

            # Marcar como completada si se vieron todos los episodios
            if season.episodes_watched >= season.total_episodes:
                season.completed = True
                if not season.completed_at:
                    season.completed_at = datetime.utcnow()
            else:
                season.completed = False
                season.completed_at = None

            db.session.commit()

            return jsonify(season.to_dict())

        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    @app.route('/api/content/<int:content_id>/seasons/<int:season_number>', methods=['DELETE'])
    @login_required
    def delete_season_progress(content_id, season_number):
        """Eliminar progreso de una temporada"""
        # Verificar que el contenido pertenezca al usuario
        content = Content.query.filter_by(
            id=content_id,
            user_id=current_user.id
        ).first_or_404()

        season = SeasonProgress.query.filter_by(
            content_id=content_id,
            season_number=season_number
        ).first_or_404()

        try:
            db.session.delete(season)
            db.session.commit()
            return '', 204

        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    # ===== API RUTAS DE BÚSQUEDA =====

    @app.route('/api/search/title', methods=['GET'])
    @login_required
    def search_title():
        """Buscar contenido por título"""
        query = request.args.get('q', '').strip()
        media_type = request.args.get('type', '').strip()

        if not query:
            return jsonify({'error': 'Parámetro q requerido'}), 400

        try:
            tmdb = get_tmdb_client()
            results = tmdb.search_by_title(query, media_type if media_type else None)

            if results is None:
                return jsonify({'error': 'Servicio de búsqueda no disponible'}), 503

            return jsonify(results)

        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/api/search/person', methods=['GET'])
    @login_required
    def search_person():
        """Buscar por actor/actriz"""
        name = request.args.get('q', '').strip()

        if not name:
            return jsonify({'error': 'Parámetro q requerido'}), 400

        try:
            tmdb = get_tmdb_client()
            results = tmdb.search_by_person(name)

            if results is None:
                return jsonify({'error': 'Servicio de búsqueda no disponible'}), 503

            return jsonify(results)

        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/api/detail/<external_id>/<media_type>', methods=['GET'])
    @login_required
    def get_detail(external_id, media_type):
        """Obtener detalles combinados de APIs externas"""
        if media_type not in ['movie', 'tv']:
            return jsonify({'error': 'Tipo de medio inválido'}), 400

        try:
            tmdb = get_tmdb_client()

            # Obtener datos de TMDb (requerido)
            tmdb_data = tmdb.get_details(external_id, media_type)

            if not tmdb_data:
                return jsonify({'error': 'No se encontró el contenido'}), 404

            combined_data = tmdb_data

            # Enriquecer con datos de OMDb (opcional)
            imdb_id = tmdb_data.get('imdb_id')
            if imdb_id:
                try:
                    omdb = get_omdb_client()
                    omdb_data = omdb.get_by_imdb_id(imdb_id)
                    if omdb_data:
                        # Agregar ratings adicionales
                        if not combined_data.get('ratings'):
                            combined_data['ratings'] = omdb_data.get('ratings', {})
                        # Agregar información complementaria
                        combined_data['awards'] = omdb_data.get('awards')
                        combined_data['box_office'] = omdb_data.get('box_office')
                except Exception as e:
                    print(f"Error obteniendo datos de OMDb: {e}")
                    # Continuar sin datos de OMDb

            # Obtener fuentes de streaming de Watchmode (opcional)
            combined_data['streaming_sources'] = []
            try:
                # Preferir título original para mejor coincidencia en Watchmode
                search_title = tmdb_data.get('original_title') or tmdb_data.get('title')
                watchmode = get_watchmode_client()
                availability = watchmode.get_availability_by_title(
                    search_title,
                    year=tmdb_data.get('year'),
                    type=media_type,
                    region='US'
                )
                if availability and availability.get('sources'):
                    combined_data['streaming_sources'] = availability['sources']
            except Exception as e:
                print(f"Error obteniendo datos de Watchmode: {e}")
                # Continuar sin datos de streaming

            return jsonify(combined_data)

        except Exception as e:
            return jsonify({'error': str(e)}), 500

    # ===== RUTAS DE USUARIOS (mantener las existentes) =====

    @app.route('/api/users', methods=['GET', 'POST'])
    def users():
        """API para gestionar usuarios"""
        if request.method == 'GET':
            users = User.query.all()
            return jsonify([user.to_dict() for user in users])

        elif request.method == 'POST':
            data = request.get_json()
            new_user = User(
                username=data.get('username'),
                email=data.get('email')
            )
            db.session.add(new_user)
            db.session.commit()
            return jsonify(new_user.to_dict()), 201

    @app.route('/api/users/<int:user_id>', methods=['GET', 'PUT', 'DELETE'])
    def user_detail(user_id):
        """API para gestionar un usuario específico"""
        user = User.query.get_or_404(user_id)

        if request.method == 'GET':
            return jsonify(user.to_dict())

        elif request.method == 'PUT':
            data = request.get_json()
            user.username = data.get('username', user.username)
            user.email = data.get('email', user.email)
            db.session.commit()
            return jsonify(user.to_dict())

        elif request.method == 'DELETE':
            db.session.delete(user)
            db.session.commit()
            return '', 204

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
