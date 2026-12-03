"""
Middleware de autenticación JWT + propagación de X-Request-ID.
Reglas:
  - /health/ y /admin/ y /static/ están exentos.
  - Header Authorization: Bearer <token> obligatorio en el resto.
  - 401 si falta o expiró, 403 si la firma es inválida (según guía).
  - Genera X-Request-ID si no viene y lo devuelve en la respuesta.
"""
import logging
import uuid

import jwt
from django.conf import settings
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger('catalog.request')

EXEMPT_PREFIXES = ('/health/', '/admin/', '/static/', '/favicon.ico')


class JWTAuthMiddleware(MiddlewareMixin):
    def process_request(self, request):
        # 1) X-Request-ID: leer o generar
        rid = request.headers.get('X-Request-ID') or uuid.uuid4().hex
        request.request_id = rid
        # Disponible también vía request.META para logging/uso interno
        request.META['HTTP_X_REQUEST_ID'] = rid

        # 2) Rutas exentas
        if any(request.path.startswith(p) for p in EXEMPT_PREFIXES):
            return None

        # 3) Extraer token
        auth = request.headers.get('Authorization', '')
        if not auth.startswith('Bearer '):
            logger.warning("auth_missing path=%s rid=%s", request.path, rid)
            return self._err('Token missing', 401, rid)

        token = auth.split(' ', 1)[1].strip()
        if not token:
            logger.warning("auth_empty path=%s rid=%s", request.path, rid)
            return self._err('Token missing', 401, rid)

        # 4) Validar
        try:
            payload = jwt.decode(
                token,
                settings.JWT_SECRET,
                algorithms=[settings.JWT_ALGORITHM],
            )
        except jwt.ExpiredSignatureError:
            logger.warning("auth_expired path=%s rid=%s", request.path, rid)
            return self._err('Token expired', 401, rid)
        except jwt.InvalidTokenError as exc:
            logger.warning("auth_invalid path=%s rid=%s err=%s", request.path, rid, exc)
            return self._err('Invalid token', 403, rid)

        # 5) Propagar identidad al request
        request.jwt_payload = payload
        request.user_id = payload.get('user_id')
        request.user_role = payload.get('role')
        logger.info(
            "auth_ok user_id=%s role=%s path=%s rid=%s",
            request.user_id, request.user_role, request.path, rid,
        )
        return None

    def process_response(self, request, response):
        rid = getattr(request, 'request_id', None)
        if rid:
            response['X-Request-ID'] = rid
        return response

    @staticmethod
    def _err(message: str, code: int, rid: str) -> JsonResponse:
        return JsonResponse(
            {'error': message, 'status': code, 'x_request_id': rid},
            status=code,
        )


class RequestIdLogFilter(logging.Filter):
    """Inyecta request_id en el record de logging (si no existe, '-')."""
    def filter(self, record):
        if not hasattr(record, 'request_id'):
            record.request_id = '-'
        return True