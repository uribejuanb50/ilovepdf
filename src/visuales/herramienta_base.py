"""
Base para cada herramienta de la interfaz.

Cada herramienta tiene dos pantallas: el formulario de entrada y la
pantalla de éxito. Esta clase maneja lo común (estado, barra de progreso,
botón principal, cambio de pantalla) y las subclases solo definen sus
campos y qué hacer al pulsar el botón.

Para agregar una herramienta nueva: crear una subclase, implementar
`construir_campos` y `al_pulsar_accion`, y registrarla en app.py.
"""

import tkinter as tk
from tkinter import ttk

from . import tema
from .componentes import BotonModerno
from .pantalla_exito import PantallaExito


class HerramientaBase(tk.Frame):
    subtitulo = ""
    texto_boton = "Procesar"
    texto_volver = "Procesar otro archivo"

    def __init__(self, parent):
        super().__init__(parent, bg=tema.BLANCO)

        self.pantalla_entrada = tk.Frame(self, bg=tema.BLANCO)
        self.pantalla_exito = PantallaExito(self, self.texto_volver, self.volver_a_entrada)

        tk.Label(self.pantalla_entrada, text=self.subtitulo, font=tema.F_NORMAL, bg=tema.BLANCO,
                 fg=tema.GRIS_TEXTO).pack(anchor="w", pady=(6, 16))

        self.construir_campos(self.pantalla_entrada)

        self.lbl_estado = tk.Label(self.pantalla_entrada, text="", font=tema.F_PEQUENA,
                                   bg=tema.BLANCO, fg=tema.ROJO)
        self.lbl_estado.pack(anchor="w", pady=(0, 8))
        self.barra_progreso = ttk.Progressbar(self.pantalla_entrada, mode="indeterminate")

        self.btn_accion = BotonModerno(self.pantalla_entrada, text=self.texto_boton,
                                       command=self.al_pulsar_accion, height=44)
        self.btn_accion.pack(fill="x", pady=(10, 0))

        self._mostrar(self.pantalla_entrada)

    # --- A implementar por cada herramienta ------------------------------
    def construir_campos(self, contenedor):
        raise NotImplementedError

    def al_pulsar_accion(self):
        raise NotImplementedError

    def limpiar_entrada(self):
        """Qué campos se vacían al volver a la pantalla de entrada."""

    # --- Comunes ----------------------------------------------------------
    def _mostrar(self, pantalla):
        self.pantalla_entrada.pack_forget()
        self.pantalla_exito.pack_forget()
        pantalla.pack(fill="both", expand=True)

    def iniciar_proceso(self, mensaje="Procesando documento... por favor espera."):
        self.lbl_estado.config(text=mensaje)
        self.barra_progreso.pack(fill="x", pady=(0, 12), before=self.btn_accion)
        self.barra_progreso.start(10)
        self.btn_accion.set_state(False)

    def terminar_proceso(self):
        self.barra_progreso.stop()
        self.barra_progreso.pack_forget()
        self.btn_accion.set_state(True)
        self.lbl_estado.config(text="")

    def mostrar_exito(self, titulo, descripcion, archivo_generado):
        self.pantalla_exito.mostrar_resultado(titulo, descripcion, archivo_generado)
        self._mostrar(self.pantalla_exito)

    def volver_a_entrada(self):
        self.limpiar_entrada()
        self._mostrar(self.pantalla_entrada)
