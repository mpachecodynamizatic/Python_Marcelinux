from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """Modelo de Usuario con autenticación"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relación con Content (cada usuario tiene su propia biblioteca)
    contents = db.relationship('Content', backref='user', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        """Establecer password hasheada"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verificar password"""
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'

    def to_dict(self):
        """Convertir el objeto a diccionario"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'is_admin': self.is_admin,
            'created_at': self.created_at.isoformat()
        }


class Content(db.Model):
    """Modelo para películas y series"""
    __tablename__ = 'content'

    # Claves e identificadores
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # Usuario propietario
    external_id = db.Column(db.String(50), nullable=False)  # TMDb ID

    # Información básica
    title = db.Column(db.String(200), nullable=False)
    media_type = db.Column(db.String(10), nullable=False)  # 'movie' o 'tv'
    status = db.Column(db.String(20), default='pending')   # 'pending' o 'watched'

    # Timestamps
    added_at = db.Column(db.DateTime, default=datetime.utcnow)
    watched_at = db.Column(db.DateTime, nullable=True)

    # Metadata cacheada
    poster_url = db.Column(db.String(500), nullable=True)
    year = db.Column(db.Integer, nullable=True)
    overview = db.Column(db.Text, nullable=True)
    rating = db.Column(db.Float, nullable=True)
    genre = db.Column(db.String(200), nullable=True)
    provider_summary = db.Column(db.Text, nullable=True)  # JSON string

    # Calificación personal del usuario
    personal_rating = db.Column(db.Float, nullable=True)  # 0-5 estrellas

    # Índices para performance
    __table_args__ = (
        db.Index('idx_user_status', 'user_id', 'status'),
        db.Index('idx_user_external', 'user_id', 'external_id'),
        db.UniqueConstraint('user_id', 'external_id', name='unique_content_per_user'),
    )

    def __repr__(self):
        return f'<Content {self.title} ({self.media_type})>'

    def to_dict(self):
        """Convertir el objeto a diccionario"""
        return {
            'id': self.id,
            'external_id': self.external_id,
            'title': self.title,
            'media_type': self.media_type,
            'status': self.status,
            'added_at': self.added_at.isoformat() if self.added_at else None,
            'watched_at': self.watched_at.isoformat() if self.watched_at else None,
            'poster_url': self.poster_url,
            'year': self.year,
            'overview': self.overview,
            'rating': self.rating,
            'genre': self.genre,
            'provider_summary': self.provider_summary,
            'personal_rating': self.personal_rating
        }


class SeasonProgress(db.Model):
    """Modelo para rastrear progreso de temporadas de series"""
    __tablename__ = 'season_progress'

    id = db.Column(db.Integer, primary_key=True)
    content_id = db.Column(db.Integer, db.ForeignKey('content.id'), nullable=False)
    season_number = db.Column(db.Integer, nullable=False)
    episodes_watched = db.Column(db.Integer, default=0)
    total_episodes = db.Column(db.Integer, nullable=False)
    completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime, nullable=True)

    # Relación con Content
    content = db.relationship('Content', backref=db.backref('seasons', lazy=True, cascade='all, delete-orphan'))

    # Índice único para evitar duplicados
    __table_args__ = (
        db.UniqueConstraint('content_id', 'season_number', name='unique_season_per_content'),
        db.Index('idx_content_season', 'content_id', 'season_number'),
    )

    def __repr__(self):
        return f'<SeasonProgress S{self.season_number} {self.episodes_watched}/{self.total_episodes}>'

    def to_dict(self):
        """Convertir el objeto a diccionario"""
        return {
            'id': self.id,
            'content_id': self.content_id,
            'season_number': self.season_number,
            'episodes_watched': self.episodes_watched,
            'total_episodes': self.total_episodes,
            'completed': self.completed,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'progress_percentage': round((self.episodes_watched / self.total_episodes * 100) if self.total_episodes > 0 else 0, 1)
        }
