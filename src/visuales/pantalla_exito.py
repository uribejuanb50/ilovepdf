"""Pantalla de éxito reutilizable por cualquier herramienta."""

import os
import tkinter as tk
from tkinter import ttk, messagebox

from . import tema
from .componentes import BotonModerno, boton_secundario, abrir_carpeta


class PantallaExito(tk.Frame):
    def __init__(self, parent, texto_volver, al_volver):
        super().__init__(parent, bg=tema.BLANCO)
        self.archivo_generado = ""

        check = tk.Canvas(self, width=64, height=64, bg=tema.BLANCO, highlightthickness=0)
        check.pack(pady=(15, 10))
        check.create_oval(4, 4, 60, 60, fill=tema.VERDE_FONDO, outline=tema.VERDE_FONDO)
        check.create_line(22, 32, 30, 40, 44, 24, fill=tema.VERDE, width=4,
                          capstyle="round", joinstyle="round")

        self.lbl_titulo = tk.Label(self, text="", font=tema.F_TITULO_EXITO, bg=tema.BLANCO, fg=tema.NEGRO)
        self.lbl_titulo.pack(pady=(0, 4))

        self.lbl_descripcion = tk.Label(self, text="", font=tema.F_NORMAL, bg=tema.BLANCO,
                                        fg=tema.GRIS_TEXTO, justify="center", wraplength=580)
        self.lbl_descripcion.pack(pady=(0, 20))

        tk.Label(self, text="Ruta de la carpeta alojada:", font=tema.F_ETIQUETA, bg=tema.BLANCO,
                 fg=tema.GRIS_ETIQUETA).pack(anchor="w", pady=(0, 4))

        fila = tk.Frame(self, bg=tema.BLANCO)
        fila.pack(fill="x", pady=(0, 20))
        self.entry_ruta = ttk.Entry(fila, font=tema.F_NORMAL)
        self.entry_ruta.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 10))
        boton_secundario(fila, "Copiar Ruta", self._copiar_ruta, width=110, height=36).pack(side="right")

        acciones = tk.Frame(self, bg=tema.BLANCO)
        acciones.pack(fill="x", pady=(10, 0))
        boton_secundario(acciones, "Abrir Carpeta", self._abrir_carpeta, height=44).pack(
            side="left", fill="x", expand=True, padx=(0, 8))
        BotonModerno(acciones, text=texto_volver, command=al_volver, height=44).pack(
            side="right", fill="x", expand=True, padx=(8, 0))

    def mostrar_resultado(self, titulo, descripcion, archivo_generado):
        self.archivo_generado = archivo_generado
        self.lbl_titulo.config(text=titulo)
        self.lbl_descripcion.config(text=descripcion)
        self.entry_ruta.delete(0, tk.END)
        self.entry_ruta.insert(0, os.path.dirname(archivo_generado))

    def _copiar_ruta(self):
        ruta = self.entry_ruta.get()
        if ruta:
            self.clipboard_clear()
            self.clipboard_append(ruta)
            messagebox.showinfo("Copiado", "La ruta de la carpeta ha sido copiada al portapapeles.")

    def _abrir_carpeta(self):
        carpeta = self.entry_ruta.get()
        if os.path.isdir(carpeta):
            abrir_carpeta(carpeta, self.archivo_generado)
        else:
            messagebox.showerror("Error", "La carpeta especificada no existe.")
