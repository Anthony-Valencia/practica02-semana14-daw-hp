from django.contrib import admin
from django.urls import path
from users import views
from django.http import JsonResponse

# Una vista rápida para la página principal
def home(request):
    return JsonResponse({"mensaje": "Bienvenido al Auth Service de la Farmacia", "status": "OK"})

urlpatterns = [
    path('', home), # <--- Nueva ruta raíz
    path('admin/', admin.site.urls),
    path('api/login/', views.login, name='login'),
    path('api/register/', views.register, name='register'),
    path('health/', views.health, name='health'),
]