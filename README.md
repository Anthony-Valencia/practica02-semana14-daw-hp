# Ecosistema de Microservicios - Farmacia 💊

Este proyecto implementa una arquitectura de microservicios para una farmacia, separando la autenticación de usuarios (clientes y químicos) del catálogo de medicamentos.

## 👨‍💻 Mi Rol: Arquitecto de Microservicios & Seguridad (Auth)
He desarrollado el **`auth-service`**, encargado de:
- Gestión de usuarios con roles (`cliente`, `quimico`).
- Emisión de tokens JWT firmados (HS256) con expiración.
- Endpoint de Health Check (`/health/`) para validar la conexión a la base de datos.
- Contenedorización segura con Docker (Multi-stage build, usuario no-root, Gunicorn).

## 📡 Matriz de Comunicación (Auth Service)

| Método | Endpoint | Descripción | Headers Requeridos | Request Body | Response (Éxito) |
|--------|----------|-------------|--------------------|--------------|------------------|
| `POST` | `/api/login/` | Autentica y emite JWT | `Content-Type: application/json` | `{"username": "...", "password": "..."}` | `200 OK` (Token y Rol) |
| `POST` | `/api/register/` | Registra un nuevo usuario | `Content-Type: application/json` | `{"username": "...", "password": "...", "role": "cliente"}` | `201 Created` |
| `GET`  | `/health/` | Valida estado del servicio y DB | Ninguno | Ninguno | `200 OK` (healthy) / `503` |

## 🛡️ Decisiones Técnicas (Seguridad)
- **JWT Stateless:** Se usa `PyJWT` con algoritmo HS256. El token incluye `user_id`, `role`, `exp` (expiración) y `iat` (fecha de emisión). Esto permite que el `catalog-service` valide el token sin consultar a la base de datos de auth.
- **Health Check Real:** El endpoint `/health/` ejecuta un `SELECT 1` a la base de datos para asegurar que el contenedor no reciba tráfico si la DB está caída (ideal para los `readinessProbes` de K8s).
- **Contenedores Seguros:** El `Dockerfile` usa multi-stage para no llevar el compilador de C a producción y crea el usuario `appuser` para evitar que el proceso corra como root.