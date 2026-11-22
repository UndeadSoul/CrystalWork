"""
Django settings for config project.
"""

from pathlib import Path
from datetime import timedelta
from corsheaders.defaults import default_headers
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv
import os
import sys

load_dotenv()

# El runner de pruebas de Django fuerza DEBUG=False; esta bandera permite
# relajar en pruebas lo que solo debe activarse en producción real (redirección
# HTTPS, límites de tasa), sin lo cual casi todas las pruebas fallarían.
TESTING = "test" in sys.argv


# ============================================================
# BASE
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

# ============================================================
# RESTFramework
# ============================================================

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "users.auth.JWTEmpresaActivaAuthentication",
    ),
    # Por defecto solo usuarios de una empresa (el administrador del sistema
    # no ve datos operativos). Ver core/permissions.py.
    "DEFAULT_PERMISSION_CLASSES": [
        "core.permissions.EsUsuarioDeEmpresa",
    ],
    "EXCEPTION_HANDLER": "core.exceptions.custom_exception_handler",
    # Paginación: acota el tamaño de las respuestas de listado (OWASP API4).
    "DEFAULT_PAGINATION_CLASS": "core.pagination.PaginacionEstandar",
    "PAGE_SIZE": 100,
    # Límite de tasa (OWASP API4 / API2 fuerza bruta). Valores holgados: son
    # una red de seguridad, no un límite de uso normal. El login tiene su
    # propio tope (scope "login", ver users/views.py).
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": "120/min",
        "user": "10000/hour",
        "login": "10/min",
    },
}

# En pruebas se desactiva el throttling (los tests hacen muchos logins/requests
# seguidos). None conserva las claves (el scope "login" las requiere) sin limitar.
if TESTING:
    REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"] = {
        "anon": None,
        "user": None,
        "login": None,
    }

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=30),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
    # Registra el "último ingreso" del usuario al iniciar sesión (por defecto
    # SimpleJWT no lo actualiza).
    "UPDATE_LAST_LOGIN": True,
    # Al refrescar se emite un nuevo refresh token y el anterior se invalida
    # (blacklist). Permite revocar sesiones y acota el robo de tokens (OWASP
    # API2). Requiere la app token_blacklist (INSTALLED_APPS) y que el cliente
    # guarde el refresh rotado (crystalworkfe/src/api.js).
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
}


# ============================================================
# SECURITY
# ============================================================

SECRET_KEY = os.environ.get(
    "SECRET_KEY",
    "django-insecure-local-development-key"
)

DEBUG = os.environ.get("DEBUG", "False").lower() == "true"

# Renderizado de la API: en produccion solo JSON. La interfaz "browsable" de
# DRF (HTML) se habilita unicamente en desarrollo (DEBUG=True); asi, en
# produccion, abrir un endpoint con el navegador devuelve JSON en vez de la
# interfaz estilizada de DRF. (Se define aqui porque depende de DEBUG.)
REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"] = [
    "rest_framework.renderers.JSONRenderer",
]
if DEBUG:
    REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"].append(
        "rest_framework.renderers.BrowsableAPIRenderer"
    )

# Límite del tamaño del cuerpo de las peticiones (OWASP API4): evita payloads
# enormes. Las cotizaciones y el catálogo son pequeños; 2,5 MB es de sobra.
DATA_UPLOAD_MAX_MEMORY_SIZE = 2_621_440  # 2,5 MB
DATA_UPLOAD_MAX_NUMBER_FIELDS = 2000


# ============================================================
# ALLOWED HOSTS
# ============================================================

# Desarrollo local. En producción se agregan por la variable de entorno
# ALLOWED_HOSTS (hosts separados por coma).
ALLOWED_HOSTS = [
    "localhost",
    "127.0.0.1",
]

extra_hosts = os.environ.get("ALLOWED_HOSTS", "")

if extra_hosts:
    ALLOWED_HOSTS.extend(
        host.strip()
        for host in extra_hosts.split(",")
        if host.strip()
    )


# ============================================================
# CSRF
# ============================================================

CSRF_TRUSTED_ORIGINS = [
    "http://localhost",
    "http://127.0.0.1",
]


extra_csrf_origins = os.environ.get(
    "CSRF_TRUSTED_ORIGINS",
    ""
)

if extra_csrf_origins:
    CSRF_TRUSTED_ORIGINS.extend(
        origin.strip()
        for origin in extra_csrf_origins.split(",")
        if origin.strip()
    )


# ============================================================
# APPLICATIONS
# ============================================================

INSTALLED_APPS = [
    # Django
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Custom
    "alerts",       #Aplicación para alertas y notificaciones
    "analytics",    #Aplicación para analítica y métricas (BI)
    "core",         #Aplicación principal, contiene la cotizacion, proyectos, clientes, ventanas, materiales, etc.
    "projects",     #Aplicación que contiene el modulo temporal de hoja de corte
    "users",        #Aplicacion para control de usuarios, empresas, empleados y permisos

    "api",
    "rest_framework",
    "rest_framework_simplejwt.token_blacklist",
    "corsheaders",
]


# ============================================================
# MIDDLEWARE
# ============================================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    # Zona horaria del navegador para los textos con hora (core/zona.py).
    "core.zona.ZonaClienteMiddleware",
]


# ============================================================
# URLS
# ============================================================

ROOT_URLCONF = "config.urls"


# ============================================================
# TEMPLATES
# ============================================================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


# ============================================================
# WSGI
# ============================================================

WSGI_APPLICATION = "config.wsgi.application"


# ============================================================
# DATABASE
# ============================================================

# SQLite queda como opción local cuando no se configura PostgreSQL. Si se
# configura cualquier variable de PostgreSQL, exigimos el resto para evitar
# que una configuración incompleta use SQLite sin avisar. En producción se
# recomienda PostgreSQL (SQLite no es apto para despliegues serverless ni con
# múltiples procesos).
postgres_required = (
    "POSTGRES_DB",
    "POSTGRES_USER",
    "POSTGRES_PASSWORD",
    "POSTGRES_HOST",
)
postgres_configured = any(name in os.environ for name in postgres_required)

if postgres_configured:
    missing_postgres_settings = [
        name for name in postgres_required if not os.environ.get(name)
    ]
    if missing_postgres_settings:
        raise ImproperlyConfigured(
            "Faltan variables para conectar a PostgreSQL: "
            + ", ".join(missing_postgres_settings)
        )

    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ["POSTGRES_DB"],
            "USER": os.environ["POSTGRES_USER"],
            "PASSWORD": os.environ["POSTGRES_PASSWORD"],
            "HOST": os.environ["POSTGRES_HOST"],
            "PORT": os.environ.get("POSTGRES_PORT", "5432"),
            "CONN_MAX_AGE": int(os.environ.get("POSTGRES_CONN_MAX_AGE", "60")),
            "CONN_HEALTH_CHECKS": True,
            "OPTIONS": {
                "connect_timeout": int(
                    os.environ.get("POSTGRES_CONNECT_TIMEOUT", "10")
                ),
                "sslmode": os.environ.get("POSTGRES_SSLMODE", "require"),
            },
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
            # SQLite admite un solo escritor a la vez. Como el front guarda
            # varias filas en paralelo (edicion en bloque) y runserver es
            # multihilo, sin esto la segunda escritura falla al instante con
            # "database is locked". WAL deja leer mientras alguien escribe;
            # busy_timeout hace que el escritor que llega segundo ESPERE (hasta
            # 20 s) en vez de fallar; transaction_mode=IMMEDIATE toma el lock de
            # escritura al abrir la transaccion, evitando el bloqueo al pasar de
            # lectura a escritura. (Django 5.1+.)
            "OPTIONS": {
                "timeout": 20,
                "transaction_mode": "IMMEDIATE",
                "init_command": (
                    "PRAGMA journal_mode=WAL;"
                    "PRAGMA synchronous=NORMAL;"
                    "PRAGMA busy_timeout=20000;"
                ),
            },
        }
    }


# ============================================================
# AUTH
# ============================================================

AUTH_USER_MODEL = "users.Usuario"


# ============================================================
# PASSWORD VALIDATION
# ============================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator"
        ),
    },
]


# ============================================================
# INTERNATIONALIZATION
# ============================================================

LANGUAGE_CODE = "es-es"

TIME_ZONE = "America/Santiago"

USE_I18N = True

USE_TZ = True


# ============================================================
# STATIC FILES
# ============================================================

STATIC_URL = "static/"


# ============================================================
# CORS
# ============================================================

# Si se definen orígenes en CORS_ALLOWED_ORIGINS (separados por coma, con
# esquema; ej. https://app.midominio.cl), solo esos pueden consumir la API desde
# un navegador. Si la variable está vacía, se permiten todos (comodidad en
# desarrollo y en despliegues por HTTP). OWASP API8 / A05.
# IMPORTANTE: en producción define CORS_ALLOWED_ORIGINS para no dejar la API
# abierta a cualquier origen.
cors_origins = [
    o.strip()
    for o in os.environ.get("CORS_ALLOWED_ORIGINS", "").split(",")
    if o.strip()
]
if cors_origins:
    CORS_ALLOW_ALL_ORIGINS = False
    CORS_ALLOWED_ORIGINS = cors_origins
else:
    CORS_ALLOW_ALL_ORIGINS = True

CORS_ALLOW_CREDENTIALS = True
# Cabecera con la zona horaria del navegador (core/zona.py).
CORS_ALLOW_HEADERS = (*default_headers, "x-zona-horaria")


# ============================================================
# SEGURIDAD DE TRANSPORTE (HTTPS)
# ============================================================

# Se activa SOLO con ENABLE_HTTPS=True, pensado para un despliegue tras HTTPS
# (un reverse proxy / plataforma termina TLS y reenvía X-Forwarded-Proto). Por
# defecto apagado, para permitir el uso por HTTP. No se ata a DEBUG a propósito:
# así se puede correr con DEBUG=False por HTTP (y el runner de tests también).
ENABLE_HTTPS = os.environ.get("ENABLE_HTTPS", "False").lower() == "true"
if ENABLE_HTTPS:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 365
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True