"""Conversión de PDF a Word (.docx)."""

from .convertidor import (
    PdfProtegidoError,
    ConversionError,
    pdf_requiere_clave,
    ruta_salida_docx,
    convertir_pdf_a_word,
)

__all__ = [
    "PdfProtegidoError",
    "ConversionError",
    "pdf_requiere_clave",
    "ruta_salida_docx",
    "convertir_pdf_a_word",
]
