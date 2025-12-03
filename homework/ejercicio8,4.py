import tkinter as tk
from tkinter import ttk, messagebox
import os
import re

#Clase Empleado
class Empleado:
    def __init__(self, nombre, apellidos, cargo, genero,
                 salario_dia, dias, otros, salud, pension):
        self.nombre = nombre
        self.apellidos = apellidos
        self.cargo = cargo
        self.genero = genero
        self.salario_dia = salario_dia
        self.dias = dias
        self.otros = otros
        self.salud = salud
        self.pension = pension

    def salario_mensual(self):
        return (self.salario_dia * self.dias) + self.otros - self.salud - self.pension


#Clase Nomina
class Nomina:
    def __init__(self):
        self.empleados = []

    def agregar(self, emp: Empleado):
        self.empleados.append(emp)

    def total(self):
        return sum(e.salario_mensual() for e in self.empleados)

    def guardar(self, ruta):
        with open(ruta, "w", encoding="utf-8") as f:
            for e in self.empleados:
                f.write(f"Nombre = {e.nombre}\n")
                f.write(f"Apellidos = {e.apellidos}\n")
                f.write(f"Cargo = {e.cargo.upper()}\n")
                f.write(f"Género = {e.genero.upper()}\n")
                f.write(f"Salario = ${e.salario_dia}\n")
                f.write(f"Días trabajados = {e.dias}\n")
                f.write(f"Otros ingresos = ${e.otros}\n")
                f.write(f"Pagos salud = ${e.salud}\n")
                f.write(f"Aportes pensiones = ${e.pension}\n")
                f.write("---------\n\n")
            f.write(f"Total nómina = ${self.total():,.2f}\n")

    def cargar(self, ruta):
        """Carga empleados desde un archivo con el formato especificado.
           Si el archivo no existe o está vacío, no hace nada."""
        if not os.path.exists(ruta):
            return

        with open(ruta, "r", encoding="utf-8") as f:
            lines = [ln.strip() for ln in f.readlines()]

        emp_data = {}
        for ln in lines:
            if ln == "" :
                continue
            if ln.startswith("---------"):
                if emp_data:
                    try:
                        emp = Empleado(
                            emp_data.get("Nombre", ""),
                            emp_data.get("Apellidos", ""),
                            emp_data.get("Cargo", ""),
                            emp_data.get("Género", ""),
                            float(emp_data.get("Salario", "0").replace("$", "").replace(",", "")),
                            int(emp_data.get("Días trabajados", "0")),
                            float(emp_data.get("Otros ingresos", "0").replace("$", "").replace(",", "")),
                            float(emp_data.get("Pagos salud", "0").replace("$", "").replace(",", "")),
                            float(emp_data.get("Aportes pensiones", "0").replace("$", "").replace(",", "")),
                        )
                        self.empleados.append(emp)
                    except Exception:
                        pass
                    emp_data = {}
                continue

            # línea con formato 
            if "=" in ln:
                clave, valor = [p.strip() for p in ln.split("=", 1)]
                emp_data[clave] = valor

        if emp_data:
            try:
                emp = Empleado(
                    emp_data.get("Nombre", ""),
                    emp_data.get("Apellidos", ""),
                    emp_data.get("Cargo", ""),
                    emp_data.get("Género", ""),
                    float(emp_data.get("Salario", "0").replace("$", "").replace(",", "")),
                    int(emp_data.get("Días trabajados", "0")),
                    float(emp_data.get("Otros ingresos", "0").replace("$", "").replace(",", "")),
                    float(emp_data.get("Pagos salud", "0").replace("$", "").replace(",", "")),
                    float(emp_data.get("Aportes pensiones", "0").replace("$", "").replace(",", "")),
                )
                self.empleados.append(emp)
            except Exception:
                pass


#Ventana Principal
class VentanaPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Nómina")
        self.geometry("360x300")
        self.resizable(False, False)

        self.nomina = Nomina()

        # Crear carpeta para datos y archivo fijo
        self.carpeta = os.path.join(os.getcwd(), "DatosNomina")
        if not os.path.exists(self.carpeta):
            os.makedirs(self.carpeta)
        self.ruta_fija = os.path.join(self.carpeta, "Nomina.txt")

        # Cargar empleados existentes
        self.nomina.cargar(self.ruta_fija)

        # referencia para la ventana agregar
        self.add_window = None

        # Menú
        self._crear_menu()

        tk.Label(self, text="Sistema de Nómina", font=("Arial", 16)).pack(pady=12)
        tk.Label(self, text="Use el menú para administrar empleados").pack()
        self.resumen_label = tk.Label(self, text=self._resumen_text())
        self.resumen_label.pack(pady=20)

    def _crear_menu(self):
        barra = tk.Menu(self)
        self.config(menu=barra)
        menu = tk.Menu(barra, tearoff=0)
        barra.add_cascade(label="Menú", menu=menu)
        menu.add_command(label="Agregar empleado", command=self.abrir_agregar)
        menu.add_command(label="Calcular nómina", command=self.abrir_calculo)
        menu.add_command(label="Guardar archivo", command=self.guardar_archivo)

    def _resumen_text(self):
        total_emp = len(self.nomina.empleados)
        total_nomina = self.nomina.total()
        return f"Empleados registrados: {total_emp}\nTotal nómina: ${total_nomina:,.2f}"

    #Ventana agregar
    def abrir_agregar(self):
        if self.add_window and tk.Toplevel.winfo_exists(self.add_window):
            try:
                self.add_window.lift()
                self.add_window.focus_force()
            except Exception:
                pass
            return

        self.add_window = tk.Toplevel(self)
        self.add_window.title("Agregar Empleado")
        self.add_window.geometry("380x520")
        self.add_window.resizable(False, False)

        def on_close():
            try:
                self.add_window.destroy()
            finally:
                self.add_window = None

        self.add_window.protocol("WM_DELETE_WINDOW", on_close)

        v = self.add_window

        re_letras = re.compile(r'^[A-Za-zÁÉÍÓÚáéíóúÑñ ]*$')
        def validar_letras(P):
            return bool(re_letras.match(P))

        re_num = re.compile(r'^[0-9]*\.?[0-9]*$')  
        def validar_num(P):
            return bool(re_num.match(P))

        vcmd_letras = (v.register(validar_letras), "%P")
        vcmd_num = (v.register(validar_num), "%P")

        padx = 20
        y = 20
        dy = 36

        tk.Label(v, text="Nombre:").place(x=padx, y=y)
        nombre = tk.Entry(v, validate="key", validatecommand=vcmd_letras)
        nombre.place(x=160, y=y, width=180)
        y += dy

        tk.Label(v, text="Apellidos:").place(x=padx, y=y)
        apellidos = tk.Entry(v, validate="key", validatecommand=vcmd_letras)
        apellidos.place(x=160, y=y, width=180)
        y += dy

        tk.Label(v, text="Cargo:").place(x=padx, y=y)
        cargo = ttk.Combobox(v, state="readonly",
                             values=["Directivo", "Estratégico", "Operativo"])
        cargo.place(x=160, y=y, width=180)
        y += dy

        tk.Label(v, text="Género:").place(x=padx, y=y)
        genero_var = tk.StringVar(value="Masculino")
        tk.Radiobutton(v, text="Masculino", variable=genero_var, value="Masculino").place(x=160, y=y)
        tk.Radiobutton(v, text="Femenino", variable=genero_var, value="Femenino").place(x=260, y=y)
        y += dy

        tk.Label(v, text="Salario por día:").place(x=padx, y=y)
        salario = tk.Entry(v, validate="key", validatecommand=vcmd_num)
        salario.place(x=160, y=y, width=120)
        y += dy

        tk.Label(v, text="Días trabajados mes:").place(x=padx, y=y)
        dias_var = tk.IntVar(value=1)
        dias = tk.Spinbox(v, from_=1, to=30, textvariable=dias_var, width=5)  # flechitas y limite 1-30
        dias.place(x=260, y=y)
        y += dy

        tk.Label(v, text="Otros ingresos:").place(x=padx, y=y)
        otros = tk.Entry(v, validate="key", validatecommand=vcmd_num)
        otros.place(x=160, y=y, width=120)
        y += dy

        tk.Label(v, text="Pagos salud:").place(x=padx, y=y)
        salud = tk.Entry(v, validate="key", validatecommand=vcmd_num)
        salud.place(x=160, y=y, width=120)
        y += dy

        tk.Label(v, text="Aportes pensiones:").place(x=padx, y=y)
        pension = tk.Entry(v, validate="key", validatecommand=vcmd_num)
        pension.place(x=160, y=y, width=120)
        y += dy

        # botones: Agregar y Borrar
        def limpiar_campos():
            nombre.delete(0, tk.END)
            apellidos.delete(0, tk.END)
            cargo.set("")
            genero_var.set("Masculino")
            salario.delete(0, tk.END)
            dias_var.set(1)
            otros.delete(0, tk.END)
            salud.delete(0, tk.END)
            pension.delete(0, tk.END)

        def agregar_empleado():
            if (not nombre.get().strip() or not apellidos.get().strip() or cargo.get().strip() == "" or
                not salario.get().strip() or not dias_var.get() or not otros.get().strip() or
                not salud.get().strip() or not pension.get().strip()):
                messagebox.showerror("Error", "Todos los campos son obligatorios")
                return

            try:
                sal = float(salario.get())
                dias_val = int(dias_var.get())
                if dias_val < 1 or dias_val > 30:
                    messagebox.showerror("Error", "Días trabajados debe estar entre 1 y 30")
                    return
                otros_val = float(otros.get())
                salud_val = float(salud.get())
                pension_val = float(pension.get())
            except Exception:
                messagebox.showerror("Error", "Los valores numéricos no son válidos")
                return

            emp = Empleado(
                nombre.get().strip(),
                apellidos.get().strip(),
                cargo.get().strip(),
                genero_var.get().strip(),
                sal,
                dias_val,
                otros_val,
                salud_val,
                pension_val
            )

            self.nomina.agregar(emp)
            self.resumen_label.config(text=self._resumen_text())

            messagebox.showinfo("OK", "Empleado agregado correctamente")
            limpiar_campos()

        tk.Button(v, text="Agregar", width=12, command=agregar_empleado).place(x=85, y=420)
        tk.Button(v, text="Borrar", width=12, command=limpiar_campos).place(x=200, y=420)

    #Ventana cálculo
    def abrir_calculo(self):
        
        v = tk.Toplevel(self)
        v.title("Cálculo de nómina")
        v.geometry("520x420")
        v.resizable(False, False)

        columnas = ("Nombre", "Apellidos", "Cargo", "Género", "Sueldo")
        tabla = ttk.Treeview(v, columns=columnas, show="headings", height=12)
        tabla.place(x=10, y=10, width=500, height=330)

        for c in columnas:
            tabla.heading(c, text=c)
            tabla.column(c, width=100 if c != "Sueldo" else 120, anchor="center")

        for e in self.nomina.empleados:
            tabla.insert("", tk.END,
                         values=(e.nombre, e.apellidos, e.cargo, e.genero,
                                 f"${e.salario_mensual():,.2f}"))

        tk.Label(v, text=f"Total nómina: ${self.nomina.total():,.2f}",
                 font=("Arial", 13, "bold")).place(x=10, y=350)

        
        def recargar_desde_archivo():
            self.nomina.empleados.clear()
            self.nomina.cargar(self.ruta_fija)
            for it in tabla.get_children():
                tabla.delete(it)
            for e in self.nomina.empleados:
                tabla.insert("", tk.END,
                             values=(e.nombre, e.apellidos, e.cargo, e.genero,
                                     f"${e.salario_mensual():,.2f}"))
            lbl_total.config(text=f"Total nómina: ${self.nomina.total():,.2f}")
            self.resumen_label.config(text=self._resumen_text())

        lbl_total = tk.Label(v, text=f"Total nómina: ${self.nomina.total():,.2f}",
                             font=("Arial", 13, "bold"))
        lbl_total.place(x=10, y=350)

        tk.Button(v, text="Recargar desde archivo", command=recargar_desde_archivo).place(x=350, y=350)

    #Guardar archivo
    def guardar_archivo(self):
        ruta = self.ruta_fija
        self.nomina.guardar(ruta)
        messagebox.showinfo("OK", f"Archivo guardado en:\n{ruta}")
        self.resumen_label.config(text=self._resumen_text())


#Ejecutar
if __name__ == "__main__":
    app = VentanaPrincipal()
    app.mainloop()