"""
Cliente inter-servicio con:
  - requests.Session reutilizable
  - Retry(total=3, backoff_factor=0.5, status_forcelist=[500,502,503,504])
  - timeout configurable (default 3s)
  - X-Request-ID generado con uuid4() si no se pasa
"""
import logging
import os
import uuid

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger('catalog.client')

_retry = Retry(
    total=3,
    backoff_factor=0.5,
    status_forcelist=[500, 502, 503, 504],
    allowed_methods=frozenset(['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'HEAD', 'OPTIONS']),
    raise_on_status=False,  # devolvemos la última respuesta en vez de excepción
)

session = requests.Session()
_adapter = HTTPAdapter(max_retries=_retry, pool_connections=10, pool_maxsize=10)
session.mount('http://', _adapter)
session.mount('https://', _adapter)


def call_auth_service(endpoint: str, headers: dict = None, timeout: float = 3.0):
    """Llama a auth-service. Devuelve requests.Response o dict de error."""
    base = os.getenv('AUTH_SERVICE_URL', 'http://auth-service:8000').rstrip('/')
    url = f"{base}{endpoint}"
    hdrs = dict(headers or {})
    hdrs.setdefault('X-Request-ID', uuid.uuid4().hex)

    try:
        resp = session.get(url, headers=hdrs, timeout=timeout)
        logger.info(
            "call_auth_service method=GET url=%s status=%s rid=%s",
            url, resp.status_code, hdrs['X-Request-ID'],
        )
        return resp
    except requests.RequestException as exc:
        logger.warning(
            "call_auth_service_failed url=%s err=%s rid=%s",
            url, exc, hdrs['X-Request-ID'],
        )
        return {
            'error': str(exc),
            'status': 503,
            'x_request_id': hdrs['X-Request-ID'],
        }