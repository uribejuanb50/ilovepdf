"""
Punto de entrada de Herramientas de Documentos.

Estructura:
    src/visuales/               -> interfaz gráfica (Tkinter)
    src/pdftoword/              -> conversión PDF a Word
    src/quitarmarcadeaguaword/  -> quitar marcas de agua de Word

Ejecutar:  python main.py
"""

from src.visuales import AplicacionDocumentos, habilitar_alta_definicion


def main():
    habilitar_alta_definicion()
    app = AplicacionDocumentos()
    app.mainloop()


if __name__ == "__main__":
    main()
