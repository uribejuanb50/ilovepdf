"""Pestaña: Quitar marca de agua de Word."""

import os
import tkinter as tk
from tkinter import ttk, messagebox

from src.quitarmarcadeaguaword import quitar_marcas_de_agua

from . import tema
from .componentes import CampoRuta, ejecutar_en_segundo_plano
from .herramienta_base import HerramientaBase


class PantallaMarcaAgua(HerramientaBase):
    subtitulo = "Selecciona el documento Word (.docx) al que quieres quitarle las marcas de agua"
    texto_boton = "Quitar marcas de agua"
    texto_volver = "Limpiar otro archivo"

    def construir_campos(self, contenedor):
        self.docx_path = tk.StringVar()
        self.output_dir = tk.StringVar()
        self.modo_profundo = tk.BooleanVar(value=False)

        CampoRuta(contenedor, "Documento Word de origen", self.docx_path,
                  tipos_archivo=[("Documentos Word", "*.docx *.docm")],
                  al_elegir=self._sugerir_carpeta).pack(fill="x", pady=(0, 16))
        CampoRuta(contenedor, "Carpeta de destino", self.output_dir,
                  modo="carpeta").pack(fill="x", pady=(0, 14))

        ttk.Checkbutton(contenedor, text="Modo profundo", variable=self.modo_profundo).pack(anchor="w")
        tk.Label(
            contenedor,
            text="Quita también imágenes y formas de encabezado/pie puestas detrás del texto y el "
                 "fondo de página. Úsalo si la marca no desaparece en modo normal (puede quitar membretes).",
            font=tema.F_PEQUENA, bg=tema.BLANCO, fg=tema.GRIS_TEXTO, justify="left", wraplength=580,
        ).pack(anchor="w", padx=(22, 0), pady=(0, 6))

    def _sugerir_carpeta(self, ruta):
        if not self.output_dir.get():
            self.output_dir.set(os.path.dirname(ruta))

    def limpiar_entrada(self):
        self.docx_path.set("")

    def al_pulsar_accion(self):
        docx = self.docx_path.get().strip()
        out_dir = self.output_dir.get().strip()

        if not docx or not os.path.isfile(docx):
            messagebox.showwarning("Atención", "Por favor selecciona un documento Word válido.")
            return
        if not out_dir or not os.path.isdir(out_dir):
            messagebox.showwarning("Atención", "Por favor selecciona una carpeta de destino válida.")
            return

        self.iniciar_proceso("Buscando y quitando marcas de agua... por favor espera.")
        ejecutar_en_segundo_plano(self, quitar_marcas_de_agua, self._al_terminar,
                                  docx, out_dir, self.modo_profundo.get())

    def _al_terminar(self, resultado, error):
        self.terminar_proceso()

        if error is not None:
            messagebox.showerror("Error", str(error))
            return

        if not resultado.encontro_marcas:
            consejo = ("" if self.modo_profundo.get()
                       else "\n\nPrueba activando el «Modo profundo».")
            messagebox.showinfo("Sin marcas de agua",
                                "No se encontraron marcas de agua en el documento. "
                                "No se generó ningún archivo." + consejo)
            return

        lineas = "\n".join(f"• {tipo}: {cant}" for tipo, cant in resultado.detalle.items())
        self.mostrar_exito(
            "¡Marcas de agua eliminadas!",
            f"Se quitaron {resultado.total_eliminadas} elemento(s):\n{lineas}\n\n"
            f"El documento limpio «{os.path.basename(resultado.ruta_salida)}» quedó en:",
            resultado.ruta_salida,
        )
