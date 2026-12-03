import logging

from django.db import connection
from django_ratelimit.decorators import ratelimit
from rest_framework.decorators import api_view
from rest_framework.response import Response

from utils.client import call_auth_service
from .models import Product
from .serializers import ProductSerializer

logger = logging.getLogger('catalog.views')


# ------------------------------------------------------------------
# Rate limit key: por user_id (viene del JWT), fallback a IP
# ------------------------------------------------------------------
def _rate_key(group, request):
    uid = getattr(request, 'user_id', None)
    if uid:
        return f'user:{uid}'
    ip = request.META.get('REMOTE_ADDR', '0.0.0.0')
    return f'ip:{ip}'


# ------------------------------------------------------------------
# GET /api/products/  (rate limit 20 req/min por usuario)
# ------------------------------------------------------------------
@ratelimit(key=_rate_key, rate='20/m', method='GET', block=False)
@api_view(['GET'])
def product_list(request):
    if getattr(request, 'limited', False):
        rid = getattr(request, 'request_id', '-')
        logger.warning("rate_limit_hit path=%s rid=%s", request.path, rid)
        return Response(
            {'error': 'Rate limit exceeded', 'status': 429, 'x_request_id': rid},
            status=429,
        )

    qs = Product.objects.all().order_by('id')
    data = ProductSerializer(qs, many=True).data
    return Response({
        'count': len(data),
        'results': data,
        'x_request_id': getattr(request, 'request_id', '-'),
    })


# ------------------------------------------------------------------
# GET /api/products/<id>/
# ------------------------------------------------------------------
@api_view(['GET'])
def product_detail(request, pk: int):
    try:
        product = Product.objects.get(pk=pk)
    except Product.DoesNotExist:
        return Response(
            {'error': 'Product not found', 'status': 404,
             'x_request_id': getattr(request, 'request_id', '-')},
            status=404,
        )
    return Response(ProductSerializer(product).data)


# ------------------------------------------------------------------
# GET /health/  → valida DB local + ping a auth-service/health/
# ------------------------------------------------------------------
@api_view(['GET'])
def health(request):
    checks = {}
    healthy = True

    # 1) DB local
    try:
        with connection.cursor() as cur:
            cur.execute('SELECT 1')
            cur.fetchone()
        checks['db'] = 'ok'
    except Exception as exc:
        checks['db'] = f'error: {exc}'
        healthy = False

    # 2) Dependencia: auth-service
    resp = call_auth_service('/health/', timeout=2.0)
    if hasattr(resp, 'status_code'):
        checks['auth_service'] = 'ok' if resp.status_code == 200 else f'status_{resp.status_code}'
    else:
        checks['auth_service'] = 'unreachable'

    # Decisión: si la DB falla → 503 (crítico local).
    # Si auth falla pero la DB está ok, respondemos 200 'degraded'
    # porque la validación JWT es stateless y el servicio sigue
    # operando con el JWT_SECRET compartido.
    status_code = 200 if healthy else 503
    body = {
        'status': 'healthy' if healthy and checks['auth_service'] == 'ok'
                  else ('degraded' if healthy else 'unhealthy'),
        'service': 'catalog-service',
        'checks': checks,
        'x_request_id': getattr(request, 'request_id', '-'),
    }
    return Response(body, status=status_code)