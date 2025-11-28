import customtkinter as ctk
from tkinter import ttk, messagebox

from bd import obtener_productos, agregar_producto, actualizar_producto, eliminar_producto
from login import VentanaLogin  # para cerrar sesión y volver al login


class VentanaPrincipal(ctk.CTk):

    def __init__(self, usuario):
        super().__init__()

        self.usuario = usuario
        self.titulo_ventana = f"Inventario - Sesión de {self.usuario}"
        self.title(self.titulo_ventana)
        self.geometry("900x500")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # ID del producto seleccionado (para editar / eliminar)
        self.id_producto_seleccionado = None

        # ====== LAYOUT PRINCIPAL ======
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        marco_principal = ctk.CTkFrame(self)
        marco_principal.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        marco_principal.rowconfigure(0, weight=1)
        marco_principal.columnconfigure(0, weight=3)  # tabla
        marco_principal.columnconfigure(1, weight=2)  # formulario

        # =========================
        # TABLA DE PRODUCTOS
        # =========================
        marco_tabla = ctk.CTkFrame(marco_principal)
        marco_tabla.grid(row=0, column=0, sticky="nsew", padx=(0, 5), pady=5)

        columnas = ("id", "nombre", "cantidad", "precio", "categoria", "descripcion")
        self.tabla = ttk.Treeview(
            marco_tabla,
            columns=columnas,
            show="headings",
            height=15
        )

        self.tabla.heading("id", text="ID")
        self.tabla.heading("nombre", text="Nombre")
        self.tabla.heading("cantidad", text="Cantidad")
        self.tabla.heading("precio", text="Precio")
        self.tabla.heading("categoria", text="Categoría")
        self.tabla.heading("descripcion", text="Descripción")

        self.tabla.column("id", width=40, anchor="center")
        self.tabla.column("nombre", width=150)
        self.tabla.column("cantidad", width=70, anchor="center")
        self.tabla.column("precio", width=80, anchor="center")
        self.tabla.column("categoria", width=100)
        self.tabla.column("descripcion", width=200)

        self.tabla.pack(fill="both", expand=True)
        self.tabla.bind("<<TreeviewSelect>>", self.on_seleccionar_fila)

        # =========================
        # FORMULARIO Y BOTONES
        # =========================
        marco_formulario = ctk.CTkFrame(marco_principal)
        marco_formulario.grid(row=0, column=1, sticky="nsew", padx=(5, 0), pady=5)

        # Campos
        ctk.CTkLabel(marco_formulario, text="Nombre:").grid(row=0, column=0, sticky="w", pady=2)
        self.entrada_nombre = ctk.CTkEntry(marco_formulario, width=200)
        self.entrada_nombre.grid(row=0, column=1, pady=2, sticky="ew")

        ctk.CTkLabel(marco_formulario, text="Cantidad:").grid(row=1, column=0, sticky="w", pady=2)
        self.entrada_cantidad = ctk.CTkEntry(marco_formulario, width=200)
        self.entrada_cantidad.grid(row=1, column=1, pady=2, sticky="ew")

        ctk.CTkLabel(marco_formulario, text="Precio:").grid(row=2, column=0, sticky="w", pady=2)
        self.entrada_precio = ctk.CTkEntry(marco_formulario, width=200)
        self.entrada_precio.grid(row=2, column=1, pady=2, sticky="ew")

        ctk.CTkLabel(marco_formulario, text="Categoría:").grid(row=3, column=0, sticky="w", pady=2)
        self.entrada_categoria = ctk.CTkEntry(marco_formulario, width=200)
        self.entrada_categoria.grid(row=3, column=1, pady=2, sticky="ew")

        ctk.CTkLabel(marco_formulario, text="Descripción:").grid(row=4, column=0, sticky="w", pady=2)
        self.entrada_descripcion = ctk.CTkEntry(marco_formulario, width=200)
        self.entrada_descripcion.grid(row=4, column=1, pady=2, sticky="ew")

        # Campo de búsqueda
        ctk.CTkLabel(marco_formulario, text="Buscar por nombre:").grid(row=5, column=0, sticky="w", pady=(10, 2))
        self.entrada_buscar = ctk.CTkEntry(marco_formulario, width=200, placeholder_text="Texto a buscar")
        self.entrada_buscar.grid(row=5, column=1, pady=(10, 2), sticky="ew")

        # Botones
        marco_botones = ctk.CTkFrame(marco_formulario)
        marco_botones.grid(row=6, column=0, columnspan=2, pady=10, sticky="ew")
        marco_botones.columnconfigure((0, 1), weight=1)

        self.boton_agregar = ctk.CTkButton(marco_botones, text="Agregar", command=self.agregar_producto_gui)
        self.boton_agregar.grid(row=0, column=0, padx=2, pady=2, sticky="ew")

        self.boton_editar = ctk.CTkButton(marco_botones, text="Editar", command=self.editar_producto_gui)
        self.boton_editar.grid(row=0, column=1, padx=2, pady=2, sticky="ew")

        self.boton_eliminar = ctk.CTkButton(marco_botones, text="Eliminar", command=self.eliminar_producto_gui)
        self.boton_eliminar.grid(row=1, column=0, padx=2, pady=2, sticky="ew")

        self.boton_buscar = ctk.CTkButton(marco_botones, text="Buscar", command=self.buscar_producto_gui)
        self.boton_buscar.grid(row=1, column=1, padx=2, pady=2, sticky="ew")

        self.boton_limpiar = ctk.CTkButton(marco_botones, text="Limpiar formulario", command=self.limpiar_formulario)
        self.boton_limpiar.grid(row=2, column=0, padx=2, pady=2, sticky="ew")

        self.boton_actualizar_tabla = ctk.CTkButton(marco_botones, text="Actualizar tabla", command=self.cargar_tabla)
        self.boton_actualizar_tabla.grid(row=2, column=1, padx=2, pady=2, sticky="ew")

        self.boton_cerrar_sesion = ctk.CTkButton(
            marco_formulario, text="Cerrar sesión", fg_color="red", command=self.cerrar_sesion
        )
        self.boton_cerrar_sesion.grid(row=7, column=0, columnspan=2, pady=(10, 0), sticky="ew")

        # Cargar tabla al inicio
        self.cargar_tabla()

        # Refresco periódico para sincronizar con otros usuarios
        self.after(5000, self.refresco_periodico)

    # -------------------------
    # FUNCIONES GUI
    # -------------------------

    def cargar_tabla(self, filtro_nombre=None):
        """Carga o recarga la tabla de productos desde la BD."""
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        productos = obtener_productos(filtro_nombre)
        for prod in productos:
            self.tabla.insert("", "end", values=prod)

    def on_seleccionar_fila(self, evento):
        """Cuando el usuario selecciona una fila en la tabla."""
        seleccion = self.tabla.selection()
        if seleccion:
            item = self.tabla.item(seleccion[0])
            valores = item["values"]
            # valores: [id, nombre, cantidad, precio, categoria, descripcion]
            self.id_producto_seleccionado = valores[0]
            self.entrada_nombre.delete(0, ctk.END)
            self.entrada_nombre.insert(0, valores[1])

            self.entrada_cantidad.delete(0, ctk.END)
            self.entrada_cantidad.insert(0, valores[2])

            self.entrada_precio.delete(0, ctk.END)
            self.entrada_precio.insert(0, valores[3])

            self.entrada_categoria.delete(0, ctk.END)
            self.entrada_categoria.insert(0, valores[4])

            self.entrada_descripcion.delete(0, ctk.END)
            self.entrada_descripcion.insert(0, valores[5])

    def agregar_producto_gui(self):
        nombre = self.entrada_nombre.get().strip()
        cantidad_txt = self.entrada_cantidad.get().strip()
        precio_txt = self.entrada_precio.get().strip()
        categoria = self.entrada_categoria.get().strip()
        descripcion = self.entrada_descripcion.get().strip()

        if not nombre or not cantidad_txt or not precio_txt:
            messagebox.showwarning("Campos obligatorios", "Nombre, cantidad y precio son obligatorios.")
            return

        try:
            cantidad = int(cantidad_txt)
        except ValueError:
            messagebox.showerror("Error de formato", "La cantidad debe ser un número entero.")
            return

        try:
            precio = float(precio_txt)
        except ValueError:
            messagebox.showerror("Error de formato", "El precio debe ser un número.")
            return

        agregar_producto(nombre, cantidad, precio, categoria, descripcion)
        self.cargar_tabla()
        self.limpiar_formulario()
        messagebox.showinfo("Éxito", "Producto agregado correctamente.")

    def editar_producto_gui(self):
        if self.id_producto_seleccionado is None:
            messagebox.showwarning("Selecciona producto", "Selecciona un producto de la tabla para editar.")
            return

        nombre = self.entrada_nombre.get().strip()
        cantidad_txt = self.entrada_cantidad.get().strip()
        precio_txt = self.entrada_precio.get().strip()
        categoria = self.entrada_categoria.get().strip()
        descripcion = self.entrada_descripcion.get().strip()

        if not nombre or not cantidad_txt or not precio_txt:
            messagebox.showwarning("Campos obligatorios", "Nombre, cantidad y precio son obligatorios.")
            return

        try:
            cantidad = int(cantidad_txt)
        except ValueError:
            messagebox.showerror("Error de formato", "La cantidad debe ser un número entero.")
            return

        try:
            precio = float(precio_txt)
        except ValueError:
            messagebox.showerror("Error de formato", "El precio debe ser un número.")
            return

        actualizar_producto(self.id_producto_seleccionado, nombre, cantidad, precio, categoria, descripcion)
        self.cargar_tabla()
        messagebox.showinfo("Éxito", "Producto actualizado correctamente.")

    def eliminar_producto_gui(self):
        if self.id_producto_seleccionado is None:
            messagebox.showwarning("Selecciona producto", "Selecciona un producto de la tabla para eliminar.")
            return

        respuesta = messagebox.askyesno("Confirmar", "¿Seguro que deseas eliminar este producto?")
        if respuesta:
            eliminar_producto(self.id_producto_seleccionado)
            self.cargar_tabla()
            self.limpiar_formulario()
            messagebox.showinfo("Éxito", "Producto eliminado correctamente.")

    def buscar_producto_gui(self):
        texto = self.entrada_buscar.get().strip()
        if texto:
            self.cargar_tabla(filtro_nombre=texto)
        else:
            self.cargar_tabla()

    def limpiar_formulario(self):
        self.id_producto_seleccionado = None
        self.entrada_nombre.delete(0, ctk.END)
        self.entrada_cantidad.delete(0, ctk.END)
        self.entrada_precio.delete(0, ctk.END)
        self.entrada_categoria.delete(0, ctk.END)
        self.entrada_descripcion.delete(0, ctk.END)

    def cerrar_sesion(self):
        self.destroy()
        # Volvemos a mostrar la ventana de login
        login = VentanaLogin()
        login.mainloop()

    def refresco_periodico(self):
        """Refresca la tabla cada cierto tiempo para sincronizar con otros usuarios."""
        self.cargar_tabla()
        self.after(5000, self.refresco_periodico)  # cada 5 segundos
