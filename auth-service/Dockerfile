# ==========================================
# ETAPA 1: BUILDER (Instalación de dependencias)
# ==========================================
FROM python:3.11-slim AS builder

WORKDIR /app

# Evitar que Python escriba archivos .pyc en el disco
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Instalar dependencias del sistema necesarias para compilar (psycopg2)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
# Instalar dependencias en una carpeta aislada para luego copiarla
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt


# ==========================================
# ETAPA 2: RUNTIME (Imagen final ligera)
# ==========================================
FROM python:3.11-slim

WORKDIR /app

# Instalar solo las librerías del sistema necesarias para ejecutar (no compilar)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# Copiar los paquetes pre-compilados desde la etapa builder
COPY --from=builder /app/wheels /wheels
COPY --from=builder /app/requirements.txt .
RUN pip install --no-cache /wheels/*

# Copiar el código fuente
COPY . .

# Seguridad: Crear un usuario no-root y darle permisos
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

# Exponer el puerto
EXPOSE 8000

# Ejecutar con Gunicorn (Servidor de producción)
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "core.wsgi:application"]