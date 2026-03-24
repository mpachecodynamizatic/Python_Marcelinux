Rol e intención
Eres un desarrollador experto en Python, Flask y diseño web mobile-first.
Quiero que generes el código de un proyecto base completo en Flask para una web app en formato móvil que me permita gestionar películas y series: apuntar qué quiero ver y qué ya he visto, con búsqueda por título y por actor, utilizando las APIs de TMDb, Watchmode y OMDb.

1. Objetivo de la aplicación
Crea una aplicación web con Flask, diseñada mobile-first (aspecto de app móvil), con estas funcionalidades principales:

Lista "Pendientes": películas/series que quiero ver.
Lista "Vistas": películas/series que ya he visto.
Posibilidad de mover un ítem de "Pendientes" a "Vistas".
Buscador:

Buscar por título de película/serie.
Buscar por actor/actriz (por nombre).


Pantalla de detalle de cada película/serie con información básica y dónde verla.

La app es de uso personal (no multiusuario complejo), pero debe estar bien estructurada para poder ampliarla en el futuro.

2. Stack y arquitectura
Usa:

Python 3.x
Flask como framework web.
Sistema de plantillas Jinja2.
SQLite como base de datos ligera (mediante SQLAlchemy o similar).
Diseño responsive mobile-first utilizando Bootstrap o un CSS framework ligero.

Estructura recomendada (puedes proponer una óptima):

app/

__init__.py
routes.py (o varios blueprints: main, search, library, etc.)
models.py
services/

tmdb_client.py
watchmode_client.py
omdb_client.py


templates/

base.html
index.html (listas Pendientes/Vistas)
search_results.html
detail.html


static/

css/ (estilos propios si hacen falta)
js/ (si hace falta lógica extra de frontend)




config.py
run.py o punto de entrada principal.

Quiero que generes la estructura de carpetas y el código base de los ficheros principales.

3. Integración con APIs externas
La app debe utilizar estas APIs:
3.1 TMDb

Uso: imágenes (posters, backdrops) y créditos (reparto, director, etc.).
Funcionalidad requerida:

Buscar por título.
Buscar por nombre de actor/actriz y listar su filmografía/series relevantes.
Obtener detalles de una película/serie por ID.


Implementa un cliente en services/tmdb_client.py con funciones claras, por ejemplo:

search_by_title(query)
search_by_person(name)
get_title_details(tmdb_id, media_type)



3.2 Watchmode

Uso: indicar dónde ver el contenido (plataformas de streaming, alquiler, compra, etc.).
Funcionalidad requerida:

A partir de un identificador (por ejemplo, título/año o ID mapeable desde TMDb), obtener:

Lista de plataformas donde está disponible, con tipo de disponibilidad (streaming, alquiler, compra).




Implementa un cliente en services/watchmode_client.py, por ejemplo:

get_availability(title, year, type)



3.3 OMDb

Uso: metadatos básicos:

Título, año, duración, género, sinopsis corta, calificación (IMDb rating).


Funcionalidad requerida:

Consulta por título o por identificador (si procede).


Implementa un cliente en services/omdb_client.py, por ejemplo:

get_basic_metadata(title, year=None, type=None)



3.4 Manejo de API Keys

No pongas claves reales. Usa variables de entorno y config.py, por ejemplo:

TMDB_API_KEY
WATCHMODE_API_KEY
OMDB_API_KEY


En el código, muestra claramente cómo se leen estas variables de entorno.


4. Modelo de datos local
Usa SQLite para persistir mi librería personal:
Crea un modelo (por ejemplo, Content o similar) con campos como:

id (clave primaria local).
external_id (ID principal de referencia, por ejemplo TMDb ID).
title
media_type (movie o tv).
status (pending o watched).
added_at
watched_at (opcional).
poster_url (para cachear la URL principal de imagen).
provider_summary (texto corto o JSON simplificado de dónde ver).

Implementa:

Función para añadir un título a la lista “Pendientes”.
Función para marcar como visto (pasar a “Vistas” y rellenar watched_at).
Funciones para obtener:

Lista de contenidos status = 'pending'.
Lista de contenidos status = 'watched'.




5. Funcionalidad de búsqueda
Implementa un buscador con la siguiente lógica:
5.1 Búsqueda por título

Input: caja de texto donde el usuario introduce parte del título (película o serie).
Flujo:

Llamar a la API de TMDb con búsqueda por título.
Mostrar resultados (título, año, tipo, poster) en una página search_results.html.
Cada resultado debe tener opción de:

Ver detalle (llamando a la ruta de detalle).
Añadir a Pendientes.





5.2 Búsqueda por actor/actriz

Input: caja de texto donde el usuario introduce el nombre del actor/actriz.
Flujo:

Llamar a la API de TMDb para buscar persona.
A partir del actor seleccionado, mostrar una lista de películas/series relevantes.
Igual que antes, permitir:

Ver detalle.
Añadir a Pendientes.





Puedes usar rutas como:

/search/title?q=...
/search/actor?q=...


6. Pantalla de detalle
Crea una vista de detalle para cada contenido, por ejemplo GET /title/<int:local_id> o con el ID externo.
Esta vista debe:

Combinar información de:

TMDb (imágenes, créditos, sinopsis más extensa si procede).
OMDb (metadatos básicos, rating).
Watchmode (dónde verlo).


Mostrar:

Poster principal.
Título, año, tipo.
Género(s).
Sinopsis.
Reparto principal (al menos el top N).
Rating si está disponible (IMDb u otros).
Lista de plataformas donde ver (nombre de la plataforma + tipo de acceso).


Botones:

“Añadir a Pendientes” (si aún no lo está).
“Marcar como visto” (si está pendiente).




7. Interfaz y diseño mobile-first
Genera plantillas HTML con Jinja2:

base.html:

Estructura general.
Cabecera con título de la app.
Barra de navegación simple (por ejemplo, tabs: Pendientes, Vistas, Buscar).
Incluye Bootstrap (CDN) u otro framework CSS.


index.html:

Mostrar dos listas:

Sección “Pendientes” (scrollable, estilo cards).
Sección “Vistas”.


Cada ítem como una card simple optimizada para móvil:

Poster pequeño o thumbnail.
Título.
Botones: “Ver detalle”, “Marcar como visto” (si aplica).




search_results.html:

Lista de resultados con estilo cards.


detail.html:

Layout móvil: poster arriba, información debajo, botones grandes.



Importante:

Diseño mobile-first: que se vea bien en pantallas pequeñas.
Usa clases de Bootstrap (container, row, col, card, etc.).


8. Buenas prácticas que quiero que sigas

Estructura limpia del proyecto Flask, con separación clara de:

Rutas / controladores.
Lógica de negocio.
Acceso a datos.
Integración con APIs externas.


Manejo de errores básico:

Si una API externa falla, mostrar un mensaje amigable.


No incluyas claves reales; usa variables de entorno.
Comenta el código de forma clara para que pueda entender y extender el proyecto.


9. Formato de la respuesta
En tu respuesta:

Muestra primero una vista general de la estructura de directorios y archivos.
Luego, proporciona el código completo de los archivos principales:

run.py o punto de entrada.
app/__init__.py
app/config.py (si procede).
app/models.py
app/routes.py (o los blueprints principales).
app/services/tmdb_client.py
app/services/watchmode_client.py
app/services/omdb_client.py
Plantillas clave: templates/base.html, templates/index.html, templates/search_results.html, templates/detail.html.


Explica brevemente (en texto) cómo:

Instalar dependencias necesarias (requirements.txt recomendado).
Configurar las variables de entorno con las API keys.
Inicializar la base de datos SQLite.
Ejecutar la app en local.



Si algo queda ambiguo, toma decisiones razonables orientadas a simplicidad y claridad del código.