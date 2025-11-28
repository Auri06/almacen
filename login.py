import customtkinter as ctk
from tkinter import messagebox

from bd import verificar_usuario
# Importación diferida de VentanaPrincipal dentro del método para evitar ciclos
# (se hace dentro de iniciar_sesion)


class VentanaLogin(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Inicio de sesión")
        self.geometry("350x250")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        marco = ctk.CTkFrame(self)
        marco.pack(expand=True, fill="both", padx=20, pady=20)

        ctk.CTkLabel(marco, text="Usuario:").pack(pady=(10, 5))
        self.entrada_usuario = ctk.CTkEntry(marco, width=200)
        self.entrada_usuario.pack(pady=5)

        ctk.CTkLabel(marco, text="Contraseña:").pack(pady=(10, 5))
        self.entrada_contrasena = ctk.CTkEntry(marco, width=200, show="*")
        self.entrada_contrasena.pack(pady=5)

        self.boton_login = ctk.CTkButton(marco, text="Iniciar sesión", command=self.iniciar_sesion)
        self.boton_login.pack(pady=15)

        self.etiqueta_info = ctk.CTkLabel(
            marco,
            text="Usuario por defecto: admin / 1234",
            font=("Arial", 10)
        )
        self.etiqueta_info.pack(pady=(5, 0))

    def iniciar_sesion(self):
        from principal import VentanaPrincipal  # import aquí para evitar import circular

        usuario = self.entrada_usuario.get().strip()
        contrasena = self.entrada_contrasena.get().strip()

        if verificar_usuario(usuario, contrasena):
            self.destroy()
            app = VentanaPrincipal(usuario)
            app.mainloop()
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos.")
