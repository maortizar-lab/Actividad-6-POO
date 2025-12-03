import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import Calendar
import re
import os

def abrir_datepicker(campo_fecha):
    top = tk.Toplevel()
    top.title("Seleccionar fecha")
    top.geometry("260x260")
    top.resizable(False, False)
    cal = Calendar(top, selectmode="day", date_pattern="dd/MM/yyyy")
    cal.pack(padx=10, pady=8)

    def seleccionar():
        fecha = cal.get_date()
        campo_fecha.delete(0, tk.END)
        campo_fecha.insert(0, fecha)
        top.destroy()

    ttk.Button(top, text="Seleccionar", command=seleccionar).pack(pady=6)

def normalizar_fecha(texto):
    m = re.fullmatch(r"\s*(\d{1,2})\s*/\s*(\d{1,2})\s*/\s*(\d{2,4})\s*", texto)
    if not m:
        return None
    d = int(m.group(1)); mo = int(m.group(2)); y = int(m.group(3))
    if y < 100:
        return None
    if not (1 <= d <= 31 and 1 <= mo <= 12):
        return None
    return f"{d:02d}/{mo:02d}/{y:04d}"

class VentanaContacto:
    def __init__(self, root):
        self.root = root
        self.root.title("Detalles del contacto")
        self.root.geometry("780x330")
        self.root.resizable(False, False)

        # Crear carpeta si no existe
        if not os.path.exists("DatosContactos"):
            os.makedirs("DatosContactos")

        self.archivo = "DatosContactos/Contactos.txt"

        outer = tk.Frame(root, bg="#cfeed0", padx=8, pady=8)
        outer.pack(expand=True, fill="both")
        inner = tk.Frame(outer, bg="#ffffff", padx=12, pady=12)
        inner.pack(expand=True, fill="both")

        left = tk.Frame(inner, bg="white")
        left.grid(row=0, column=0, sticky="nw")

        right = tk.Frame(inner, bg="white")
        right.grid(row=0, column=1, sticky="ne", padx=(20,0))

        label_font = ("Segoe UI", 10)
        entry_w = 36

        v_letras = (root.register(self.validar_letras), "%P")
        v_numeros = (root.register(self.validar_numeros), "%P")
        v_fecha = (root.register(self.validar_fecha_caracteres), "%P")
        v_direccion = (root.register(self.validar_direccion_chars), "%P")

        tk.Label(left, text="Nombres:", bg="white", font=label_font).grid(row=0, column=0, sticky="w", pady=4)
        self.e_nombres = tk.Entry(left, width=entry_w, validate="key", validatecommand=v_letras)
        self.e_nombres.grid(row=0, column=1, sticky="w")

        tk.Label(left, text="Apellidos:", bg="white", font=label_font).grid(row=1, column=0, sticky="w", pady=4)
        self.e_apellidos = tk.Entry(left, width=entry_w, validate="key", validatecommand=v_letras)
        self.e_apellidos.grid(row=1, column=1, sticky="w")

        tk.Label(left, text="Fecha nacimiento:", bg="white", font=label_font).grid(row=2, column=0, sticky="w", pady=4)
        self.e_fecha = tk.Entry(left, width=entry_w - 4, validate="key", validatecommand=v_fecha)
        self.e_fecha.grid(row=2, column=1, sticky="w")

        btn_date = tk.Button(left, text="📅", width=3, command=lambda: abrir_datepicker(self.e_fecha))
        btn_date.grid(row=2, column=2, padx=6)

        self.e_fecha.bind("<FocusOut>", self.on_fecha_focus_out)

        tk.Label(left, text="Dirección:", bg="white", font=label_font).grid(row=3, column=0, sticky="w", pady=4)
        self.e_direccion = tk.Entry(left, width=entry_w, validate="key", validatecommand=v_direccion)
        self.e_direccion.grid(row=3, column=1, sticky="w")

        tk.Label(left, text="Teléfono:", bg="white", font=label_font).grid(row=4, column=0, sticky="w", pady=4)
        self.e_telefono = tk.Entry(left, width=entry_w, validate="key", validatecommand=v_numeros)
        self.e_telefono.grid(row=4, column=1, sticky="w")

        tk.Label(left, text="Correo:", bg="white", font=label_font).grid(row=5, column=0, sticky="w", pady=4)
        self.e_correo = tk.Entry(left, width=entry_w)
        self.e_correo.grid(row=5, column=1, sticky="w")

        btn = tk.Button(left, text="Agregar", width=18, command=self.agregar_contacto)
        btn.grid(row=6, column=0, columnspan=2, pady=12, sticky="w")

        self.lb = tk.Listbox(right, width=48, height=14)
        self.lb.pack(side="left", fill="y")

        sb = tk.Scrollbar(right, orient="vertical", command=self.lb.yview)
        sb.pack(side="right", fill="y")

        self.lb.config(yscrollcommand=sb.set)

        # Cargar contactos del archivo
        self.cargar_contactos()

    #VALIDACIONES

    def validar_letras(self, texto):
        if texto == "": return True
        return bool(re.fullmatch(r"[A-Za-zÁÉÍÓÚáéíóúÑñ ]*", texto))

    def validar_numeros(self, texto):
        if texto == "": return True
        return texto.isdigit()

    def validar_fecha_caracteres(self, texto):
        if texto == "": return True
        return bool(re.fullmatch(r"[0-9/]*", texto))

    def validar_direccion_chars(self, texto):
        if texto == "": return True
        return bool(re.fullmatch(r"[A-Za-z0-9ÁÉÍÓÚáéíóúÑñ #\-\.,]*", texto))

    def on_fecha_focus_out(self, event):
        texto = self.e_fecha.get().strip()
        if texto == "": return
        normal = normalizar_fecha(texto)
        if normal is None:
            messagebox.showinfo("Mensaje", "Fecha inválida\n\nUse el formato DD/MM/YYYY")
            return
        self.e_fecha.delete(0, tk.END)
        self.e_fecha.insert(0, normal)

    def correo_valido(self, correo):
        patron = r"^[A-Za-z0-9\._\-]+@[A-Za-z0-9\.\-]+\.[A-Za-z]{2,63}$"
        return bool(re.fullmatch(patron, correo))


    def cargar_contactos(self):
        """Carga los contactos desde el archivo txt al Listbox."""
        if not os.path.exists(self.archivo):
            return

        with open(self.archivo, "r", encoding="utf-8") as f:
            bloque = []
            for linea in f:
                linea = linea.strip()
                if linea == "-------------------------":
                    if len(bloque) == 6:
                        nombre = bloque[0].split(": ")[1]
                        apellido = bloque[1].split(": ")[1]
                        fecha = bloque[2].split(": ")[1]
                        direccion = bloque[3].split(": ")[1]
                        telefono = bloque[4].split(": ")[1]
                        correo = bloque[5].split(": ")[1]
                        cadena = f"{nombre}-{apellido}-{fecha}-{direccion}-{telefono}-{correo}"
                        self.lb.insert(tk.END, cadena)
                    bloque = []
                else:
                    bloque.append(linea)


    def agregar_contacto(self):
        nombres = self.e_nombres.get().strip()
        apellidos = self.e_apellidos.get().strip()
        fecha = self.e_fecha.get().strip()
        direccion = self.e_direccion.get().strip()
        telefono = self.e_telefono.get().strip()
        correo = self.e_correo.get().strip()

        if not (nombres and apellidos and fecha and telefono and correo):
            messagebox.showinfo("Mensaje", "Error en ingreso de datos\n\nNo se permiten campos vacíos")
            return

        normal = normalizar_fecha(fecha)
        if normal is None:
            messagebox.showinfo("Mensaje", "Fecha inválida\n\nUse el formato DD/MM/YYYY")
            return
        fecha = normal

        if not telefono.isdigit() or len(telefono) < 7:
            messagebox.showinfo("Mensaje", "Teléfono inválido\n\nEl teléfono debe contener solo dígitos y ser válido.")
            return

        direccion_guardar = direccion if direccion else "null"

        if not self.correo_valido(correo):
            messagebox.showinfo("Mensaje", "Correo inválido\n\nIngrese un correo válido (usuario@dominio.ext).")
            return

        nuevo = f"{nombres}-{apellidos}-{fecha}-{direccion_guardar}-{telefono}-{correo}"

        # Evitar duplicados
        for i in range(self.lb.size()):
            existente = self.lb.get(i)
            if existente.split("-")[0] == nombres and \
               existente.split("-")[1] == apellidos and \
               existente.split("-")[2] == fecha and \
               existente.split("-")[4] == telefono:
                messagebox.showinfo("Mensaje", "El contacto ya está registrado.\nNo se puede duplicar.")
                return

        # Agregar a la lista
        self.lb.insert(tk.END, nuevo)

        # Guardar en archivo
        with open(self.archivo, "a", encoding="utf-8") as f:
            f.write(f"Nombre: {nombres}\n")
            f.write(f"Apellido: {apellidos}\n")
            f.write(f"Fecha de nacimiento: {fecha}\n")
            f.write(f"Dirección: {direccion_guardar}\n")
            f.write(f"Teléfono: {telefono}\n")
            f.write(f"Correo: {correo}\n")
            f.write("-------------------------\n")

        # Limpiar campos
        self.e_nombres.delete(0, tk.END)
        self.e_apellidos.delete(0, tk.END)
        self.e_fecha.delete(0, tk.END)
        self.e_direccion.delete(0, tk.END)
        self.e_telefono.delete(0, tk.END)
        self.e_correo.delete(0, tk.END)


if __name__ == "__main__":
    root = tk.Tk()
    app = VentanaContacto(root)
    root.mainloop()
