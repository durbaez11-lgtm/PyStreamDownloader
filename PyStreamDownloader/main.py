import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
import threading
import os
from downloader_logic import VideoManager

ctk.set_appearance_mode("Dark") 
ctk.set_default_color_theme("blue")

class PyStreamApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("PyStream Downloader")
        self.geometry("600x600")
        self.resizable(False, False)

        self.logic = VideoManager()
        self.config_file = "config.txt"
        self.download_folder = self._cargar_config()

        self._crear_interfaz()
        
        if self.download_folder:
            self.lbl_path.configure(text=f"Ruta: {self.download_folder}")

    def _crear_interfaz(self):
        self.lbl_titulo = ctk.CTkLabel(self, text="PyStream Downloader", font=("Roboto", 24, "bold"))
        self.lbl_titulo.pack(pady=(30, 20))

        self.entry_url = ctk.CTkEntry(self, width=400, placeholder_text="Pega el enlace de YouTube aqui...")
        self.entry_url.pack(pady=10)

        self.btn_validar = ctk.CTkButton(self, text="Buscar Video", command=self.validar_video)
        self.btn_validar.pack(pady=5)

        self.info_frame = ctk.CTkFrame(self)
        self.info_frame.pack(pady=20, padx=20, fill="x")
        self.info_frame.pack_forget() 

        self.lbl_vid_title = ctk.CTkLabel(self.info_frame, text="", font=("Roboto", 16), wraplength=500)
        self.lbl_vid_title.pack(pady=10)
        
        self.radio_var = tk.IntVar(value=0)
        self.radio_video = ctk.CTkRadioButton(self, text="Video (MP4)", variable=self.radio_var, value=0)
        self.radio_audio = ctk.CTkRadioButton(self, text="Solo Audio (MP3)", variable=self.radio_var, value=1)
        self.radio_video.pack(pady=5)
        self.radio_audio.pack(pady=5)

        self.btn_folder = ctk.CTkButton(self, text="Seleccionar Carpeta", command=self.seleccionar_carpeta, fg_color="gray")
        self.btn_folder.pack(pady=15)
        
        self.lbl_path = ctk.CTkLabel(self, text="Ruta: No seleccionada", text_color="gray")
        self.lbl_path.pack(pady=0)

        self.progress_bar = ctk.CTkProgressBar(self, width=400)
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=20)

        self.btn_download = ctk.CTkButton(self, text="DESCARGAR", command=self.iniciar_descarga, state="disabled", height=40, font=("Roboto", 16, "bold"))
        self.btn_download.pack(pady=10)

        self.lbl_footer = ctk.CTkLabel(self, text="made by cannedstuna studios", font=("Arial", 10), text_color="#555555")
        self.lbl_footer.pack(side="bottom", pady=10)

    def _cargar_config(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r") as f:
                    return f.read().strip()
            except:
                return ""
        return ""

    def _guardar_config(self, path):
        try:
            with open(self.config_file, "w") as f:
                f.write(path)
        except:
            pass

    def validar_video(self):
        url = self.entry_url.get()
        if not url:
            return

        exito, titulo, duracion, thumb_url = self.logic.validar_link(url)
        
        if exito:
            self.lbl_vid_title.configure(text=titulo)
            self.info_frame.pack(pady=10, padx=20, fill="x") 
            self.btn_download.configure(state="normal")
        else:
            messagebox.showerror("Error", "Enlace invalido o video no disponible.")

    def seleccionar_carpeta(self):
        path = filedialog.askdirectory()
        if path:
            self.download_folder = path
            self.lbl_path.configure(text=f"Ruta: {path}")
            self._guardar_config(path)

    def barra_progreso_callback(self, stream, chunk, bytes_remaining):
        total_size = stream.filesize
        bytes_downloaded = total_size - bytes_remaining
        percentage = bytes_downloaded / total_size
        self.after(0, lambda: self.progress_bar.set(percentage))

    def descarga_completa_callback(self, stream, file_path):
        self.after(0, self._finalizar_proceso)

    def _finalizar_proceso(self):
        messagebox.showinfo("Exito", "Descarga finalizada correctamente.")
        self.progress_bar.set(0)
        self.btn_download.configure(state="disabled")
        self.entry_url.delete(0, tk.END)
        self.info_frame.pack_forget()
        self.lbl_vid_title.configure(text="")

    def iniciar_descarga(self):
        if not self.download_folder:
            messagebox.showwarning("Atencion", "Por favor selecciona una carpeta de destino.")
            return

        url = self.entry_url.get()
        es_audio = self.radio_var.get() == 1
        
        self.btn_download.configure(state="disabled")
        self.progress_bar.set(0)

        thread = threading.Thread(target=self._proceso_descarga, args=(url, es_audio))
        thread.start()

    def _proceso_descarga(self, url, es_audio):
        success, msg = self.logic.descargar(
            url, 
            self.download_folder, 
            es_audio, 
            self.barra_progreso_callback,
            self.descarga_completa_callback
        )
        if not success:
            self.after(0, lambda: self._mostrar_error(msg))
            
    def _mostrar_error(self, msg):
        messagebox.showerror("Error", f"Fallo en la descarga: {msg}")
        self.btn_download.configure(state="normal")

if __name__ == "__main__":
    app = PyStreamApp()
    app.mainloop()