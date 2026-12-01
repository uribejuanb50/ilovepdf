"""Colores, fuentes y estilos compartidos por toda la interfaz."""

from tkinter import ttk

# --- Paleta corporativa ---------------------------------------------------
ROJO = "#FF1221"
ROJO_HOVER = "#D80F1B"
NEGRO = "#1D1D1F"
NEGRO_HOVER = "#333333"
BLANCO = "#FFFFFF"
GRIS_FONDO = "#F5F5F7"
GRIS_BORDE = "#E0E0E0"
GRIS_LINEA = "#F0F0F0"
GRIS_TEXTO = "#666666"
GRIS_ETIQUETA = "#333333"
GRIS_DESHABILITADO = "#CCCCCC"
GRIS_DESHABILITADO_HOVER = "#BBBBBB"
GRIS_PESTANA = "#8A8A8E"
VERDE_FONDO = "#E6F4EA"
VERDE = "#137333"

# --- Tipografía -----------------------------------------------------------
FUENTE = "Segoe UI"
F_TITULO = (FUENTE, 14, "bold")
F_MARCA = (FUENTE, 22, "bold")
F_TITULO_EXITO = (FUENTE, 16, "bold")
F_PESTANA = (FUENTE, 10, "bold")
F_NORMAL = (FUENTE, 10)
F_ETIQUETA = (FUENTE, 9, "bold")
F_PEQUENA = (FUENTE, 9)
F_BOTON = (FUENTE, 10, "bold")


def habilitar_alta_definicion():
    """Evita que la interfaz se vea borrosa en pantallas con escalado (Windows)."""
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass


def configurar_estilos(root):
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", background=BLANCO, foreground=NEGRO)
    style.configure("TEntry", fieldbackground=GRIS_FONDO, borderwidth=1, relief="solid")
    style.map("TEntry", bordercolor=[("focus", ROJO), ("!focus", GRIS_BORDE)])
    style.configure("TProgressbar", thickness=6, troughcolor=GRIS_FONDO, background=ROJO)
    style.configure("TCheckbutton", background=BLANCO, foreground=GRIS_ETIQUETA, font=F_ETIQUETA)
    style.map(
        "TCheckbutton",
        background=[("active", BLANCO)],
        indicatorcolor=[("selected", ROJO), ("!selected", BLANCO)],
    )
