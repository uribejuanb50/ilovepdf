"""Ventana principal: encabezado corporativo + pestañas de herramientas."""

import tkinter as tk

from . import tema
from .componentes import BarraPestanas
from .pantalla_pdf_word import PantallaPdfAWord
from .pantalla_marca_agua import PantallaMarcaAgua

# Registro de herramientas: (clave, texto de la pestaña, clase de la pantalla).
# Para agregar una herramienta nueva basta con añadirla aquí.
HERRAMIENTAS = [
    ("pdf_word", "PDF a Word", PantallaPdfAWord),
    ("marca_agua", "Quitar marca de agua (Word)", PantallaMarcaAgua),
]


class AplicacionDocumentos(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Herramientas de Documentos")
        self.geometry("680x640")
        self.resizable(False, False)
        self.configure(bg=tema.BLANCO)

        tema.configurar_estilos(self)
        self._construir_encabezado()

        self.contenedor = tk.Frame(self, bg=tema.BLANCO)
        self.pestanas = BarraPestanas(self, [(c, t) for c, t, _ in HERRAMIENTAS], self._cambiar_herramienta)
        self.pestanas.pack(fill="x", padx=40)
        self.contenedor.pack(fill="both", expand=True, padx=40, pady=(10, 20))

        self.vistas = {clave: clase(self.contenedor) for clave, _, clase in HERRAMIENTAS}
        self.pestanas.seleccionar(HERRAMIENTAS[0][0])

    def _construir_encabezado(self):
        encabezado = tk.Frame(self, bg=tema.BLANCO, height=60)
        encabezado.pack(fill="x", padx=40, pady=(20, 0))
        tk.Label(encabezado, text="Document Tools", font=tema.F_TITULO,
                 bg=tema.BLANCO, fg=tema.NEGRO).pack(side="left", anchor="w")
        tk.Label(encabezado, text="claro", font=tema.F_MARCA,
                 bg=tema.BLANCO, fg=tema.ROJO).pack(side="right", anchor="e")
        tk.Frame(self, bg=tema.GRIS_LINEA, height=1).pack(fill="x", padx=40, pady=(10, 0))

    def _cambiar_herramienta(self, clave):
        for vista in self.vistas.values():
            vista.pack_forget()
        self.vistas[clave].pack(fill="both", expand=True)
