"""
Quita marcas de agua de un documento Word (.docx).

Un .docx es un ZIP con XML adentro. Las marcas de agua viven casi siempre
en los encabezados (word/header*.xml) y Word las guarda de tres maneras:

1. Bloque "Watermarks" de la galería (w:sdt con docPartGallery = Watermarks).
2. Formas VML antiguas con id tipo "PowerPlusWaterMarkObject" (texto)
   o "WordPictureWatermark" (imagen).
3. Dibujos DrawingML cuyo nombre contiene "watermark"/"marca de agua".

En "modo profundo" además se eliminan:
4. Imágenes y formas en encabezados/pies colocadas DETRÁS del texto
   (típico de marcas de agua de documentos convertidos o de membretes).
5. El fondo de página del documento (w:background).

El archivo original nunca se modifica: se genera uno nuevo.
"""

import os
import re
import zipfile
from dataclasses import dataclass, field

from lxml import etree

# --- Espacios de nombres usados por Word ---------------------------------
NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "v": "urn:schemas-microsoft-com:vml",
    "o": "urn:schemas-microsoft-com:office:office",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
}

_W = "{%s}" % NS["w"]
_MC = "{%s}" % NS["mc"]

# Partes del ZIP que se revisan
_PATRON_PARTES = re.compile(r"^word/(document|header\d*|footer\d*)\.xml$")

# Palabras que identifican una marca de agua por su id / nombre
_PATRON_NOMBRE_MARCA = re.compile(r"watermark|marca\s*de\s*agua|filigrana", re.IGNORECASE)

# Contenedores que se eliminan completos cuando adentro hay una marca de agua
_CONTENEDORES = {f"{_MC}AlternateContent", f"{_W}pict", f"{_W}drawing", f"{_W}object"}


class MarcaAguaError(Exception):
    """Error al procesar el documento Word."""


@dataclass
class ResultadoLimpieza:
    ruta_salida: str | None
    total_eliminadas: int = 0
    detalle: dict = field(default_factory=dict)  # tipo -> cantidad

    @property
    def encontro_marcas(self) -> bool:
        return self.total_eliminadas > 0


# --- Utilidades -----------------------------------------------------------
def ruta_salida_limpia(docx_path: str, out_dir: str) -> str:
    """Ruta del documento limpio sin sobrescribir archivos existentes."""
    base = os.path.splitext(os.path.basename(docx_path))[0]
    destino = os.path.join(out_dir, f"{base}_sin_marca_de_agua.docx")
    n = 1
    while os.path.exists(destino):
        destino = os.path.join(out_dir, f"{base}_sin_marca_de_agua ({n}).docx")
        n += 1
    return destino


def _contenedor_exterior(elem):
    """Sube hasta el contenedor más externo (AlternateContent > pict/drawing)."""
    objetivo = None
    actual = elem
    while actual is not None:
        if actual.tag in _CONTENEDORES:
            objetivo = actual
        if actual.tag in (f"{_W}p", f"{_W}body", f"{_W}hdr", f"{_W}ftr"):
            break
        actual = actual.getparent()
    return objetivo if objetivo is not None else elem


def _eliminar(elem) -> bool:
    padre = elem.getparent()
    if padre is None:
        return False
    padre.remove(elem)
    return True


def _eliminar_lista(elementos) -> int:
    """Elimina contenedores sin contar dos veces el mismo."""
    vistos = set()
    eliminados = 0
    for e in elementos:
        objetivo = _contenedor_exterior(e)
        if id(objetivo) in vistos or objetivo.getparent() is None:
            continue
        vistos.add(id(objetivo))
        if _eliminar(objetivo):
            eliminados += 1
    return eliminados


def _limpiar_runs_vacios(raiz):
    """Quita runs que quedaron solo con formato (w:rPr) tras borrar la marca."""
    for r in list(raiz.iter(f"{_W}r")):
        hijos = [h for h in r if h.tag != f"{_W}rPr"]
        if not hijos and r.getparent() is not None:
            r.getparent().remove(r)


# --- Detectores -----------------------------------------------------------
def _quitar_bloques_galeria(raiz) -> int:
    bloques = raiz.xpath(
        ".//w:sdt[w:sdtPr/w:docPartObj/w:docPartGallery[@w:val='Watermarks']]",
        namespaces=NS,
    )
    n = 0
    for sdt in bloques:
        if _eliminar(sdt):
            n += 1
    return n


def _quitar_vml(raiz) -> int:
    candidatos = []
    for forma in raiz.xpath(".//v:*", namespaces=NS):
        ident = " ".join(
            filter(None, [forma.get("id"), forma.get(f"{{{NS['o']}}}spid"), forma.get("alt")])
        )
        if ident and _PATRON_NOMBRE_MARCA.search(ident):
            candidatos.append(forma)
    return _eliminar_lista(candidatos)


def _quitar_drawingml(raiz) -> int:
    candidatos = []
    for doc_pr in raiz.xpath(".//wp:docPr", namespaces=NS):
        texto = f"{doc_pr.get('name', '')} {doc_pr.get('descr', '')} {doc_pr.get('title', '')}"
        if _PATRON_NOMBRE_MARCA.search(texto):
            candidatos.append(doc_pr)
    return _eliminar_lista(candidatos)


def _quitar_detras_del_texto(raiz) -> int:
    """Modo profundo: objetos de encabezado/pie que están detrás del texto."""
    candidatos = list(raiz.xpath(".//wp:anchor[@behindDoc='1' or @behindDoc='true']", namespaces=NS))
    for forma in raiz.xpath(".//v:shape | .//v:rect | .//v:roundrect | .//v:oval", namespaces=NS):
        estilo = (forma.get("style") or "").replace(" ", "").lower()
        z = re.search(r"z-index:(-?\d+)", estilo)
        if z and int(z.group(1)) < 0:
            candidatos.append(forma)
    return _eliminar_lista(candidatos)


def _quitar_fondo_pagina(raiz) -> int:
    n = 0
    for bg in raiz.findall(f"{_W}background"):
        if _eliminar(bg):
            n += 1
    return n


# --- Proceso principal ----------------------------------------------------
def _procesar_parte(xml_bytes: bytes, nombre_parte: str, modo_profundo: bool, detalle: dict) -> bytes | None:
    """Devuelve el XML modificado o None si no hubo cambios."""
    parser = etree.XMLParser(remove_blank_text=False, recover=False, huge_tree=True)
    raiz = etree.fromstring(xml_bytes, parser)

    conteos = {
        "Marca de galería de Word": _quitar_bloques_galeria(raiz),
        "Marca de texto/imagen (VML)": _quitar_vml(raiz),
        "Marca de imagen (DrawingML)": _quitar_drawingml(raiz),
    }

    es_encabezado_o_pie = "header" in nombre_parte or "footer" in nombre_parte
    if modo_profundo and es_encabezado_o_pie:
        conteos["Objeto detrás del texto"] = _quitar_detras_del_texto(raiz)
    if modo_profundo and nombre_parte == "word/document.xml":
        conteos["Fondo de página"] = _quitar_fondo_pagina(raiz)

    total = sum(conteos.values())
    if total == 0:
        return None

    for tipo, cant in conteos.items():
        if cant:
            detalle[tipo] = detalle.get(tipo, 0) + cant

    _limpiar_runs_vacios(raiz)
    return etree.tostring(raiz, xml_declaration=True, encoding="UTF-8", standalone=True)


def quitar_marcas_de_agua(docx_path: str, out_dir: str, modo_profundo: bool = False) -> ResultadoLimpieza:
    """
    Genera una copia del .docx sin marcas de agua.

    Si no encuentra ninguna marca, NO crea archivo y devuelve
    ResultadoLimpieza con ruta_salida=None.
    """
    if not os.path.isfile(docx_path):
        raise MarcaAguaError("El archivo Word no existe.")
    if not docx_path.lower().endswith((".docx", ".docm")):
        raise MarcaAguaError(
            "Solo se admiten archivos .docx. Si es un .doc antiguo, ábrelo en Word y "
            "guárdalo como .docx primero."
        )
    if not os.path.isdir(out_dir):
        raise MarcaAguaError("La carpeta de destino no existe.")
    if not zipfile.is_zipfile(docx_path):
        raise MarcaAguaError("El archivo no es un .docx válido o está protegido con contraseña.")

    detalle: dict = {}
    modificadas: dict[str, bytes] = {}

    try:
        with zipfile.ZipFile(docx_path) as zin:
            for nombre in zin.namelist():
                if _PATRON_PARTES.match(nombre):
                    nuevo = _procesar_parte(zin.read(nombre), nombre, modo_profundo, detalle)
                    if nuevo is not None:
                        modificadas[nombre] = nuevo
    except etree.XMLSyntaxError as ex:
        raise MarcaAguaError(f"El documento tiene XML dañado: {ex}") from ex
    except zipfile.BadZipFile as ex:
        raise MarcaAguaError("El archivo .docx está dañado.") from ex

    total = sum(detalle.values())
    if total == 0:
        return ResultadoLimpieza(ruta_salida=None, total_eliminadas=0, detalle={})

    destino = ruta_salida_limpia(docx_path, out_dir)
    with zipfile.ZipFile(docx_path) as zin, zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            datos = modificadas.get(item.filename)
            if datos is None:
                datos = zin.read(item.filename)
            zout.writestr(item, datos, compress_type=zipfile.ZIP_DEFLATED)

    return ResultadoLimpieza(ruta_salida=destino, total_eliminadas=total, detalle=detalle)
