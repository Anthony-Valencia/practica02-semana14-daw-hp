from django.contrib import admin

from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'principio_activo', 'precio', 'stock')
    search_fields = ('nombre', 'principio_activo')
    list_filter = ('principio_activo',)