# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Purpose

This is a Python/Flask toolkit repository containing:
1. **Initialization scripts** for creating new Flask + SQLite projects on Windows
2. **Example Flask application** demonstrating the generated structure
3. **Project specifications** for a movie/series management web app (see [instrucciones.md](instrucciones.md))

## Project Initialization Scripts

Two Windows scripts generate complete Flask projects:

- **init_flask_project.bat** - CMD/Batch version (maximum compatibility)
- **init_flask_project.ps1** - PowerShell version (recommended, with color output)

Both scripts create:
- Virtual environment with Flask, SQLAlchemy, python-dotenv
- Complete project structure (templates, static, models, config)
- CRUD API example with User model
- Mobile-first responsive frontend
- .env with random SECRET_KEY
- Configured .gitignore

Usage:
```powershell
# PowerShell
.\init_flask_project.ps1 project_name

# CMD
init_flask_project.bat project_name
```

## Development Commands

### Virtual Environment
```cmd
# Activate (PowerShell)
.\venv\Scripts\Activate.ps1

# Activate (CMD)
venv\Scripts\activate.bat

# Deactivate
deactivate
```

### Running the Application
```cmd
python app.py
# Server runs on http://localhost:5000
```

### Database
The SQLite database is created automatically in `instance/database.db` when the app starts. Tables are created via `db.create_all()` in the app factory.

To reset the database:
```cmd
rm instance/database.db
# Restart the app to recreate tables
```

### Dependencies
```cmd
# Install
pip install -r requirements.txt

# Add new dependencies
pip install package_name
pip freeze > requirements.txt
```

## Flask Architecture

### Application Factory Pattern
The codebase uses Flask's factory pattern via `create_app()`:

```python
# app.py
def create_app(config_name='development'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    db.init_app(app)
    # Register routes...
    return app
```

This pattern:
- Allows multiple app instances with different configs
- Supports testing with isolated contexts
- Enables blueprint registration

### Configuration System
Environment-based configuration in [config.py](config.py):
- `DevelopmentConfig` - DEBUG=True, local SQLite
- `ProductionConfig` - DEBUG=False
- Config selected via `create_app('development')` or `create_app('production')`

Environment variables loaded from `.env`:
- `SECRET_KEY` - Session encryption key
- `DATABASE_URL` - Database connection string
- `FLASK_APP` - App entry point
- `FLASK_ENV` - Environment name

### Models and Database
SQLAlchemy ORM in [models.py](models.py):
- `db` object is initialized in models.py
- Models inherit from `db.Model`
- Include `to_dict()` method for JSON serialization
- Database is SQLite stored in `instance/` directory (gitignored)

### API Patterns
RESTful API endpoints follow:
- `GET /api/resource` - List all
- `POST /api/resource` - Create new
- `GET /api/resource/<id>` - Get single
- `PUT /api/resource/<id>` - Update
- `DELETE /api/resource/<id>` - Delete

All API responses use `jsonify()` for proper JSON headers.

## Future Project: Movie/Series Manager

The [instrucciones.md](instrucciones.md) file contains detailed specifications for a more complex Flask application with:

**Key Features:**
- Mobile-first web app for tracking movies/series (pending/watched lists)
- Search by title or actor
- External API integration: TMDb (metadata/images), Watchmode (streaming availability), OMDb (ratings)

**Recommended Structure:**
```
app/
├── __init__.py
├── routes.py (or blueprints: main, search, library)
├── models.py
├── services/
│   ├── tmdb_client.py
│   ├── watchmode_client.py
│   └── omdb_client.py
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── search_results.html
│   └── detail.html
└── static/
    ├── css/
    └── js/
```

**Key Implementation Notes:**
- API keys must be environment variables (never hardcoded)
- Content model with fields: external_id, title, media_type, status (pending/watched), poster_url, provider_summary
- All templates should use Bootstrap for mobile-first responsive design
- Error handling for API failures with user-friendly messages

When implementing this project, follow the Factory Pattern and configuration approach already established in the example app.

## Windows-Specific Notes

This project is configured for Windows development:
- Scripts use Windows path separators (`\`)
- Virtual environment activation uses `venv\Scripts\activate.bat` or `.ps1`
- PowerShell execution policy may need adjustment: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

## Security Practices

- Never commit `.env` files or `instance/` directory (both in .gitignore)
- SECRET_KEY is auto-generated during project initialization
- External API keys must be stored as environment variables
- Database file is excluded from version control
