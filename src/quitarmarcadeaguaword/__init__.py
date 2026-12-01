"""Eliminación de marcas de agua en documentos Word (.docx)."""

from .quitador import (
    MarcaAguaError,
    ResultadoLimpieza,
    ruta_salida_limpia,
    quitar_marcas_de_agua,
)

__all__ = [
    "MarcaAguaError",
    "ResultadoLimpieza",
    "ruta_salida_limpia",
    "quitar_marcas_de_agua",
]
