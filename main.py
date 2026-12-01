import os
import sys
import ctypes
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pdf2docx import Converter

# Configuración de Alta Definición (High-DPI Awareness) para Windows
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass

class ModernButton(tk.Canvas):
    """Boton personalizado vectorial en HD para evitar renderizado borroso."""
    def __init__(self, parent, text, command=None, bg_color="#FF1221", fg_color="#FFFFFF", hover_bg="#D80F1B", height=42, corner_radius=6, **kwargs):
        super().__init__(parent, height=height, bg="#FFFFFF", highlightthickness=0, **kwargs)
        self.command = command
        self.bg_color = bg_color
        self.hover_bg = hover_bg
        self.fg_color = fg_color
        self.corner_radius = corner_radius
        self.text = text
        self.current_bg = bg_color
        self.is_enabled = True

        self.bind("<Configure>", self._draw)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _draw(self, event=None):
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        r = self.corner_radius
        
        if w <= 1 or h <= 1:
            return

        # Dibujar rectángulo redondeado vectorial
        self.create_arc((0, 0, 2*r, 2*r), start=90, extent=90, fill=self.current_bg, outline=self.current_bg)
        self.create_arc((w-2*r, 0, w, 2*r), start=0, extent=90, fill=self.current_bg, outline=self.current_bg)
        self.create_arc((0, h-2*r, 2*r, h), start=180, extent=90, fill=self.current_bg, outline=self.current_bg)
        self.create_arc((w-2*r, h-2*r, w, h), start=270, extent=90, fill=self.current_bg, outline=self.current_bg)
        
        self.create_rectangle((r, 0, w-r, h), fill=self.current_bg, outline=self.current_bg)
        self.create_rectangle((0, r, w, h-r), fill=self.current_bg, outline=self.current_bg)
        
        self.create_text(w/2, h/2, text=self.text, fill=self.fg_color, font=("Segoe UI", 10, "bold"))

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
        self.current_bg = self.bg_color if enabled else "#CCCCCC"
        self._draw()

class ClaroPDFConverterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        
        self.title("Conversor de PDF a Word")
        self.geometry("680x520")
        self.resizable(False, False)
        self.configure(bg="#FFFFFF")

        # Variables de estado
        self.pdf_path = tk.StringVar()
        self.output_dir = tk.StringVar()
        self.last_output_file = ""

        self._setup_styles()
        self._build_header()
        
        # Contenedor dinámico de pantallas
        self.container = tk.Frame(self, bg="#FFFFFF")
        self.container.pack(fill="both", expand=True, padx=40, pady=20)

        self.screen_input = tk.Frame(self.container, bg="#FFFFFF")
        self.screen_success = tk.Frame(self.container, bg="#FFFFFF")

        self._build_screen_input()
        self._build_screen_success()

        self.show_screen(self.screen_input)

    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        
        # Estilos generales
        style.configure(".", background="#FFFFFF", foreground="#1D1D1F")
        style.configure("TEntry", fieldbackground="#F5F5F7", borderwidth=1, relief="solid")
        style.map("TEntry", bordercolor=[("focus", "#FF1221"), ("!focus", "#E0E0E0")])
        style.configure("TProgressbar", thickness=6, troughcolor="#F5F5F7", background="#FF1221")

    def _build_header(self):
        """Barra superior corporativa con el wordmark Claro."""
        header_frame = tk.Frame(self, bg="#FFFFFF", height=60)
        header_frame.pack(fill="x", padx=40, pady=(20, 0))

        # Título interno
        title_label = tk.Label(
            header_frame, 
            text="Document Converter", 
            font=("Segoe UI", 14, "bold"), 
            bg="#FFFFFF", 
            fg="#1D1D1F"
        )
        title_label.pack(side="left", anchor="w")

        # Marca corporativa Claro en la esquina superior derecha
        claro_label = tk.Label(
            header_frame, 
            text="claro", 
            font=("Segoe UI", 22, "bold"), 
            bg="#FFFFFF", 
            fg="#FF1221"
        )
        claro_label.pack(side="right", anchor="e")

        # Línea divisoria elegante
        divider = tk.Frame(self, bg="#F0F0F0", height=1)
        divider.pack(fill="x", padx=40, pady=(10, 0))

    def _build_screen_input(self):
        """Pantalla 1: Selección de archivos y conversión."""
        lbl_subtitle = tk.Label(
            self.screen_input, 
            text="Selecciona el archivo PDF que deseas convertir a Word (.docx)", 
            font=("Segoe UI", 10), 
            bg="#FFFFFF", 
            fg="#666666"
        )
        lbl_subtitle.pack(anchor="w", pady=(10, 20))

        # Campo 1: Archivo PDF
        lbl_pdf = tk.Label(self.screen_input, text="Archivo PDF de origen", font=("Segoe UI", 9, "bold"), bg="#FFFFFF", fg="#333333")
        lbl_pdf.pack(anchor="w", pady=(0, 4))
        
        frame_pdf = tk.Frame(self.screen_input, bg="#FFFFFF")
        frame_pdf.pack(fill="x", pady=(0, 16))
        
        entry_pdf = ttk.Entry(frame_pdf, textvariable=self.pdf_path, font=("Segoe UI", 10))
        entry_pdf.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 10))
        
        btn_browse_pdf = ModernButton(frame_pdf, text="Examinar", command=self._browse_pdf, width=100, height=36, bg_color="#1D1D1F", hover_bg="#333333")
        btn_browse_pdf.pack(side="right")

        # Campo 2: Carpeta de Salida
        lbl_out = tk.Label(self.screen_input, text="Carpeta de destino", font=("Segoe UI", 9, "bold"), bg="#FFFFFF", fg="#333333")
        lbl_out.pack(anchor="w", pady=(0, 4))
        
        frame_out = tk.Frame(self.screen_input, bg="#FFFFFF")
        frame_out.pack(fill="x", pady=(0, 24))
        
        entry_out = ttk.Entry(frame_out, textvariable=self.output_dir, font=("Segoe UI", 10))
        entry_out.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 10))
        
        btn_browse_out = ModernButton(frame_out, text="Examinar", command=self._browse_output, width=100, height=36, bg_color="#1D1D1F", hover_bg="#333333")
        btn_browse_out.pack(side="right")

        # Indicador de estado y progreso
        self.lbl_status = tk.Label(self.screen_input, text="", font=("Segoe UI", 9), bg="#FFFFFF", fg="#FF1221")
        self.lbl_status.pack(anchor="w", pady=(0, 8))
        
        self.progress_bar = ttk.Progressbar(self.screen_input, mode="indeterminate")
        
        # Botón de conversión principal
        self.btn_convert = ModernButton(self.screen_input, text="Convertir a Word", command=self._start_conversion_thread, height=44)
        self.btn_convert.pack(fill="x", pady=(10, 0))

    def _build_screen_success(self):
        """Pantalla 2: Éxito, copiado de ruta y retorno."""
        # Icono / Badge de éxito
        canvas_check = tk.Canvas(self.screen_success, width=64, height=64, bg="#FFFFFF", highlightthickness=0)
        canvas_check.pack(pady=(15, 10))
        canvas_check.create_oval(4, 4, 60, 60, fill="#E6F4EA", outline="#E6F4EA")
        canvas_check.create_line(22, 32, 30, 40, 44, 24, fill="#137333", width=4, capstyle="round", joinstyle="round")

        lbl_success_title = tk.Label(
            self.screen_success, 
            text="¡Conversión exitosa!", 
            font=("Segoe UI", 16, "bold"), 
            bg="#FFFFFF", 
            fg="#1D1D1F"
        )
        lbl_success_title.pack(pady=(0, 4))

        lbl_success_desc = tk.Label(
            self.screen_success, 
            text="El documento Word se ha generado correctamente en la siguiente ubicación:", 
            font=("Segoe UI", 10), 
            bg="#FFFFFF", 
            fg="#666666"
        )
        lbl_success_desc.pack(pady=(0, 20))

        # Caja de texto para copiar/pegar la ruta
        lbl_path_tag = tk.Label(self.screen_success, text="Ruta de la carpeta alojada:", font=("Segoe UI", 9, "bold"), bg="#FFFFFF", fg="#333333")
        lbl_path_tag.pack(anchor="w", pady=(0, 4))

        frame_path_box = tk.Frame(self.screen_success, bg="#FFFFFF")
        frame_path_box.pack(fill="x", pady=(0, 20))

        self.entry_success_path = ttk.Entry(frame_path_box, font=("Segoe UI", 10))
        self.entry_success_path.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 10))

        btn_copy = ModernButton(frame_path_box, text="Copiar Ruta", command=self._copy_path_to_clipboard, width=110, height=36, bg_color="#1D1D1F", hover_bg="#333333")
        btn_copy.pack(side="right")

        # Botones de acción
        frame_actions = tk.Frame(self.screen_success, bg="#FFFFFF")
        frame_actions.pack(fill="x", pady=(10, 0))

        btn_open_folder = ModernButton(frame_actions, text="Abrir Carpeta", command=self._open_output_folder, height=44, bg_color="#1D1D1F", hover_bg="#333333")
        btn_open_folder.pack(side="left", fill="x", expand=True, padx=(0, 8))

        btn_return = ModernButton(frame_actions, text="Convertir otro archivo", command=self._reset_to_input, height=44, bg_color="#FF1221", hover_bg="#D80F1B")
        btn_return.pack(side="right", fill="x", expand=True, padx=(8, 0))

    def show_screen(self, screen_widget):
        self.screen_input.pack_forget()
        self.screen_success.pack_forget()
        screen_widget.pack(fill="both", expand=True)

    def _browse_pdf(self):
        path = filedialog.askopenfilename(filetypes=[("Archivos PDF", "*.pdf")])
        if path:
            self.pdf_path.set(path)
            if not self.output_dir.get():
                self.output_dir.set(os.path.dirname(path))

    def _browse_output(self):
        path = filedialog.askdirectory()
        if path:
            self.output_dir.set(path)

    def _prompt_password(self) -> str | None:
        """Modal sincronizado en UI para solicitar contraseña si el PDF está protegido."""
        dialog = tk.Toplevel(self)
        dialog.title("Desbloqueo de PDF")
        dialog.geometry("380x200")
        dialog.resizable(False, False)
        dialog.configure(bg="#FFFFFF")
        dialog.transient(self)
        dialog.grab_set()

        # Centrar diálogo respecto a la ventana principal
        x = self.winfo_x() + (self.winfo_width() // 2) - 190
        y = self.winfo_y() + (self.winfo_height() // 2) - 100
        dialog.geometry(f"+{x}+{y}")

        lbl_msg = tk.Label(
            dialog, 
            text="Este archivo PDF está protegido con contraseña.\nIngresa la clave para continuar con la conversión:", 
            font=("Segoe UI", 9), 
            bg="#FFFFFF", 
            fg="#333333", 
            justify="left"
        )
        lbl_msg.pack(anchor="w", padx=20, pady=(20, 10))

        pwd_var = tk.StringVar()
        entry_pwd = ttk.Entry(dialog, textvariable=pwd_var, show="•", font=("Segoe UI", 10))
        entry_pwd.pack(fill="x", padx=20, pady=(0, 20), ipady=4)
        entry_pwd.focus_set()

        result = {"password": None}

        def on_confirm():
            result["password"] = pwd_var.get()
            dialog.destroy()

        def on_cancel():
            dialog.destroy()

        frame_btns = tk.Frame(dialog, bg="#FFFFFF")
        frame_btns.pack(fill="x", padx=20)

        btn_cancel = ModernButton(frame_btns, text="Cancelar", command=on_cancel, width=100, height=34, bg_color="#CCCCCC", hover_bg="#BBBBBB")
        btn_cancel.pack(side="right", padx=(8, 0))

        btn_ok = ModernButton(frame_btns, text="Desbloquear", command=on_confirm, width=110, height=34, bg_color="#FF1221", hover_bg="#D80F1B")
        btn_ok.pack(side="right")

        entry_pwd.bind("<Return>", lambda e: on_confirm())
        
        self.wait_window(dialog)
        return result["password"]

    def _start_conversion_thread(self):
        pdf = self.pdf_path.get().strip()
        out_dir = self.output_dir.get().strip()

        if not pdf or not os.path.isfile(pdf):
            messagebox.showwarning("Atención", "Por favor selecciona un archivo PDF válido.")
            return

        if not out_dir or not os.path.isdir(out_dir):
            messagebox.showwarning("Atención", "Por favor selecciona una carpeta de destino válida.")
            return

        self.lbl_status.config(text="Procesando documento... por favor espera.")
        self.progress_bar.pack(fill="x", pady=(0, 12))
        self.progress_bar.start(10)
        self.btn_convert.set_state(False)

        threading.Thread(target=self._execute_conversion, args=(pdf, out_dir), daemon=True).start()

    def _execute_conversion(self, pdf_path: str, out_dir: str):
        base_name = os.path.splitext(os.path.basename(pdf_path))[0]
        docx_path = os.path.join(out_dir, f"{base_name}.docx")
        
        password = None
        success = False
        error_msg = ""

        # Intentar conversión
        try:
            cv = Converter(pdf_path, password=password)
            cv.convert(docx_path, start=0, end=None)
            cv.close()
            success = True
        except Exception as ex:
            ex_str = str(ex).lower()
            # Si requiere contraseña o está encriptado
            if "password" in ex_str or "encrypted" in ex_str or "authenticate" in ex_str:
                # Solicitar contraseña en el hilo de UI
                self.after_idle(self.progress_bar.stop)
                password = self._prompt_password()
                
                if password is not None:
                    try:
                        self.progress_bar.start(10)
                        cv = Converter(pdf_path, password=password)
                        cv.convert(docx_path, start=0, end=None)
                        cv.close()
                        success = True
                    except Exception as ex_inner:
                        error_msg = f"No se pudo desbloquear el PDF. Clave incorrecta o error de formato: {ex_inner}"
                else:
                    error_msg = "Conversión cancelada por el usuario (se requiere clave)."
            else:
                error_msg = f"Error durante la conversión: {str(ex)}"

        self.after(0, self._handle_conversion_result, success, docx_path, out_dir, error_msg)

    def _handle_conversion_result(self, success: bool, docx_path: str, out_dir: str, error_msg: str):
        self.progress_bar.stop()
        self.progress_bar.pack_forget()
        self.btn_convert.set_state(True)
        self.lbl_status.config(text="")

        if success:
            self.last_output_file = docx_path
            self.entry_success_path.delete(0, tk.END)
            self.entry_success_path.insert(0, out_dir)
            self.show_screen(self.screen_success)
        else:
            if error_msg:
                messagebox.showerror("Error de conversión", error_msg)

    def _copy_path_to_clipboard(self):
        path = self.entry_success_path.get()
        if path:
            self.clipboard_clear()
            self.clipboard_append(path)
            messagebox.showinfo("Copiado", "La ruta de la carpeta ha sido copiada al portapapeles.")

    def _open_output_folder(self):
        folder = self.entry_success_path.get()
        if os.path.exists(folder):
            os.startfile(folder)
        else:
            messagebox.showerror("Error", "La carpeta especificada no existe.")

    def _reset_to_input(self):
        self.pdf_path.set("")
        self.show_screen(self.screen_input)

if __name__ == "__main__":
    app = ClaroPDFConverterApp()
    app.mainloop()