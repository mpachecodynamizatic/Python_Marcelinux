"""
OMDb API Client
Cliente para interactuar con The Open Movie Database API
"""
import requests
import os


class OMDbClient:
    """Cliente para la API de OMDb (The Open Movie Database)"""

    BASE_URL = 'http://www.omdbapi.com/'

    def __init__(self, api_key):
        """
        Inicializar cliente OMDb

        Args:
            api_key: API key de OMDb
        """
        self.api_key = api_key
        self.session = requests.Session()
        self.session.params = {'apikey': api_key}

    def get_by_title(self, title, year=None, type=None):
        """
        Obtener información de película/serie por título

        Args:
            title: Título de la película o serie
            year: Año (opcional, ayuda a desambiguar)
            type: 'movie' o 'series' (opcional)

        Returns:
            Dict con información o None si hay error
        """
        try:
            params = {'t': title}

            if year:
                params['y'] = year

            if type:
                # OMDb usa 'movie' y 'series', no 'tv'
                params['type'] = 'series' if type == 'tv' else type

            response = self.session.get(
                self.BASE_URL,
                params=params,
                timeout=10
            )
            response.raise_for_status()

            data = response.json()

            # OMDb retorna Response: "False" si no encuentra
            if data.get('Response') == 'False':
                print(f"OMDb: No encontrado - {data.get('Error')}")
                return None

            return {
                'title': data.get('Title'),
                'year': data.get('Year'),
                'rated': data.get('Rated'),
                'released': data.get('Released'),
                'runtime': data.get('Runtime'),
                'genre': data.get('Genre'),
                'director': data.get('Director'),
                'writer': data.get('Writer'),
                'actors': data.get('Actors'),
                'plot': data.get('Plot'),
                'language': data.get('Language'),
                'country': data.get('Country'),
                'awards': data.get('Awards'),
                'poster': data.get('Poster'),
                'ratings': self._parse_ratings(data.get('Ratings', [])),
                'metascore': data.get('Metascore'),
                'imdb_rating': data.get('imdbRating'),
                'imdb_votes': data.get('imdbVotes'),
                'imdb_id': data.get('imdbID'),
                'type': data.get('Type'),
                'dvd': data.get('DVD'),
                'box_office': data.get('BoxOffice'),
                'production': data.get('Production'),
                'website': data.get('Website')
            }

        except requests.exceptions.RequestException as e:
            print(f"Error en OMDb API (get_by_title): {e}")
            return None

    def get_by_imdb_id(self, imdb_id):
        """
        Obtener información por IMDb ID (más confiable que búsqueda por título)

        Args:
            imdb_id: ID de IMDb (ej: 'tt0111161')

        Returns:
            Dict con información o None si hay error
        """
        try:
            params = {'i': imdb_id, 'plot': 'full'}

            response = self.session.get(
                self.BASE_URL,
                params=params,
                timeout=10
            )
            response.raise_for_status()

            data = response.json()

            if data.get('Response') == 'False':
                print(f"OMDb: No encontrado - {data.get('Error')}")
                return None

            return {
                'title': data.get('Title'),
                'year': data.get('Year'),
                'rated': data.get('Rated'),
                'released': data.get('Released'),
                'runtime': data.get('Runtime'),
                'genre': data.get('Genre'),
                'director': data.get('Director'),
                'writer': data.get('Writer'),
                'actors': data.get('Actors'),
                'plot': data.get('Plot'),
                'language': data.get('Language'),
                'country': data.get('Country'),
                'awards': data.get('Awards'),
                'poster': data.get('Poster'),
                'ratings': self._parse_ratings(data.get('Ratings', [])),
                'metascore': data.get('Metascore'),
                'imdb_rating': data.get('imdbRating'),
                'imdb_votes': data.get('imdbVotes'),
                'imdb_id': data.get('imdbID'),
                'type': data.get('Type'),
                'dvd': data.get('DVD'),
                'box_office': data.get('BoxOffice'),
                'production': data.get('Production'),
                'website': data.get('Website'),
                'total_seasons': data.get('totalSeasons')
            }

        except requests.exceptions.RequestException as e:
            print(f"Error en OMDb API (get_by_imdb_id): {e}")
            return None

    def search(self, query, year=None, type=None, page=1):
        """
        Buscar películas/series (retorna múltiples resultados)

        Args:
            query: Término de búsqueda
            year: Año (opcional)
            type: 'movie' o 'series' (opcional)
            page: Página de resultados (default: 1)

        Returns:
            Dict con resultados de búsqueda o None si hay error
        """
        try:
            params = {'s': query, 'page': page}

            if year:
                params['y'] = year

            if type:
                params['type'] = 'series' if type == 'tv' else type

            response = self.session.get(
                self.BASE_URL,
                params=params,
                timeout=10
            )
            response.raise_for_status()

            data = response.json()

            if data.get('Response') == 'False':
                return {'results': [], 'total': 0}

            return {
                'results': data.get('Search', []),
                'total': int(data.get('totalResults', 0))
            }

        except requests.exceptions.RequestException as e:
            print(f"Error en OMDb API (search): {e}")
            return None

    def _parse_ratings(self, ratings_list):
        """
        Parsear array de ratings a dict

        Args:
            ratings_list: Lista de ratings de OMDb

        Returns:
            Dict con ratings por fuente
        """
        ratings = {}
        for rating in ratings_list:
            source = rating.get('Source', '').lower().replace(' ', '_')
            value = rating.get('Value')
            if source and value:
                ratings[source] = value
        return ratings


def get_omdb_client():
    """
    Factory function para crear instancia de OMDbClient

    Returns:
        OMDbClient configurado con API key desde variables de entorno

    Raises:
        ValueError: Si OMDB_API_KEY no está configurada
    """
    api_key = os.environ.get('OMDB_API_KEY')
    if not api_key:
        raise ValueError("OMDB_API_KEY no está configurada en variables de entorno")
    return OMDbClient(api_key)
