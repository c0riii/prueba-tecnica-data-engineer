"""Descarga el catálogo público de brechas de Have I Been Pwned."""

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class BreachApiClient:
    """Descarga los datos de la API. No los transforma ni los guarda."""

    URL = "https://haveibeenpwned.com/api/v3/breaches"

    def __init__(self, timeout: int = 30) -> None:
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers["User-Agent"] = "breach_pipeline"

        # Reintento solo los errores temporales, esperando más cada vez.
        retry = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        self.session.mount("https://", HTTPAdapter(max_retries=retry))

    def fetch(self) -> list[dict]:
        """Devuelve todas las brechas."""
        response = self.session.get(self.URL, timeout=self.timeout)
        response.raise_for_status()

        breaches = response.json()
        # Si llega vacío, prefiero que falle a cargar una tabla sin datos.
        if not isinstance(breaches, list) or not breaches:
            raise ValueError("La API no ha devuelto una lista de brechas.")
        return breaches
