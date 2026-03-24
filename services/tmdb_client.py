"""
TMDb API Client
Cliente para interactuar con The Movie Database API
"""
import requests
import os


class TMDbClient:
    """Cliente para la API de The Movie Database (TMDb)"""

    BASE_URL = 'https://api.themoviedb.org/3'
    IMAGE_BASE_URL = 'https://image.tmdb.org/t/p'

    def __init__(self, api_key):
        """
        Inicializar cliente TMDb

        Args:
            api_key: API key de TMDb
        """
        self.api_key = api_key
        self.session = requests.Session()
        self.session.params = {'api_key': api_key, 'language': 'es-ES'}

    def search_by_title(self, query, media_type=None):
        """
        Buscar películas/series por título

        Args:
            query: Término de búsqueda
            media_type: 'movie', 'tv', o None para buscar ambos

        Returns:
            Lista de resultados o None si hay error
            Cada resultado contiene: id, title, media_type, poster_url, year, overview
        """
        try:
            # Usar multi search si no se especifica tipo
            endpoint = '/search/multi' if not media_type else f'/search/{media_type}'

            response = self.session.get(
                f"{self.BASE_URL}{endpoint}",
                params={'query': query},
                timeout=10
            )
            response.raise_for_status()

            data = response.json()
            results = []

            for item in data.get('results', [])[:20]:  # Limitar a 20 resultados
                # Filtrar personas si es multi search
                if item.get('media_type') == 'person':
                    continue

                # Determinar tipo de medio
                item_media_type = item.get('media_type') or media_type

                results.append({
                    'id': item['id'],
                    'title': item.get('title') or item.get('name'),
                    'media_type': item_media_type,
                    'poster_url': self._get_image_url(item.get('poster_path')),
                    'year': self._extract_year(item),
                    'overview': item.get('overview', '')[:200]  # Truncar para vista previa
                })

            return results

        except requests.exceptions.RequestException as e:
            print(f"Error en TMDb API (search_by_title): {e}")
            return None

    def search_by_person(self, name):
        """
        Buscar persona (actor/actriz) y obtener su filmografía

        Args:
            name: Nombre de la persona

        Returns:
            Dict con información de la persona y sus trabajos conocidos, o None si hay error
            Formato: {
                'id': int,
                'name': str,
                'profile_url': str,
                'known_for': [lista de películas/series]
            }
        """
        try:
            # Buscar persona
            response = self.session.get(
                f"{self.BASE_URL}/search/person",
                params={'query': name},
                timeout=10
            )
            response.raise_for_status()

            data = response.json()
            results = data.get('results', [])

            if not results:
                return {'results': []}

            # Tomar los primeros 5 resultados de personas
            persons = []
            for person in results[:5]:
                person_data = {
                    'id': person['id'],
                    'name': person['name'],
                    'profile_url': self._get_image_url(person.get('profile_path')),
                    'known_for': []
                }

                # Agregar trabajos conocidos
                for work in person.get('known_for', []):
                    if work.get('media_type') in ['movie', 'tv']:
                        person_data['known_for'].append({
                            'id': work['id'],
                            'title': work.get('title') or work.get('name'),
                            'media_type': work.get('media_type'),
                            'poster_url': self._get_image_url(work.get('poster_path')),
                            'year': self._extract_year(work)
                        })

                persons.append(person_data)

            return {'results': persons}

        except requests.exceptions.RequestException as e:
            print(f"Error en TMDb API (search_by_person): {e}")
            return None

    def get_details(self, tmdb_id, media_type):
        """
        Obtener detalles completos de una película o serie

        Args:
            tmdb_id: ID de TMDb
            media_type: 'movie' o 'tv'

        Returns:
            Dict con detalles completos o None si hay error
        """
        try:
            endpoint = f"/{media_type}/{tmdb_id}"

            response = self.session.get(
                f"{self.BASE_URL}{endpoint}",
                params={'append_to_response': 'credits,external_ids'},
                timeout=10
            )
            response.raise_for_status()

            data = response.json()

            # Extraer cast (top 10 actores)
            cast_list = []
            for actor in data.get('credits', {}).get('cast', [])[:10]:
                cast_list.append(actor['name'])

            # Extraer directores (solo para películas)
            directors = []
            if media_type == 'movie':
                for crew in data.get('credits', {}).get('crew', []):
                    if crew.get('job') == 'Director':
                        directors.append(crew['name'])

            # Extraer runtime (para películas) o episode_run_time (para series)
            runtime = None
            if media_type == 'movie':
                runtime = data.get('runtime')
            else:  # tv series
                episode_times = data.get('episode_run_time', [])
                if episode_times and len(episode_times) > 0:
                    runtime = episode_times[0]

            # Información de temporadas (solo para series)
            seasons_info = []
            if media_type == 'tv':
                for season in data.get('seasons', []):
                    # Filtrar la temporada 0 (especiales)
                    if season.get('season_number', 0) > 0:
                        seasons_info.append({
                            'season_number': season['season_number'],
                            'episode_count': season['episode_count'],
                            'name': season.get('name', f"Temporada {season['season_number']}"),
                            'air_date': season.get('air_date'),
                            'poster_path': self._get_image_url(season.get('poster_path'))
                        })

            # Construir respuesta
            details = {
                'id': data['id'],
                'media_type': media_type,  # Agregar tipo de medio
                'title': data.get('title') or data.get('name'),
                'original_title': data.get('original_title') or data.get('original_name'),  # Título original para Watchmode
                'year': self._extract_year(data),
                'poster_url': self._get_image_url(data.get('poster_path')),
                'backdrop_url': self._get_image_url(data.get('backdrop_path'), 'w1280'),
                'overview': data.get('overview'),
                'genres': ', '.join([g['name'] for g in data.get('genres', [])]),
                'rating': data.get('vote_average'),
                'vote_count': data.get('vote_count'),
                'cast': ', '.join(cast_list),
                'directors': ', '.join(directors) if directors else None,
                'runtime': runtime,
                'status': data.get('status'),
                'imdb_id': data.get('external_ids', {}).get('imdb_id'),
                'seasons': seasons_info if media_type == 'tv' else None,
                'number_of_seasons': data.get('number_of_seasons') if media_type == 'tv' else None
            }

            return details

        except requests.exceptions.RequestException as e:
            print(f"Error en TMDb API (get_details): {e}")
            return None

    def get_credits(self, tmdb_id, media_type):
        """
        Obtener créditos (cast y crew) de una película/serie

        Args:
            tmdb_id: ID de TMDb
            media_type: 'movie' o 'tv'

        Returns:
            Dict con cast y crew, o None si hay error
        """
        try:
            endpoint = f"/{media_type}/{tmdb_id}/credits"

            response = self.session.get(
                f"{self.BASE_URL}{endpoint}",
                timeout=10
            )
            response.raise_for_status()

            data = response.json()

            # Top 10 actores
            cast = []
            for actor in data.get('cast', [])[:10]:
                cast.append({
                    'name': actor['name'],
                    'character': actor.get('character'),
                    'profile_url': self._get_image_url(actor.get('profile_path'))
                })

            # Director(es)
            crew = []
            for member in data.get('crew', []):
                if member.get('job') == 'Director':
                    crew.append({
                        'name': member['name'],
                        'job': member['job']
                    })

            return {
                'cast': cast,
                'crew': crew
            }

        except requests.exceptions.RequestException as e:
            print(f"Error en TMDb API (get_credits): {e}")
            return None

    def _get_image_url(self, path, size='w500'):
        """
        Convertir ruta relativa de imagen a URL completa

        Args:
            path: Ruta relativa de la imagen (ej: /abc123.jpg)
            size: Tamaño de imagen (w92, w154, w185, w342, w500, w780, original)

        Returns:
            URL completa de la imagen o None si no hay path
        """
        if not path:
            return None
        return f"{self.IMAGE_BASE_URL}/{size}{path}"

    def get_trending(self, media_type='all', time_window='week'):
        """
        Obtener contenido trending (popular)

        Args:
            media_type: 'all', 'movie', o 'tv'
            time_window: 'day' o 'week'

        Returns:
            Lista de contenido trending o None si hay error
        """
        try:
            endpoint = f"/trending/{media_type}/{time_window}"

            response = self.session.get(
                f"{self.BASE_URL}{endpoint}",
                timeout=10
            )
            response.raise_for_status()

            data = response.json()
            results = []

            for item in data.get('results', [])[:20]:
                # Filtrar personas
                if item.get('media_type') == 'person':
                    continue

                item_media_type = item.get('media_type') or media_type
                if item_media_type == 'all':
                    continue

                results.append({
                    'id': item['id'],
                    'title': item.get('title') or item.get('name'),
                    'media_type': item_media_type,
                    'poster_url': self._get_image_url(item.get('poster_path')),
                    'backdrop_url': self._get_image_url(item.get('backdrop_path'), 'w1280'),
                    'year': self._extract_year(item),
                    'overview': item.get('overview', ''),
                    'rating': item.get('vote_average')
                })

            return results

        except requests.exceptions.RequestException as e:
            print(f"Error en TMDb API (get_trending): {e}")
            return None

    def get_similar(self, tmdb_id, media_type, limit=12):
        """
        Obtener contenido similar/recomendaciones

        Args:
            tmdb_id: ID de TMDb del contenido
            media_type: 'movie' o 'tv'
            limit: Número de resultados a retornar (default 12)

        Returns:
            Lista de contenido similar o None si hay error
        """
        try:
            endpoint = f"/{media_type}/{tmdb_id}/similar"

            response = self.session.get(
                f"{self.BASE_URL}{endpoint}",
                timeout=10
            )
            response.raise_for_status()

            data = response.json()
            results = []

            for item in data.get('results', [])[:limit]:
                results.append({
                    'id': item['id'],
                    'title': item.get('title') or item.get('name'),
                    'media_type': media_type,
                    'poster_url': self._get_image_url(item.get('poster_path')),
                    'year': self._extract_year(item),
                    'overview': item.get('overview', ''),
                    'rating': item.get('vote_average')
                })

            return results

        except requests.exceptions.RequestException as e:
            print(f"Error en TMDb API (get_similar): {e}")
            return None

    def _extract_year(self, item):
        """
        Extraer año de release_date o first_air_date

        Args:
            item: Dict con datos de TMDb

        Returns:
            Año como int o None
        """
        date_str = item.get('release_date') or item.get('first_air_date')
        if date_str and len(date_str) >= 4:
            try:
                return int(date_str.split('-')[0])
            except (ValueError, IndexError):
                return None
        return None


def get_tmdb_client():
    """
    Factory function para crear instancia de TMDbClient

    Returns:
        TMDbClient configurado con API key desde variables de entorno

    Raises:
        ValueError: Si TMDB_API_KEY no está configurada
    """
    api_key = os.environ.get('TMDB_API_KEY')
    if not api_key:
        raise ValueError("TMDB_API_KEY no está configurada en variables de entorno")
    return TMDbClient(api_key)
