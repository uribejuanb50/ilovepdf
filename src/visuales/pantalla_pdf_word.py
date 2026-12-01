"""Pestaña: PDF a Word."""

import os
import tkinter as tk
from tkinter import messagebox

from src.pdftoword import convertir_pdf_a_word, PdfProtegidoError

from .componentes import CampoRuta, ejecutar_en_segundo_plano, pedir_clave
from .herramienta_base import HerramientaBase


class PantallaPdfAWord(HerramientaBase):
    subtitulo = "Selecciona el archivo PDF que deseas convertir a Word (.docx)"
    texto_boton = "Convertir a Word"
    texto_volver = "Convertir otro archivo"

    def construir_campos(self, contenedor):
        self.pdf_path = tk.StringVar()
        self.output_dir = tk.StringVar()

        CampoRuta(contenedor, "Archivo PDF de origen", self.pdf_path,
                  tipos_archivo=[("Archivos PDF", "*.pdf")],
                  al_elegir=self._sugerir_carpeta).pack(fill="x", pady=(0, 16))
        CampoRuta(contenedor, "Carpeta de destino", self.output_dir,
                  modo="carpeta").pack(fill="x", pady=(0, 24))

    def _sugerir_carpeta(self, ruta_pdf):
        if not self.output_dir.get():
            self.output_dir.set(os.path.dirname(ruta_pdf))

    def limpiar_entrada(self):
        self.pdf_path.set("")

    def al_pulsar_accion(self):
        pdf = self.pdf_path.get().strip()
        out_dir = self.output_dir.get().strip()

        if not pdf or not os.path.isfile(pdf):
            messagebox.showwarning("Atención", "Por favor selecciona un archivo PDF válido.")
            return
        if not out_dir or not os.path.isdir(out_dir):
            messagebox.showwarning("Atención", "Por favor selecciona una carpeta de destino válida.")
            return

        self._convertir(pdf, out_dir, password=None)

    def _convertir(self, pdf, out_dir, password):
        self.iniciar_proceso()
        ejecutar_en_segundo_plano(
            self, convertir_pdf_a_word,
            lambda res, err: self._al_terminar(res, err, pdf, out_dir),
            pdf, out_dir, password,
        )

    def _al_terminar(self, docx_path, error, pdf, out_dir):
        self.terminar_proceso()

        if isinstance(error, PdfProtegidoError):
            mensaje = ("La contraseña es incorrecta. Inténtalo de nuevo:" if error.clave_incorrecta
                       else "Este archivo PDF está protegido con contraseña.\n"
                            "Ingresa la clave para continuar con la conversión:")
            clave = pedir_clave(self.winfo_toplevel(), mensaje)
            if clave is None:
                messagebox.showinfo("Cancelado", "Conversión cancelada (se requiere clave).")
            else:
                self._convertir(pdf, out_dir, clave)
            return

        if error is not None:
            messagebox.showerror("Error de conversión", str(error))
            return

        self.mostrar_exito(
            "¡Conversión exitosa!",
            f"Se generó «{os.path.basename(docx_path)}» en la siguiente ubicación:",
            docx_path,
        )
