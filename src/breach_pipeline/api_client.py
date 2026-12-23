"""Descarga el catálogo público de brechas de Have I Been Pwned."""

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class BreachApiClient:
    """Cliente de la API. Solo descarga: no transforma ni guarda datos."""

    URL = "https://haveibeenpwned.com/api/v3/breaches"

    def __init__(self, timeout: int = 30) -> None:
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers["User-Agent"] = "breach_pipeline"

        # Reintenta solo errores temporales, con esperas crecientes.
        retry = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        self.session.mount("https://", HTTPAdapter(max_retries=retry))

    def fetch(self) -> list[dict]:
        """Devuelve todas las brechas. Falla si la respuesta no es válida."""
        response = self.session.get(self.URL, timeout=self.timeout)
        response.raise_for_status()

        breaches = response.json()
        if not isinstance(breaches, list) or not breaches:
            raise ValueError("La API no ha devuelto una lista de brechas.")
        return breaches
