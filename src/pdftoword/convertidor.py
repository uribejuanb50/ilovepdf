"""
Lógica de conversión PDF -> Word.

Este módulo no sabe nada de la interfaz: recibe rutas, devuelve rutas y
lanza excepciones claras. Así se puede usar desde la UI, desde un script
o desde pruebas.
"""

import os

from pdf2docx import Converter

try:
    import fitz  # PyMuPDF (lo instala pdf2docx)
except ImportError:  # pragma: no cover
    fitz = None


class ConversionError(Exception):
    """Error genérico durante la conversión."""


class PdfProtegidoError(ConversionError):
    """El PDF está cifrado y la clave falta o es incorrecta."""

    def __init__(self, mensaje: str, clave_incorrecta: bool = False):
        super().__init__(mensaje)
        self.clave_incorrecta = clave_incorrecta


_PALABRAS_CLAVE_CIFRADO = ("password", "encrypted", "authenticate")


def pdf_requiere_clave(pdf_path: str) -> bool:
    """Indica si el PDF necesita contraseña para abrirse."""
    if fitz is None:
        return False
    try:
        with fitz.open(pdf_path) as doc:
            return bool(doc.needs_pass)
    except Exception:
        return False


def _clave_es_valida(pdf_path: str, password: str) -> bool:
    if fitz is None:
        return True
    with fitz.open(pdf_path) as doc:
        return not doc.needs_pass or bool(doc.authenticate(password))


def ruta_salida_docx(pdf_path: str, out_dir: str) -> str:
    """Construye la ruta del .docx de salida sin sobrescribir archivos existentes."""
    base = os.path.splitext(os.path.basename(pdf_path))[0]
    destino = os.path.join(out_dir, f"{base}.docx")
    n = 1
    while os.path.exists(destino):
        destino = os.path.join(out_dir, f"{base} ({n}).docx")
        n += 1
    return destino


def convertir_pdf_a_word(pdf_path: str, out_dir: str, password: str | None = None) -> str:
    """
    Convierte un PDF a .docx y devuelve la ruta del archivo generado.

    Lanza:
        PdfProtegidoError: si el PDF pide clave y no se dio, o la clave es incorrecta.
        ConversionError: cualquier otro fallo.
    """
    if not os.path.isfile(pdf_path):
        raise ConversionError("El archivo PDF no existe.")
    if not os.path.isdir(out_dir):
        raise ConversionError("La carpeta de destino no existe.")

    if pdf_requiere_clave(pdf_path):
        if password is None:
            raise PdfProtegidoError("El PDF está protegido con contraseña.")
        if not _clave_es_valida(pdf_path, password):
            raise PdfProtegidoError("La contraseña es incorrecta.", clave_incorrecta=True)

    docx_path = ruta_salida_docx(pdf_path, out_dir)

    cv = None
    try:
        cv = Converter(pdf_path, password=password)
        cv.convert(docx_path, start=0, end=None)
    except Exception as ex:
        texto = str(ex).lower()
        if any(p in texto for p in _PALABRAS_CLAVE_CIFRADO):
            raise PdfProtegidoError(
                "El PDF está protegido con contraseña.",
                clave_incorrecta=password is not None,
            ) from ex
        raise ConversionError(f"Error durante la conversión: {ex}") from ex
    finally:
        if cv is not None:
            try:
                cv.close()
            except Exception:
                pass

    return docx_path
