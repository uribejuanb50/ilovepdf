"""Componentes visuales reutilizables."""

import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog

from . import tema


class BotonModerno(tk.Canvas):
    """Botón vectorial con esquinas redondeadas (nítido en alta definición)."""

    def __init__(self, parent, text, command=None, bg_color=tema.ROJO, fg_color=tema.BLANCO,
                 hover_bg=tema.ROJO_HOVER, height=42, corner_radius=6, **kwargs):
        super().__init__(parent, height=height, bg=tema.BLANCO, highlightthickness=0, **kwargs)
        self.command = command
        self.bg_color = bg_color
        self.hover_bg = hover_bg
        self.fg_color = fg_color
        self.corner_radius = corner_radius
        self.text = text
        self.current_bg = bg_color
        self.is_enabled = True
        self.configure(cursor="hand2")

        self.bind("<Configure>", self._draw)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _draw(self, event=None):
        self.delete("all")
        w, h, r = self.winfo_width(), self.winfo_height(), self.corner_radius
        if w <= 1 or h <= 1:
            return
        c = self.current_bg
        self.create_arc((0, 0, 2 * r, 2 * r), start=90, extent=90, fill=c, outline=c)
        self.create_arc((w - 2 * r, 0, w, 2 * r), start=0, extent=90, fill=c, outline=c)
        self.create_arc((0, h - 2 * r, 2 * r, h), start=180, extent=90, fill=c, outline=c)
        self.create_arc((w - 2 * r, h - 2 * r, w, h), start=270, extent=90, fill=c, outline=c)
        self.create_rectangle((r, 0, w - r, h), fill=c, outline=c)
        self.create_rectangle((0, r, w, h - r), fill=c, outline=c)
        self.create_text(w / 2, h / 2, text=self.text, fill=self.fg_color, font=tema.F_BOTON)

    def _on_enter(self, event):
        if self.is_enabled:
            self.current_bg = self.hover_bg
            self._draw()

    def _on_leave(self, event):
        if self.is_enabled:
            self.current_bg = self.bg_color
            self._draw()

    def _on_click(self, event):
        if self.is_enabled and self.command:
            self.command()

    def set_state(self, enabled: bool):
        self.is_enabled = enabled
        self.current_bg = self.bg_color if enabled else tema.GRIS_DESHABILITADO
        self.configure(cursor="hand2" if enabled else "arrow")
        self._draw()


def boton_secundario(parent, text, command, **kwargs):
    """Botón negro usado para acciones secundarias (Examinar, Copiar, etc.)."""
    return BotonModerno(parent, text=text, command=command, bg_color=tema.NEGRO,
                        hover_bg=tema.NEGRO_HOVER, **kwargs)


class CampoRuta(tk.Frame):
    """Etiqueta + caja de texto + botón Examinar, para un archivo o una carpeta."""

    def __init__(self, parent, etiqueta, variable: tk.StringVar, modo="archivo",
                 tipos_archivo=None, al_elegir=None):
        super().__init__(parent, bg=tema.BLANCO)
        self.variable = variable
        self.modo = modo
        self.tipos_archivo = tipos_archivo or [("Todos los archivos", "*.*")]
        self.al_elegir = al_elegir

        tk.Label(self, text=etiqueta, font=tema.F_ETIQUETA, bg=tema.BLANCO,
                 fg=tema.GRIS_ETIQUETA).pack(anchor="w", pady=(0, 4))

        fila = tk.Frame(self, bg=tema.BLANCO)
        fila.pack(fill="x")
        ttk.Entry(fila, textvariable=variable, font=tema.F_NORMAL).pack(
            side="left", fill="x", expand=True, ipady=6, padx=(0, 10))
        boton_secundario(fila, "Examinar", self._examinar, width=100, height=36).pack(side="right")

    def _examinar(self):
        if self.modo == "carpeta":
            ruta = filedialog.askdirectory()
        else:
            ruta = filedialog.askopenfilename(filetypes=self.tipos_archivo)
        if ruta:
            self.variable.set(ruta)
            if self.al_elegir:
                self.al_elegir(ruta)


class BarraPestanas(tk.Frame):
    """Pestañas simples estilo subrayado para cambiar de herramienta."""

    def __init__(self, parent, opciones, al_cambiar):
        super().__init__(parent, bg=tema.BLANCO)
        self.al_cambiar = al_cambiar
        self._pestanas = {}
        for clave, texto in opciones:
            caja = tk.Frame(self, bg=tema.BLANCO, cursor="hand2")
            caja.pack(side="left", padx=(0, 24))
            etiqueta = tk.Label(caja, text=texto, font=tema.F_PESTANA, bg=tema.BLANCO,
                                fg=tema.GRIS_PESTANA, cursor="hand2")
            etiqueta.pack(pady=(10, 6))
            linea = tk.Frame(caja, height=3, bg=tema.BLANCO)
            linea.pack(fill="x")
            for w in (caja, etiqueta):
                w.bind("<Button-1>", lambda e, c=clave: self.seleccionar(c))
            self._pestanas[clave] = (etiqueta, linea)
        self.actual = None

    def seleccionar(self, clave):
        if clave == self.actual:
            return
        for c, (etiqueta, linea) in self._pestanas.items():
            activa = c == clave
            etiqueta.configure(fg=tema.NEGRO if activa else tema.GRIS_PESTANA)
            linea.configure(bg=tema.ROJO if activa else tema.BLANCO)
        self.actual = clave
        self.al_cambiar(clave)


def pedir_clave(root, mensaje) -> str | None:
    """Diálogo modal para pedir la contraseña de un PDF. Devuelve None si se cancela."""
    dialog = tk.Toplevel(root)
    dialog.title("Desbloqueo de PDF")
    dialog.resizable(False, False)
    dialog.configure(bg=tema.BLANCO)
    dialog.transient(root)

    x = root.winfo_x() + (root.winfo_width() // 2) - 190
    y = root.winfo_y() + (root.winfo_height() // 2) - 100
    dialog.geometry(f"380x200+{x}+{y}")

    tk.Label(dialog, text=mensaje, font=tema.F_PEQUENA, bg=tema.BLANCO, fg=tema.GRIS_ETIQUETA,
             justify="left").pack(anchor="w", padx=20, pady=(20, 10))

    pwd_var = tk.StringVar()
    entry = ttk.Entry(dialog, textvariable=pwd_var, show="•", font=tema.F_NORMAL)
    entry.pack(fill="x", padx=20, pady=(0, 20), ipady=4)

    resultado = {"clave": None}

    def confirmar():
        resultado["clave"] = pwd_var.get()
        dialog.destroy()

    botones = tk.Frame(dialog, bg=tema.BLANCO)
    botones.pack(fill="x", padx=20)
    BotonModerno(botones, text="Cancelar", command=dialog.destroy, width=100, height=34,
                 bg_color=tema.GRIS_DESHABILITADO, hover_bg=tema.GRIS_DESHABILITADO_HOVER).pack(side="right", padx=(8, 0))
    BotonModerno(botones, text="Desbloquear", command=confirmar, width=110, height=34).pack(side="right")

    entry.bind("<Return>", lambda e: confirmar())
    entry.bind("<Escape>", lambda e: dialog.destroy())
    dialog.grab_set()
    entry.focus_set()
    root.wait_window(dialog)
    return resultado["clave"]


def ejecutar_en_segundo_plano(widget, funcion, al_terminar, *args, **kwargs):
    """
    Ejecuta `funcion(*args, **kwargs)` en un hilo y luego llama
    `al_terminar(resultado, error)` en el hilo de la interfaz.

    Tkinter no es seguro entre hilos, así que el hilo de trabajo nunca toca
    widgets: deja el resultado en una cola que la interfaz revisa.
    """
    cola = queue.Queue(maxsize=1)

    def trabajo():
        try:
            cola.put((funcion(*args, **kwargs), None))
        except Exception as ex:
            cola.put((None, ex))

    def revisar():
        try:
            resultado, error = cola.get_nowait()
        except queue.Empty:
            widget.after(100, revisar)
            return
        al_terminar(resultado, error)

    threading.Thread(target=trabajo, daemon=True).start()
    widget.after(100, revisar)


def abrir_carpeta(ruta_carpeta: str, archivo_a_resaltar: str | None = None):
    """Abre la carpeta en el explorador (y resalta el archivo en Windows)."""
    if sys.platform.startswith("win"):
        if archivo_a_resaltar and os.path.exists(archivo_a_resaltar):
            subprocess.Popen(["explorer", "/select,", os.path.normpath(archivo_a_resaltar)])
        else:
            os.startfile(ruta_carpeta)
    elif sys.platform == "darwin":
        subprocess.Popen(["open", ruta_carpeta])
    else:
        subprocess.Popen(["xdg-open", ruta_carpeta])
