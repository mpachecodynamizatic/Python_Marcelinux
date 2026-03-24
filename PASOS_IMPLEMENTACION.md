# Pasos de Implementación - App Gestión Películas/Series

## FASE 1: FUNDAMENTOS (Días 1-2) ✓ INICIANDO

### 1.1. Crear Servicio TMDb (CRÍTICO - PRIMERO)
- [ ] Crear directorio `services/`
- [ ] Crear `services/__init__.py` (vacío)
- [ ] Crear `services/tmdb_client.py` con:
  - Clase `TMDbClient`
  - Método `__init__(api_key)`
  - Método `search_by_title(query, media_type=None)`
  - Método `search_by_person(name)`
  - Método `get_details(tmdb_id, media_type)`
  - Método `get_credits(tmdb_id, media_type)`
  - Métodos auxiliares: `_get_image_url()`, `_extract_year()`
- [ ] Agregar `requests==2.31.0` a `requirements.txt`
- [ ] Instalar: `pip install requests`

### 1.2. Actualizar Modelo de Datos
- [ ] Abrir `models.py`
- [ ] Agregar clase `Content` con campos:
  - `id`, `external_id`, `title`, `media_type`, `status`
  - `added_at`, `watched_at`
  - `poster_url`, `year`, `overview`, `rating`, `genre`, `provider_summary`
  - Índices: `idx_status`, `idx_external_id`
  - Método `to_dict()`

### 1.3. Actualizar Configuración
- [ ] Abrir `config.py`
- [ ] Agregar en clase `Config`:
  - `TMDB_API_KEY = os.environ.get('TMDB_API_KEY')`
  - `WATCHMODE_API_KEY = os.environ.get('WATCHMODE_API_KEY')`
  - `OMDB_API_KEY = os.environ.get('OMDB_API_KEY')`
  - Método estático `validate_api_keys()`
- [ ] Abrir `.env`
- [ ] Agregar:
  ```
  TMDB_API_KEY=tu_clave_aqui
  WATCHMODE_API_KEY=tu_clave_aqui
  OMDB_API_KEY=tu_clave_aqui
  ```

### 1.4. Probar Base de Datos
- [ ] Ejecutar `python app.py` una vez para crear tablas
- [ ] Verificar que `instance/database.db` se actualiza
- [ ] Verificar que no hay errores

---

## FASE 2: API ROUTES (Días 3-4)

### 2.1. Rutas de Biblioteca
Agregar en `app.py` dentro de `create_app()`:

- [ ] **GET `/api/content`** - Listar contenido
  ```python
  @app.route('/api/content', methods=['GET'])
  def get_content():
      status = request.args.get('status', 'pending')
      contents = Content.query.filter_by(status=status).order_by(Content.added_at.desc()).all()
      return jsonify([c.to_dict() for c in contents])
  ```

- [ ] **POST `/api/content`** - Agregar contenido
  ```python
  @app.route('/api/content', methods=['POST'])
  def add_content():
      # Validar campos requeridos
      # Verificar duplicados
      # Crear y guardar Content
      # Return 201
  ```

- [ ] **PUT `/api/content/<int:id>`** - Actualizar estado
  ```python
  @app.route('/api/content/<int:id>', methods=['PUT'])
  def update_content(id):
      # Obtener content
      # Actualizar status y watched_at
      # Return JSON
  ```

- [ ] **DELETE `/api/content/<int:id>`** - Eliminar
  ```python
  @app.route('/api/content/<int:id>', methods=['DELETE'])
  def delete_content(id):
      # Obtener content
      # Eliminar de DB
      # Return 204
  ```

### 2.2. Rutas de Búsqueda
- [ ] **GET `/api/search/title`** - Buscar por título
  ```python
  @app.route('/api/search/title', methods=['GET'])
  def search_title():
      query = request.args.get('q')
      media_type = request.args.get('type', '')
      # Usar tmdb_client.search_by_title()
      # Return JSON results
  ```

- [ ] **GET `/api/search/person`** - Buscar por actor
  ```python
  @app.route('/api/search/person', methods=['GET'])
  def search_person():
      name = request.args.get('q')
      # Usar tmdb_client.search_by_person()
      # Return JSON results
  ```

### 2.3. Ruta de Detalle Combinado
- [ ] **GET `/api/detail/<external_id>/<media_type>`**
  ```python
  @app.route('/api/detail/<external_id>/<media_type>', methods=['GET'])
  def get_detail(external_id, media_type):
      # Obtener datos de TMDb (requerido)
      # Obtener datos de OMDb (opcional)
      # Obtener datos de Watchmode (opcional)
      # Combinar y return JSON
  ```

### 2.4. Rutas de Página (HTML)
- [ ] **GET `/`** - Homepage (ya existe, modificar)
- [ ] **GET `/search`** - Página búsqueda
  ```python
  @app.route('/search')
  def search_page():
      return render_template('search.html')
  ```
- [ ] **GET `/detail/<external_id>/<media_type>`** - Página detalle
  ```python
  @app.route('/detail/<external_id>/<media_type>')
  def detail_page(external_id, media_type):
      # Obtener datos combinados
      # Verificar si está en biblioteca
      # Render template con datos
  ```

---

## FASE 3: TEMPLATES (Días 5-6)

### 3.1. Actualizar base.html
- [ ] Reemplazar CSS por Bootstrap 5 CDN:
  ```html
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
  ```
- [ ] Agregar Bootstrap Icons CDN:
  ```html
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/bootstrap-icons.css">
  ```
- [ ] Crear navbar fixed-top con:
  - Título app
  - Links: Inicio | Buscar
  - Iconos responsive
- [ ] Agregar Bootstrap JS al final:
  ```html
  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
  ```

### 3.2. Actualizar index.html
- [ ] Crear pills tabs (Pendientes | Vistas)
- [ ] Agregar badges con contadores
- [ ] Crear tab-content con 2 panes
- [ ] Crear divs para listas: `#pending-list` y `#watched-list`
- [ ] Crear template `#empty-state-template`
- [ ] Crear template `#content-card-template` con:
  - Imagen poster
  - Título y año
  - Botones: detalle, acción, eliminar

### 3.3. Crear search.html
- [ ] Extender base.html
- [ ] Crear tabs (Título | Actor)
- [ ] Formulario búsqueda por título:
  - Input text
  - Radio buttons: Todos/Películas/Series
  - Botón buscar
- [ ] Formulario búsqueda por actor:
  - Input text
  - Botón buscar
- [ ] Div para loading spinner
- [ ] Div para resultados: `#results`

### 3.4. Crear detail.html
- [ ] Extender base.html
- [ ] Layout 2 columnas:
  - Col-md-4: Poster
  - Col-md-8: Información
- [ ] Mostrar:
  - Título con badges (tipo, año, rating)
  - Géneros
  - Sinopsis
  - Reparto
  - Plataformas streaming
- [ ] Botones según estado:
  - Añadir a Pendientes
  - Marcar como Vista
  - (Botones condicionales)

---

## FASE 4: JAVASCRIPT (Día 7)

### 4.1. Crear movies.js
Crear `static/js/movies.js` con:

**Funciones de Biblioteca:**
- [ ] `async loadContent(status)` - Fetch y renderizar lista
- [ ] `renderContentCard(content, container, status)` - Clonar template y llenar
- [ ] `async markAsWatched(id)` - PUT para cambiar estado
- [ ] `async markAsPending(id)` - PUT para volver a pending
- [ ] `async deleteContent(id)` - DELETE con confirmación

**Funciones de Búsqueda:**
- [ ] `async searchByTitle(query, mediaType)` - Fetch resultados
- [ ] `async searchByPerson(name)` - Fetch filmografía
- [ ] `renderSearchResults(results)` - Mostrar cards de resultados
- [ ] `renderPersonResults(data)` - Mostrar persona y filmografía

**Funciones de Gestión:**
- [ ] `async addToLibrary(externalId, mediaType)` - POST nuevo contenido

**Funciones UI:**
- [ ] `showLoading(show)` - Toggle spinner
- [ ] `showSuccess(message)` - Notificación éxito
- [ ] `showError(message)` - Notificación error
- [ ] `renderEmptyState(container)` - Estado vacío

**Event Listeners:**
- [ ] DOMContentLoaded para cargar listas
- [ ] Submit handlers para formularios búsqueda
- [ ] Click handlers si es necesario

### 4.2. Actualizar style.css
- [ ] Estilos para navbar fixed
- [ ] Padding-top en main para compensar navbar
- [ ] Cards responsivas:
  - 2 columnas en móvil
  - 3-4 en tablet
  - 6 en desktop
- [ ] Hover effects en cards
- [ ] Loading spinner styles
- [ ] Badge styles personalizados
- [ ] Botones mobile-friendly (min 44px táctil)

---

## FASE 5: SERVICIOS ADICIONALES (Día 8)

### 5.1. Implementar OMDb Client
Crear `services/omdb_client.py`:
- [ ] Clase `OMDbClient`
- [ ] Método `__init__(api_key)`
- [ ] Método `get_by_title(title, year=None, type=None)`
- [ ] Método `get_by_imdb_id(imdb_id)`
- [ ] Manejo de errores (return None)

### 5.2. Implementar Watchmode Client
Crear `services/watchmode_client.py`:
- [ ] Clase `WatchmodeClient`
- [ ] Método `__init__(api_key)`
- [ ] Método `search_title(title, type=None)`
- [ ] Método `get_streaming_sources(watchmode_id)`
- [ ] Método `get_availability_by_title(title, year, type)` (combinado)
- [ ] Manejo de errores (return None)

### 5.3. Integrar en Ruta de Detalle
- [ ] Importar clientes en `app.py`
- [ ] Crear instancias de clientes
- [ ] Modificar ruta `/api/detail/` para:
  - Usar TMDb (requerido)
  - Complementar con OMDb si tiene imdb_id
  - Agregar streaming de Watchmode
  - Manejar fallos graciosos

---

## FASE 6: PULIDO Y TESTING (Días 9-10)

### 6.1. Manejo de Errores
- [ ] Try-catch en todas las rutas
- [ ] Validación de parámetros requeridos
- [ ] Mensajes de error user-friendly
- [ ] Status codes apropiados (400, 404, 503)
- [ ] Logging de errores para debugging

### 6.2. Testing Manual Completo

**Búsqueda:**
- [ ] Buscar "Inception" → resultados correctos
- [ ] Buscar "Breaking Bad" → resultados correctos
- [ ] Buscar "Tom Hanks" → filmografía correcta
- [ ] Filtrar solo películas → funciona
- [ ] Filtrar solo series → funciona
- [ ] Búsqueda sin resultados → mensaje apropiado

**Biblioteca:**
- [ ] Añadir contenido desde búsqueda → aparece en Pendientes
- [ ] Contador Pendientes actualiza
- [ ] Marcar como visto → mueve a Vistas
- [ ] Contador Vistas actualiza
- [ ] Eliminar contenido → desaparece
- [ ] Intentar añadir duplicado → mensaje error

**Detalle:**
- [ ] Ver detalle desde lista → carga correctamente
- [ ] Ver detalle desde búsqueda → carga correctamente
- [ ] Muestra poster, título, año, tipo
- [ ] Muestra sinopsis y géneros
- [ ] Muestra reparto (top 10)
- [ ] Muestra rating si disponible
- [ ] Muestra plataformas streaming
- [ ] Botón "Añadir" funciona
- [ ] Botón "Marcar visto" funciona

**UI/UX Mobile:**
- [ ] Probar en móvil real o DevTools mobile
- [ ] Navbar funciona en móvil
- [ ] Cards se ven bien (2 columnas)
- [ ] Botones táctiles funcionan bien
- [ ] Tabs cambian correctamente
- [ ] Forms son usables en móvil
- [ ] Loading states se muestran

**Robustez:**
- [ ] Desconectar WiFi → mensaje error apropiado
- [ ] API key inválida → mensaje error
- [ ] Contenido sin poster → placeholder o manejo
- [ ] Contenido sin año → muestra "N/A"
- [ ] Streaming no disponible → mensaje apropiado

### 6.3. Optimizaciones
- [ ] Agregar lazy loading a imágenes
- [ ] Considerar caché de búsquedas recientes (localStorage)
- [ ] Optimizar tamaño de imágenes (usar w300 en cards)
- [ ] Minificar CSS/JS si es necesario
- [ ] Comprimir responses (gzip en producción)

### 6.4. Documentación
- [ ] Actualizar `README.md` con:
  - Descripción de la app
  - Requisitos (Python 3.x, pip)
  - Instalación paso a paso
  - Obtención de API keys
  - Configuración de .env
  - Comandos para ejecutar
  - Estructura del proyecto
  - API endpoints disponibles
- [ ] Comentar código complejo
- [ ] Documentar funciones principales (docstrings)

---

## CHECKLIST FINAL DE VERIFICACIÓN

### Funcionalidad Core
- [ ] ✓ Búsqueda por título funciona
- [ ] ✓ Búsqueda por actor funciona
- [ ] ✓ Añadir a Pendientes funciona
- [ ] ✓ Marcar como Visto funciona
- [ ] ✓ Eliminar de biblioteca funciona
- [ ] ✓ Vista de detalle completa funciona

### UI/UX
- [ ] ✓ Mobile-first (probado en móvil)
- [ ] ✓ Responsive en todos los tamaños
- [ ] ✓ Navegación intuitiva
- [ ] ✓ Feedback visual (loading, success, error)
- [ ] ✓ Sin errores en consola

### Integración APIs
- [ ] ✓ TMDb integrado y funcionando
- [ ] ✓ OMDb integrado y funcionando
- [ ] ✓ Watchmode integrado y funcionando
- [ ] ✓ Manejo de errores API implementado

### Seguridad y Configuración
- [ ] ✓ API keys en .env (no en código)
- [ ] ✓ .env en .gitignore
- [ ] ✓ instance/ en .gitignore
- [ ] ✓ No hay claves hardcodeadas

### Base de Datos
- [ ] ✓ Modelo Content funciona
- [ ] ✓ Migraciones/tablas creadas
- [ ] ✓ CRUD completo funciona
- [ ] ✓ Índices creados

### Documentación
- [ ] ✓ README.md actualizado
- [ ] ✓ Código comentado donde necesario
- [ ] ✓ Instrucciones de setup claras

---

## NOTAS IMPORTANTES

### URLs de APIs
- TMDb: `https://api.themoviedb.org/3/`
- TMDb Images: `https://image.tmdb.org/t/p/w500/`
- OMDb: `http://www.omdbapi.com/`
- Watchmode: `https://api.watchmode.com/v1/`

### Obtener API Keys
1. **TMDb**: https://www.themoviedb.org/settings/api
2. **OMDb**: http://www.omdbapi.com/apikey.aspx
3. **Watchmode**: https://api.watchmode.com/

### Comandos Útiles
```bash
# Activar entorno virtual
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar aplicación
python app.py

# Verificar base de datos
sqlite3 instance/database.db ".tables"
```

### Troubleshooting Común
- **Error "No module named requests"** → `pip install requests`
- **Error "API key not found"** → Verificar .env y config.py
- **Base de datos no se crea** → Verificar permisos en instance/
- **API devuelve 401** → Verificar API key válida
- **CORS errors** → No debería haber (mismo origen)

---

## PROGRESO ACTUAL

**Fecha inicio:** Implementación inicial completada
**Última actualización:** 23 Marzo 2026

### Fase 1: Fundamentos ✅
- [x] TMDb Client
- [x] Modelo Content
- [x] Configuración
- [x] Requirements

### Fase 2: API Routes ✅
- [x] Rutas biblioteca
- [x] Rutas búsqueda
- [x] Ruta detalle
- [x] Rutas trending/discover

### Fase 3: Templates ✅
- [x] base.html
- [x] index.html
- [x] search.html
- [x] detail.html
- [x] Templates de autenticación (login, register)
- [x] Templates de admin (admin_users, admin_create_user, admin_edit_user)

### Fase 4: JavaScript ✅
- [x] movies.js completo
- [x] style.css completo
- [x] Funcionalidades de filtrado
- [x] Funcionalidades de ordenamiento
- [x] Imágenes clickables

### Fase 5: Servicios Adicionales ✅
- [x] OMDb Client
- [x] Watchmode Client
- [x] TMDb Client completo

### Fase 6: Pulido ✅
- [x] Manejo de errores
- [x] Testing manual
- [x] Documentación básica

### Fase 7: Mejoras Adicionales ✅
- [x] Sistema multi-usuario con Flask-Login
- [x] Panel de administración
- [x] Filtrado por plataforma de streaming
- [x] Script de actualización de plataformas
- [x] Recomendaciones personalizadas
- [x] Sección de novedades/trending
- [x] Búsqueda en biblioteca
- [x] Ordenamiento múltiple
- [x] UI mejorada con imágenes clickables

**Estado:** 🎉 APLICACIÓN COMPLETADA Y FUNCIONAL

---

## ⚠️ Notas Importantes

### Features Implementadas pero Pendientes de UI
- **Calificación Personal**: El campo `personal_rating` existe en el modelo pero falta la interfaz para calificar desde la vista de detalle

### Scripts Útiles
- `update_providers.py` - Actualiza las plataformas de streaming para contenidos existentes
- `check_providers.py` - Verifica qué contenidos tienen plataformas
- `check_guardianes.py` - Verifica contenidos específicos
- `get_unique_platforms.py` - Lista todas las plataformas únicas
- `test_app.py` - Verifica que la aplicación se inicia correctamente
- `migrate_auth.py` - Migración para sistema de autenticación
- `init_admin.py` - Crea usuario admin inicial

### Usuarios del Sistema
- **Admin**: username: `admin`, password: `admin123`
  - Acceso completo al panel de administración
  - Puede crear, editar y eliminar usuarios
  - Puede otorgar privilegios de admin
