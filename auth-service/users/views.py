import jwt
import datetime
from django.conf import settings
from django.contrib.auth import authenticate
from django.db import connection
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import User

# ---------------------------------------------------------
# 1. ENDPOINT DE LOGIN (Emite el JWT)
# ---------------------------------------------------------
@api_view(['POST'])
def login(request):
    username = request.data.get('username')
    password = request.data.get('password')

    if not username or not password:
        return Response({'error': 'Faltan credenciales'}, status=status.HTTP_400_BAD_REQUEST)

    user = authenticate(username=username, password=password)
    
    if user is not None:
        # Generar el token JWT
        payload = {
            'user_id': user.id,
            'role': user.role,  # Cliente o químico
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=settings.JWT_EXP_HOURS),
            'iat': datetime.datetime.utcnow(),
        }
        token = jwt.encode(payload, settings.JWT_SECRET, algorithm='HS256')
        
        return Response({
            'message': 'Login exitoso',
            'token': token,
            'role': user.role
        }, status=status.HTTP_200_OK)
    
    return Response({'error': 'Credenciales inválidas'}, status=status.HTTP_401_UNAUTHORIZED)


# ---------------------------------------------------------
# 2. ENDPOINT DE REGISTRO (Opcional, para crear usuarios)
# ---------------------------------------------------------
@api_view(['POST'])
def register(request):
    username = request.data.get('username')
    password = request.data.get('password')
    email = request.data.get('email', '')
    role = request.data.get('role', 'cliente')

    if User.objects.filter(username=username).exists():
        return Response({'error': 'El usuario ya existe'}, status=status.HTTP_400_BAD_REQUEST)

    if role not in ['cliente', 'quimico']:
        return Response({'error': 'Rol inválido'}, status=status.HTTP_400_BAD_REQUEST)

    user = User.objects.create_user(username=username, email=email, password=password, role=role)
    return Response({'message': 'Usuario creado', 'username': user.username, 'role': user.role}, status=status.HTTP_201_CREATED)


# ---------------------------------------------------------
# 3. ENDPOINT DE HEALTH CHECK (Verifica la DB)
# ---------------------------------------------------------
@api_view(['GET'])
def health(request):
    try:
        # Comprobar conexión a la base de datos
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            row = cursor.fetchone()
        
        return Response({
            'status': 'healthy',
            'service': 'auth-service',
            'db': 'connected'
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'status': 'unhealthy',
            'service': 'auth-service',
            'db': str(e)
        }, status=status.HTTP_503_SERVICE_UNAVAILABLE)