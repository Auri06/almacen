from bd import crear_tablas
from login import VentanaLogin


if __name__ == "__main__":
    crear_tablas()
    app = VentanaLogin()
    app.mainloop()
