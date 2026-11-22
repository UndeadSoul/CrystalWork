"""Hoja de corte: piezas de aluminio a cortar para un proyecto, reutilizando
projects/windowstypes.py. Cada ventana lleva un codigo simple (iniciales del
cliente + numero de ventana) para identificar sus piezas en el taller."""

from decimal import Decimal

from core.catalog import PERFIL_ORDEN
from core.models import VentanaCotizada
from core.pricing import OVERRIDES_PERFIL, _crys_dims

from .windowstypes import calc_windtype_profiles

TIPO_LABELS = dict(VentanaCotizada._meta.get_field("tipo").choices)
COLOR_LABELS = dict(VentanaCotizada._meta.get_field("color").choices)
VIDRIO_LABELS = dict(VentanaCotizada._meta.get_field("vidrio").choices)


def _iniciales(nombre):
    palabras = [p for p in nombre.split() if p]
    if not palabras:
        return "CL"
    iniciales = "".join(p[0] for p in palabras[:3]).upper()
    return iniciales or "CL"


def _orden_perfil(nombre):
    try:
        return PERFIL_ORDEN.index(nombre)
    except ValueError:
        return len(PERFIL_ORDEN)


def hoja_de_corte(proyecto):
    """Filas: [{codigo, tipo_display, color_display, perfil, largo_mm, cantidad}].
    Separadas por ventana fisica: una linea de la cotizacion con cantidad N
    genera N ventanas, cada una con su codigo (iniciales cliente + numero
    correlativo) y sus piezas. Largos en milimetros."""
    iniciales = _iniciales(proyecto.cliente.nombre)
    filas = []
    numero = 0

    for ventana in proyecto.cotizacion.ventanas.order_by("pk"):
        overrides = OVERRIDES_PERFIL.get(ventana.tipo, {})
        perfiles = calc_windtype_profiles(
            ventana.tipo, ventana.ancho_mm, ventana.alto_mm
        )
        perfiles.sort(key=lambda p: _orden_perfil(p["name"]))
        for _ in range(ventana.cantidad):
            numero += 1
            codigo = f"{iniciales}{numero}"
            for p in perfiles:
                filas.append(
                    {
                        "codigo": codigo,
                        "tipo_display": TIPO_LABELS.get(ventana.tipo, ventana.tipo),
                        "color_display": COLOR_LABELS.get(ventana.color, ventana.color),
                        "perfil": overrides.get(p["name"], p["name"]),
                        "largo_mm": round(float(p["length"]) * 1000),
                        "cantidad": p["cant"],
                    }
                )
    return filas


def vidrios_de_corte(proyecto):
    """Filas: [{codigo, tipo_display, vidrio_display, ancho_mm, alto_mm, cantidad}].
    Cristales (vidrios) a cortar por ventana. Las medidas son las mismas que usa
    el calculo de precio: cada hoja mide (ancho_ventana/2 - desc) x
    (alto_ventana - desc) segun el tipo; la corredera lleva 2 hojas. Usa el mismo
    codigo por ventana que `hoja_de_corte` (iniciales cliente + numero). Los tipos
    sin cristal definido (p. ej. Linea 42) no generan filas. Medidas en mm."""
    iniciales = _iniciales(proyecto.cliente.nombre)
    filas = []
    numero = 0

    for ventana in proyecto.cotizacion.ventanas.order_by("pk"):
        crys = _crys_dims(
            ventana.tipo,
            Decimal(ventana.ancho_mm) / 1000,
            Decimal(ventana.alto_mm) / 1000,
        )
        for _ in range(ventana.cantidad):
            numero += 1
            if crys is None:
                continue
            filas.append(
                {
                    "codigo": f"{iniciales}{numero}",
                    "tipo_display": TIPO_LABELS.get(ventana.tipo, ventana.tipo),
                    "vidrio_display": VIDRIO_LABELS.get(ventana.vidrio, ventana.vidrio),
                    "ancho_mm": round(float(crys[0]) * 1000),
                    "alto_mm": round(float(crys[1]) * 1000),
                    "cantidad": 2,
                }
            )
    return filas
