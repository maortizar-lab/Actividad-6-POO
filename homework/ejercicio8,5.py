import tkinter as tk
from tkinter import messagebox
from tkinter import simpledialog
from datetime import datetime, timedelta
from pathlib import Path
import re

# Intenté usar tkcalendar para datepicker; si no está instalado, se usa entrada manual.
try:
    from tkcalendar import Calendar
    TKCALENDAR_AVAILABLE = True
except Exception:
    TKCALENDAR_AVAILABLE = False

#Configuración
NUM_HABITACIONES = 10
PRECIO_POR_DIA = 50000
RUTA_ARCHIVO = Path('DatosHuespedes') / 'Huespedes.txt'

# Asegurar que la carpeta y archivo existan
RUTA_ARCHIVO.parent.mkdir(parents=True, exist_ok=True)
if not RUTA_ARCHIVO.exists():
    RUTA_ARCHIVO.write_text('', encoding='utf-8')

# Estado de habitaciones: None o dict con datos
habitaciones = [None] * NUM_HABITACIONES

# Ventanas abiertas (para evitar duplicados)
ventanas = {
    'consult': None,
    'salida': None,
    # 'registro_<i>' se añadirá dinámicamente
}

# Etiquetas de la ventana de consulta (para actualizar estado)
consult_labels = []

#Validaciones
NAME_RE = re.compile(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ ]+$")


def solo_letras_text(s: str) -> bool:
    return bool(NAME_RE.match(s.strip()))


def solo_numeros_text(s: str) -> bool:
    return s.isdigit()


def fecha_valida_basica(fecha_text: str) -> bool:
    """Valida formato YYYY-MM-DD y que la fecha no sea futura ni demasiado antigua."""
    try:
        f = datetime.strptime(fecha_text, '%Y-%m-%d')
    except Exception:
        return False
    hoy = datetime.now()
    if f > hoy:
        return False
    # No permitir fechas con más de 2 años de antigüedad
    if (hoy - f).days > 365 * 2:
        return False
    return True


#Helpers para archivo
def leer_texto_sin_total():
    """Lee archivo y devuelve contenido sin la línea Total costo huespedes: al final."""
    if not RUTA_ARCHIVO.exists():
        return ''
    text = RUTA_ARCHIVO.read_text(encoding='utf-8')
    idx = text.find('Total costo huespedes:')
    if idx != -1:
        return text[:idx]
    return text


def calcular_total_desde_texto(texto: str) -> int:
    matches = re.findall(r'Costo:\s*\$?\s*([0-9]+)', texto)
    return sum(int(m) for m in matches) if matches else 0


def agregar_registro_a_archivo(nombre, habitacion, fecha_ingreso, fecha_salida, dias, costo ):
    # Evitar duplicados exactos
    contenido = leer_texto_sin_total()
    bloque = (
        f"Nombre Huesped: {nombre}\n"
        f"Habitacion: {habitacion}\n"
        f"Dia ingreso: {fecha_ingreso}\n"
        f"Dia de Salida: {fecha_salida}\n"
        f"Cantidad de dias: {dias}\n"
        f"Costo: {costo}\n"
        "-----------------\n"
    )
    if bloque in contenido:
        return False
    nuevo_texto = contenido + bloque
    total = calcular_total_desde_texto(nuevo_texto)
    nuevo_texto += f"Total costo huespedes: {total}\n"
    RUTA_ARCHIVO.write_text(nuevo_texto, encoding='utf-8')
    return True


# Ventana: Consultar habitaciones
def ventana_consultar():
    win = ventanas.get('consult')
    if win and tk.Toplevel.winfo_exists(win):
        win.focus()
        return

    ventana = tk.Toplevel(root)
    ventana.title('Habitaciones')
    ventana.geometry('700x300')
    ventanas['consult'] = ventana

    tk.Label(ventana, text='Habitaciones', font=('Arial', 12, 'bold')).pack(pady=5)

    frame = tk.Frame(ventana)
    frame.pack()

    global consult_labels
    consult_labels = []

    for i in range(NUM_HABITACIONES):
        estado = 'Disponible' if habitaciones[i] is None else 'No disponible'
        lbl = tk.Label(frame, text=f'Habitación {i+1}\n{estado}',
                       relief='groove', width=15, height=3)
        lbl.grid(row=i//5, column=i%5, padx=5, pady=5)
        consult_labels.append(lbl)

    # Selección de habitación
    sel_frame = tk.Frame(ventana)
    sel_frame.pack(pady=10)

    tk.Label(sel_frame, text='Habitación a reservar:').grid(row=0, column=0)
    entrada = tk.Entry(sel_frame, width=5, validate='key')
    entrada.grid(row=0, column=1)

    def validate_digit(S):
        return S.isdigit() if S else True

    vcmd = (root.register(validate_digit), '%S')
    entrada.config(validatecommand=vcmd)

    def reservar():
        val = entrada.get().strip()
        if not val:
            messagebox.showerror('Error', 'Ingrese número de habitación')
            return
        try:
            n = int(val)
        except Exception:
            messagebox.showerror('Error', 'Número inválido')
            entrada.delete(0, tk.END)
            return
        if n < 1 or n > NUM_HABITACIONES:
            messagebox.showerror('Error', 'Número de habitación inválido')
            entrada.delete(0, tk.END)
            return
        if habitaciones[n-1] is not None:
            messagebox.showwarning('Ocupada', 'La habitación está ocupada.')
            entrada.delete(0, tk.END)
            return
        ventana_registro(n-1)
        entrada.delete(0, tk.END)

    tk.Button(sel_frame, text='Aceptar', command=reservar).grid(row=0, column=2, padx=5)

    def al_cerrar():
        ventanas['consult'] = None
        ventana.destroy()

    ventana.protocol('WM_DELETE_WINDOW', al_cerrar)


# Ventana: Registrar huésped
def ventana_registro(num):
    key = f'registro_{num}'
    win = ventanas.get(key)
    if win and tk.Toplevel.winfo_exists(win):
        win.focus()
        return

    if habitaciones[num] is not None:
        messagebox.showwarning('Ocupada', 'La habitación ya está ocupada.')
        return

    ventana = tk.Toplevel(root)
    ventana.title('Ingreso del huésped')
    ventanas[key] = ventana

    tk.Label(ventana, text=f'Habitación: {num+1}', font=('Arial', 12)).pack()

    frame = tk.Frame(ventana)
    frame.pack(padx=10, pady=10)

    # Validaciones
    v_letras = (ventana.register(lambda S: S.isalpha() or S.isspace() or S==''), '%S')
    v_numeros = (ventana.register(lambda S: S.isdigit() or S==''), '%S')
    v_fecha = (ventana.register(lambda s: re.match(r'^[0-9-]*$', s) is not None), '%S')

    # Fecha
    tk.Label(frame, text='Fecha (aaaa-mm-dd):').grid(row=0, column=0, sticky='w')
    fecha = tk.Entry(frame, validate='key')
    fecha.insert(0, datetime.now().strftime('%Y-%m-%d'))
    fecha.grid(row=0, column=1)
    fecha.config(validatecommand=v_fecha)

    # If tkcalendar available, add small button to pick date
    def abrir_datepicker(target_entry):
        if not TKCALENDAR_AVAILABLE:
            messagebox.showinfo('Info', 'No hay tkcalendar instalado; ingrese la fecha manualmente.')
            return
        cal_win = tk.Toplevel(ventana)
        cal = Calendar(cal_win, selectmode='day', year=datetime.now().year, month=datetime.now().month, day=datetime.now().day)
        cal.pack()

        def elegir():
            f = cal.get_date()
            # tkcalendar may return MM/DD/YY or MM/DD/YYYY depending on version/locale
            try:
                dt = datetime.strptime(f, '%m/%d/%y')
            except Exception:
                try:
                    dt = datetime.strptime(f, '%m/%d/%Y')
                except Exception:
                    messagebox.showerror('Error', 'Formato de fecha del calendar desconocido')
                    cal_win.destroy()
                    return
            target_entry.delete(0, tk.END)
            target_entry.insert(0, dt.strftime('%Y-%m-%d'))
            cal_win.destroy()

        tk.Button(cal_win, text='Elegir', command=elegir).pack()

    btn_date = tk.Button(frame, text='📅', command=lambda: abrir_datepicker(fecha))
    btn_date.grid(row=0, column=2, padx=4)

    # Nombre
    tk.Label(frame, text='Nombre:').grid(row=1, column=0, sticky='w')
    nombre = tk.Entry(frame, validate='key')
    nombre.grid(row=1, column=1)
    nombre.config(validatecommand=v_letras)

    # Apellidos
    tk.Label(frame, text='Apellidos:').grid(row=2, column=0, sticky='w')
    apellidos = tk.Entry(frame, validate='key')
    apellidos.grid(row=2, column=1)
    apellidos.config(validatecommand=v_letras)

    # Documento
    tk.Label(frame, text='Doc. Identidad:').grid(row=3, column=0, sticky='w')
    doc = tk.Entry(frame, validate='key')
    doc.grid(row=3, column=1)
    doc.config(validatecommand=v_numeros)

    def aceptar():
        f = fecha.get().strip()
        if not fecha_valida_basica(f):
            messagebox.showerror('Error', 'Fecha inválida. Use formato aaaa-mm-dd, no futura ni >2 años atrás')
            return
        n = nombre.get().strip()
        a = apellidos.get().strip()
        d = doc.get().strip()
        if not n or not a or not d:
            messagebox.showerror('Error', 'Complete todos los campos')
            return
        if not solo_letras_text(n) or not solo_letras_text(a):
            messagebox.showerror('Error', 'Nombre y apellidos solo deben contener letras y espacios')
            return
        if not solo_numeros_text(d):
            messagebox.showerror('Error', 'Documento solo debe contener números')
            return

        habitaciones[num] = {
            'fecha_ingreso': f,
            'nombre': n + ' ' + a,
            'apellidos': a,
            'doc': d
        }
        messagebox.showinfo('Registro', 'El huésped ha sido registrado')
        # Actualizamos etiqueta en ventana consultar si está abierta
        if consult_labels:
            consult_labels[num].config(text=f'Habitación {num+1}\nNo disponible')
        # cerrar ventana registro
        ventanas[key] = None
        ventana.destroy()

    tk.Button(ventana, text='Aceptar', command=aceptar).pack(pady=5)
    tk.Button(ventana, text='Cancelar', command=lambda: (ventanas.__setitem__(key, None), ventana.destroy())).pack()


#Ventana: Salida de huésped
def salida_huesped():
    win = ventanas.get('salida')
    if win and tk.Toplevel.winfo_exists(win):
        win.focus()
        return

    num = simpledialog.askinteger('Salida', 'Ingrese número de habitación:')
    if num is None:
        return
    if num < 1 or num > NUM_HABITACIONES:
        messagebox.showerror('Error', 'Número inválido')
        return

    idx = num - 1
    datos = habitaciones[idx]

    if datos is None:
        messagebox.showwarning('Vacía', 'La habitación está libre')
        return

    ventana = tk.Toplevel(root)
    ventana.title('Salida huésped')
    ventanas['salida'] = ventana

    tk.Label(ventana, text=f'Habitación: {num}', font=('Arial', 12)).pack()

    frame = tk.Frame(ventana)
    frame.pack(pady=10)

    tk.Label(frame, text='Fecha de ingreso:').grid(row=0, column=0)
    tk.Label(frame, text=datos['fecha_ingreso']).grid(row=0, column=1)

    tk.Label(frame, text='Fecha de salida (aaaa-mm-dd):').grid(row=1, column=0)
    salida = tk.Entry(frame)
    salida.insert(0, datetime.now().strftime('%Y-%m-%d'))
    salida.grid(row=1, column=1)

    # datepicker button
    def abrir_datepicker_salida():
        if not TKCALENDAR_AVAILABLE:
            messagebox.showinfo('Info', 'No hay tkcalendar instalado; ingrese la fecha manualmente.')
            return
        cal_win = tk.Toplevel(ventana)
        cal = Calendar(cal_win, selectmode='day', year=datetime.now().year, month=datetime.now().month, day=datetime.now().day)
        cal.pack()

        def elegir():
            f = cal.get_date()
            try:
                dt = datetime.strptime(f, '%m/%d/%y')
            except Exception:
                try:
                    dt = datetime.strptime(f, '%m/%d/%Y')
                except Exception:
                    messagebox.showerror('Error', 'Formato de fecha del calendar desconocido')
                    cal_win.destroy()
                    return
            salida.delete(0, tk.END)
            salida.insert(0, dt.strftime('%Y-%m-%d'))
            cal_win.destroy()

        tk.Button(cal_win, text='Elegir', command=elegir).pack()

    btn_date = tk.Button(frame, text='📅', command=abrir_datepicker_salida)
    btn_date.grid(row=1, column=2, padx=4)

    resultado = tk.Label(frame, text='Cantidad de días: ')
    resultado.grid(row=2, column=0, columnspan=2)

    total_lbl = tk.Label(frame, text='Total: $')
    total_lbl.grid(row=3, column=0, columnspan=2)

    desglose_lbl = tk.Label(frame, text='Desglose: -')
    desglose_lbl.grid(row=4, column=0, columnspan=2)

    def calcular():
        try:
            f1 = datetime.strptime(datos['fecha_ingreso'], '%Y-%m-%d')
            f2 = datetime.strptime(salida.get(), '%Y-%m-%d')
            dias = (f2 - f1).days
            if dias <= 0:
                raise ValueError('La fecha de salida debe ser posterior a la de ingreso')
            if dias > 365:
                raise ValueError('La estadía no puede superar 365 días')
            resultado.config(text=f'Cantidad de días: {dias}')
            total = dias * PRECIO_POR_DIA
            total_lbl.config(text=f'Total: ${total}')
            desglose_lbl.config(text=f'Desglose: {dias} días x ${PRECIO_POR_DIA} = ${total}')
        except Exception as e:
            messagebox.showerror('Error', str(e))

    tk.Button(ventana, text='Calcular', command=calcular).pack(pady=5)

    def registrar():
        # Validamos que se haya calculado
        txt = resultado.cget('text')
        if 'Cantidad de días:' not in txt or txt.strip() == 'Cantidad de días:':
            messagebox.showerror('Error', 'Primero calcule la cantidad de días')
            return
        dias = int(txt.split(':')[-1].strip())
        if dias <= 0 or dias > 365:
            messagebox.showerror('Error', 'Rango de días inválido')
            return
        costo = dias * PRECIO_POR_DIA
        nombre = datos['nombre']
        f_ing = datos['fecha_ingreso']
        f_sal = salida.get().strip()
        # Guardar en archivo (se sobrescribe el Total al final)
        RUTA_ARCHIVO.parent.mkdir(parents=True, exist_ok=True)
        # Evitar duplicados: comprobar si ya existe
        contenido = leer_texto_sin_total()
        bloque_simple = (
            f"Nombre Huesped: {nombre}\n"
            f"Dia ingreso: {f_ing}\n"
            f"Dia de Salida: {f_sal}\n"
        )
        if bloque_simple in contenido:
            messagebox.showwarning('Aviso', 'Ya existe un registro de salida para este huésped en esas fechas.')
            return
        # añadir habitación en el registro (pasamos habitación 1-based para el archivo)
        agregado = agregar_registro_a_archivo(nombre, num, f_ing, f_sal, dias, costo)
        if agregado:
            messagebox.showinfo('Salida', 'Salida registrada y guardada en archivo')
        else:
            messagebox.showwarning('Aviso', 'El registro ya existía exactamente (no se duplicó)')
        # Liberar habitación
        habitaciones[idx] = None
        # Actualizar UI de consulta si está abierta
        if consult_labels:
            consult_labels[idx].config(text=f'Habitación {idx+1}\nDisponible')
        # limpiar campos
        salida.delete(0, tk.END)
        resultado.config(text='Cantidad de días: ')
        total_lbl.config(text='Total: $')
        desglose_lbl.config(text='Desglose: -')
        ventanas['salida'] = None
        ventana.destroy()

    tk.Button(ventana, text='RegistrarSalida', command=registrar).pack(pady=5)

    def al_cerrar():
        ventanas['salida'] = None
        ventana.destroy()

    ventana.protocol('WM_DELETE_WINDOW', al_cerrar)


#Ventana principal
root = tk.Tk()
root.title('Hotel')
root.geometry('400x300')

menu = tk.Menu(root)
root.config(menu=menu)

menu_principal = tk.Menu(menu, tearoff=0)
menu.add_cascade(label='Menú', menu=menu_principal)

menu_principal.add_command(label='Consultar habitaciones', command=ventana_consultar)
menu_principal.add_command(label='Salida de huéspedes', command=salida_huesped)

# Mensaje informativo y ejecución
lbl = tk.Label(root, text='Bienvenido al sistema de gestión hotelera', pady=20)
lbl.pack()

root.mainloop()
