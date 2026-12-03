from django.db import migrations

SEED = [
    ('Paracetamol 500mg',  'Paracetamol',  '2.50', 100),
    ('Ibuprofeno 400mg',   'Ibuprofeno',   '3.20',  80),
    ('Amoxicilina 500mg',  'Amoxicilina',  '5.80',  40),
    ('Loratadina 10mg',    'Loratadina',   '1.90', 120),
    ('Omeprazol 20mg',     'Omeprazol',    '4.10',  60),
]


def seed(apps, schema_editor):
    Product = apps.get_model('products', 'Product')
    for nombre, principio, precio, stock in SEED:
        Product.objects.get_or_create(
            nombre=nombre,
            defaults={'principio_activo': principio,
                      'precio': precio,
                      'stock': stock},
        )


def unseed(apps, schema_editor):
    Product = apps.get_model('products', 'Product')
    Product.objects.filter(nombre__in=[s[0] for s in SEED]).delete()


class Migration(migrations.Migration):
    dependencies = [('products', '0001_initial')]
    operations = [migrations.RunPython(seed, unseed)]