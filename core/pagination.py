"""Paginación por defecto de la API.

Limita la cantidad de registros por respuesta para acotar el consumo de
recursos (OWASP API Security Top 10 — API4: Unrestricted Resource Consumption).
El cliente puede recorrer páginas con ?page=N y ajustar el tamaño con
?page_size=M hasta un máximo.
"""

from rest_framework.pagination import PageNumberPagination


class PaginacionEstandar(PageNumberPagination):
    page_size = 100
    page_size_query_param = "page_size"
    max_page_size = 200
