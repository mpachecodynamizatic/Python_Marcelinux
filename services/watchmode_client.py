"""
Watchmode API Client
Cliente para interactuar con Watchmode API para información de streaming
"""
import requests
import os


class WatchmodeClient:
    """Cliente para la API de Watchmode"""

    BASE_URL = 'https://api.watchmode.com/v1'

    def __init__(self, api_key):
        """
        Inicializar cliente Watchmode

        Args:
            api_key: API key de Watchmode
        """
        self.api_key = api_key
        self.session = requests.Session()
        self.session.params = {'apiKey': api_key}

    def search_title(self, title, type=None):
        """
        Buscar título para obtener Watchmode ID

        Args:
            title: Título de la película o serie
            type: 'movie' o 'tv' (opcional)

        Returns:
            Lista de resultados con IDs de Watchmode o None si hay error
        """
        try:
            params = {'search_field': 'name', 'search_value': title}

            if type:
                # Watchmode usa diferentes valores
                if type == 'movie':
                    params['types'] = 'movie'
                elif type == 'tv':
                    params['types'] = 'tv_series'

            response = self.session.get(
                f"{self.BASE_URL}/autocomplete-search/",
                params=params,
                timeout=10
            )
            response.raise_for_status()

            data = response.json()

            # Watchmode retorna un array de resultados
            results = []
            if isinstance(data, dict) and 'results' in data:
                results = data['results']
            elif isinstance(data, list):
                results = data

            return results

        except requests.exceptions.RequestException as e:
            print(f"Error en Watchmode API (search_title): {e}")
            return None

    def get_title_details(self, watchmode_id):
        """
        Obtener detalles completos de un título por Watchmode ID

        Args:
            watchmode_id: ID interno de Watchmode

        Returns:
            Dict con detalles del título o None si hay error
        """
        try:
            response = self.session.get(
                f"{self.BASE_URL}/title/{watchmode_id}/details/",
                timeout=10
            )
            response.raise_for_status()

            return response.json()

        except requests.exceptions.RequestException as e:
            print(f"Error en Watchmode API (get_title_details): {e}")
            return None

    def get_streaming_sources(self, watchmode_id):
        """
        Obtener fuentes de streaming para un título

        Args:
            watchmode_id: ID interno de Watchmode

        Returns:
            Lista de fuentes de streaming o None si hay error
        """
        try:
            response = self.session.get(
                f"{self.BASE_URL}/title/{watchmode_id}/sources/",
                timeout=10
            )
            response.raise_for_status()

            data = response.json()

            # Parsear y formatear las fuentes
            sources = []
            for source in data:
                sources.append({
                    'name': source.get('name'),
                    'type': source.get('type'),  # subscription, free, rent, buy
                    'region': source.get('region'),
                    'web_url': source.get('web_url'),
                    'format': source.get('format'),  # HD, SD, 4K
                    'price': source.get('price'),
                    'seasons': source.get('seasons')  # Para series
                })

            return sources

        except requests.exceptions.RequestException as e:
            print(f"Error en Watchmode API (get_streaming_sources): {e}")
            return None

    def get_availability_by_title(self, title, year=None, type=None, region='US'):
        """
        Método combinado: buscar título y obtener fuentes de streaming

        Args:
            title: Título de la película o serie
            year: Año (opcional, para mejor coincidencia)
            type: 'movie' o 'tv' (opcional)
            region: Región para fuentes (default: 'US')

        Returns:
            Dict con información y fuentes o None si hay error
        """
        try:
            # Primero buscar el título
            search_results = self.search_title(title, type)

            if not search_results or len(search_results) == 0:
                print(f"Watchmode: No se encontró '{title}'")
                return None

            # Tomar el primer resultado (más relevante)
            # Si tenemos año, intentar filtrar por año
            best_match = search_results[0]

            if year:
                for result in search_results:
                    result_year = result.get('year')
                    if result_year and str(result_year) == str(year):
                        best_match = result
                        break

            watchmode_id = best_match.get('id')
            if not watchmode_id:
                return None

            # Obtener fuentes de streaming
            sources = self.get_streaming_sources(watchmode_id)

            # Filtrar por región si se especifica
            if sources and region:
                sources = [s for s in sources if s.get('region') == region]

            return {
                'watchmode_id': watchmode_id,
                'title': best_match.get('name'),
                'year': best_match.get('year'),
                'type': best_match.get('type'),
                'sources': sources or []
            }

        except Exception as e:
            print(f"Error en get_availability_by_title: {e}")
            return None

    def list_streaming_services(self):
        """
        Listar todos los servicios de streaming disponibles

        Returns:
            Lista de servicios o None si hay error
        """
        try:
            response = self.session.get(
                f"{self.BASE_URL}/sources/",
                timeout=10
            )
            response.raise_for_status()

            return response.json()

        except requests.exceptions.RequestException as e:
            print(f"Error en Watchmode API (list_streaming_services): {e}")
            return None


def get_watchmode_client():
    """
    Factory function para crear instancia de WatchmodeClient

    Returns:
        WatchmodeClient configurado con API key desde variables de entorno

    Raises:
        ValueError: Si WATCHMODE_API_KEY no está configurada
    """
    api_key = os.environ.get('WATCHMODE_API_KEY')
    if not api_key:
        raise ValueError("WATCHMODE_API_KEY no está configurada en variables de entorno")
    return WatchmodeClient(api_key)
