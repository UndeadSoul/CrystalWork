import os

from django.conf import settings
from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView

from users.views import TokenEmpresaActivaView


# Ruta del admin de Django:
#   - En desarrollo (DEBUG=True): siempre en /admin/.
#   - En produccion (DEBUG=False): NO se expone en /admin/ para evitar intentos
#     de login externos en la ruta conocida. Solo queda accesible si se define
#     ADMIN_URL con una ruta secreta (p. ej. ADMIN_URL="panel-x7k2"); si no se
#     define, el admin no se monta y /admin/ responde 404.
if settings.DEBUG:
    admin_path = "admin/"
else:
    admin_url = os.environ.get("ADMIN_URL", "").strip().strip("/")
    admin_path = f"{admin_url}/" if admin_url else None


urlpatterns = [
    # Autenticacion (JWT)
    path("api/token/", TokenEmpresaActivaView.as_view(), name="get_token"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="refresh"),
    path("api-auth/", include("rest_framework.urls")),

    # Dominio
    path("api/", include("api.urls")),
    path("api/", include("users.urls")),
    path("api/", include("core.urls")),
    path("api/", include("projects.urls")),
    path("api/", include("analytics.urls")),
    path("api/", include("alerts.urls")),
]

if admin_path is not None:
    urlpatterns.insert(0, path(admin_path, admin.site.urls))
