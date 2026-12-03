from django.contrib import admin
from django.urls import path
from users import views

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Rutas de Auth
    path('api/login/', views.login, name='login'),
    path('api/register/', views.register, name='register'),
    
    # Health Check
    path('health/', views.health, name='health'),
]