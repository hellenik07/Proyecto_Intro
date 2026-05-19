import os
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox

# --- RUTAS DE ARCHIVOS ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_FILE = os.path.join(BASE_DIR, 'users.txt')
EVENTS_FILE = os.path.join(BASE_DIR, 'events.txt')

# --- LÓGICA DE DATOS (Guardar y Cargar) ---
def ensure_files_exist():
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            f.write('admin;admin;admin;Administrador Principal;admin@sistema.com\n')
    if not os.path.exists(EVENTS_FILE):
        open(EVENTS_FILE, 'w', encoding='utf-8').close()

def load_users():
    users = {}
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                parts = line.strip().split(';')
                if len(parts) >= 3:
                    username = parts[0]
                    users[username] = {
                        'password': parts[1],
                        'role': parts[2],
                        'fullname': parts[3] if len(parts) > 3 else username,
                        'email': parts[4] if len(parts) > 4 else 'N/A'
                    }
    return users

def save_user(username, password, role, fullname, email):
    users = load_users()
    if username in users: return False, 'El usuario ya existe.'
    with open(USERS_FILE, 'a', encoding='utf-8') as f:
        f.write(f"{username};{password};{role};{fullname};{email}\n")
    return True, 'Usuario registrado con éxito.'

def authenticate(username, password):
    users = load_users()
    user = users.get(username)
    if user and user['password'] == password:
        return True, user['role'], user['fullname']
    return False, None, None

def load_events():
    events = []
    if os.path.exists(EVENTS_FILE):
        with open(EVENTS_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                parts = line.strip().split('|')
                if len(parts) >= 4:
                    events.append({
                        'id': parts[0], 'name': parts[1], 'date': parts[2], 'location': parts[3],
                        'price': parts[4] if len(parts) > 4 else 'N/A',
                        'genre': parts[5] if len(parts) > 5 else 'N/A',
                        'artist': parts[6] if len(parts) > 6 else 'N/A'
                    })
    return events

def save_event(name, date, location, price, genre, artist):
    events = load_events()
    next_id = int(events[-1]['id']) + 1 if events else 1
    with open(EVENTS_FILE, 'a', encoding='utf-8') as f:
        f.write(f"{next_id}|{name}|{date}|{location}|{price}|{genre}|{artist}\n")
    return True

# --- VENTANA PRINCIPAL ---
class App(tb.Window):
    def __init__(self):
        # Usamos el tema 'minty' para tonos pastel (verde menta, gris suave y blanco)
        super().__init__(themename='minty')
        self.title('Gestor de Eventos Musicales')
        self.geometry('1000x700') 
        self.position_center() 
        ensure_files_exist()

        self.current_user = None
        self.current_role = None
        self.current_fullname = None

        self.container = tb.Frame(self)
        self.container.pack(fill=BOTH, expand=YES)
        
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.frames = {
            'LoginPage': LoginPage(self.container, self),
            'RegisterPage': RegisterPage(self.container, self),
            'HomePage': HomePage(self.container, self)
        }
        
        for frame in self.frames.values():
            frame.grid(row=0, column=0, sticky='nsew')

        self.show_frame('LoginPage')

    def show_frame(self, page_name):
        self.frames[page_name].tkraise()

    def login(self, username, role, fullname):
        self.current_user = username
        self.current_role = role
        self.current_fullname = fullname
        self.frames['HomePage'].refresh()
        self.show_frame('HomePage')

    def logout(self):
        self.current_user = None
        self.current_role = None
        self.current_fullname = None
        self.show_frame('LoginPage')


# --- PANTALLA 1: INICIO DE SESIÓN ---
class LoginPage(tb.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        tb.Label(self, text='').pack(pady=40)
        
        # Título en tono verde menta pastel suave
        tb.Label(self, text='Bienvenido al Sistema', font=('Arial', 28, 'bold'), bootstyle='primary').pack(pady=(0, 30))

        tb.Label(self, text='Usuario:', font=('Arial', 11)).pack()
        self.entry_user = tb.Entry(self, width=40, bootstyle="secondary")
        self.entry_user.pack(pady=(0, 20))

        tb.Label(self, text='Contraseña:', font=('Arial', 11)).pack()
        self.entry_pass = tb.Entry(self, width=40, show='*', bootstyle="secondary")
        self.entry_pass.pack(pady=(0, 30))

        # Botones estéticos y contorneados (Estilo pastel)
        tb.Button(self, text='ENTRAR', width=25, bootstyle='success', command=self.do_login).pack(pady=6)
        tb.Button(self, text='Crear una cuenta', width=25, bootstyle='outline-primary', command=lambda: controller.show_frame('RegisterPage')).pack(pady=6)
        tb.Button(self, text='Salir del Sistema', width=25, bootstyle='secondary-outline', command=controller.destroy).pack(pady=(40, 0))

    def do_login(self):
        user = self.entry_user.get().strip()
        pwd = self.entry_pass.get().strip()
        
        if not user or not pwd:
            messagebox.showwarning('Cuidado', 'Por favor ingresa usuario y contraseña.')
            return

        ok, role, fullname = authenticate(user, pwd)
        if ok:
            self.entry_user.delete(0, 'end')
            self.entry_pass.delete(0, 'end')
            self.controller.login(user, role, fullname)
        else: 
            messagebox.showerror('Error', 'Contraseña o usuario incorrecto.')


# --- PANTALLA 2: REGISTRO ---
class RegisterPage(tb.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        tb.Label(self, text='').pack(pady=20) 
        tb.Label(self, text='Crear Nueva Cuenta', font=('Arial', 24, 'bold'), bootstyle='primary').pack(pady=(0, 20))

        form_frame = tb.Frame(self)
        form_frame.pack()

        tb.Label(form_frame, text='Nombre Completo:').pack(anchor='w')
        self.entry_fullname = tb.Entry(form_frame, width=45, bootstyle='secondary')
        self.entry_fullname.pack(pady=(0, 15))

        tb.Label(form_frame, text='Correo Electrónico:').pack(anchor='w')
        self.entry_email = tb.Entry(form_frame, width=45, bootstyle='secondary')
        self.entry_email.pack(pady=(0, 15))

        tb.Label(form_frame, text='Nombre de Usuario:').pack(anchor='w')
        self.entry_user = tb.Entry(form_frame, width=45, bootstyle='secondary')
        self.entry_user.pack(pady=(0, 15))

        tb.Label(form_frame, text='Contraseña:').pack(anchor='w')
        self.entry_pass = tb.Entry(form_frame, width=45, show='*', bootstyle='secondary')
        self.entry_pass.pack(pady=(0, 15))

        self.role_var = tb.StringVar(value='user')
        roles_frame = tb.Frame(form_frame)
        roles_frame.pack(pady=10)
        tb.Radiobutton(roles_frame, text='Usuario Normal', variable=self.role_var, value='user', bootstyle='primary').pack(side=LEFT, padx=15)
        tb.Radiobutton(roles_frame, text='Administrador', variable=self.role_var, value='admin', bootstyle='primary').pack(side=LEFT, padx=15)

        btns_frame = tb.Frame(form_frame)
        btns_frame.pack(pady=25)
        tb.Button(btns_frame, text='Cancelar', width=15, bootstyle='outline-danger', command=self.do_cancel).pack(side=LEFT, padx=10)
        tb.Button(btns_frame, text='Guardar Cuenta', width=15, bootstyle='success', command=self.do_register).pack(side=LEFT, padx=10)

    def clear_fields(self):
        for entry in (self.entry_fullname, self.entry_email, self.entry_user, self.entry_pass):
            entry.delete(0, 'end')
        self.role_var.set('user')

    def do_cancel(self):
        self.clear_fields()
        self.controller.show_frame('LoginPage')

    def do_register(self):
        fullname = self.entry_fullname.get().strip()
        email = self.entry_email.get().strip()
        user = self.entry_user.get().strip()
        pwd = self.entry_pass.get().strip()

        if not all([fullname, email, user, pwd]):
            messagebox.showwarning('Atención', 'No dejes campos vacíos.')
            return

        ok, msg = save_user(user, pwd, self.role_var.get(), fullname, email)
        if ok:
            messagebox.showinfo('¡Listo!', msg)
            self.clear_fields()
            self.controller.show_frame('LoginPage')
        else: 
            messagebox.showerror('Error', msg)


# --- PANTALLA 3: SISTEMA PRINCIPAL (HOME) ---
class HomePage(tb.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        # Barra superior color menta pastel suave
        header = tb.Frame(self, bootstyle='primary')
        header.pack(fill=X)
        self.label_user = tb.Label(header, text='', font=('Arial', 12, 'bold'), bootstyle='inverse-primary')
        self.label_user.pack(side=LEFT, padx=20, pady=15)

        tb.Button(header, text='Cerrar Sesión', bootstyle='danger-outline', command=controller.logout).pack(side=RIGHT, padx=15, pady=10)

        # Contenedor del administrador con un tono gris/menta muy sutil
        self.admin_frame = tb.Frame(self, bootstyle='secondary', padding=15)
        
        tb.Label(self.admin_frame, text='Panel de Administración: Crear Nuevo Evento', font=('Arial', 12, 'bold'), bootstyle='inverse-secondary').grid(row=0, column=0, columnspan=6, pady=(0, 15), sticky='w')

        tb.Label(self.admin_frame, text='Nombre:', bootstyle='inverse-secondary').grid(row=1, column=0, padx=5, pady=8, sticky='e')
        self.e_name = tb.Entry(self.admin_frame, width=22)
        self.e_name.grid(row=1, column=1, padx=5, pady=8)

        tb.Label(self.admin_frame, text='Fecha:', bootstyle='inverse-secondary').grid(row=1, column=2, padx=5, pady=8, sticky='e')
        self.e_date = tb.Entry(self.admin_frame, width=18)
        self.e_date.grid(row=1, column=3, padx=5, pady=8)

        tb.Label(self.admin_frame, text='Lugar:', bootstyle='inverse-secondary').grid(row=1, column=4, padx=5, pady=8, sticky='e')
        self.e_loc = tb.Entry(self.admin_frame, width=22)
        self.e_loc.grid(row=1, column=5, padx=5, pady=8)

        tb.Label(self.admin_frame, text='Precio:', bootstyle='inverse-secondary').grid(row=2, column=0, padx=5, pady=8, sticky='e')
        self.e_price = tb.Entry(self.admin_frame, width=22)
        self.e_price.grid(row=2, column=1, padx=5, pady=8)

        tb.Label(self.admin_frame, text='Género:', bootstyle='inverse-secondary').grid(row=2, column=2, padx=5, pady=8, sticky='e')
        self.e_genre = tb.Entry(self.admin_frame, width=18)
        self.e_genre.grid(row=2, column=3, padx=5, pady=8)

        tb.Label(self.admin_frame, text='Artista:', bootstyle='inverse-secondary').grid(row=2, column=4, padx=5, pady=8, sticky='e')
        self.e_artist = tb.Entry(self.admin_frame, width=22)
        self.e_artist.grid(row=2, column=5, padx=5, pady=8)

        btns_admin = tb.Frame(self.admin_frame, bootstyle='secondary')
        btns_admin.grid(row=3, column=0, columnspan=6, pady=12)
        tb.Button(btns_admin, text='Limpiar Casillas', bootstyle='light', command=self.clear_event_form).pack(side=LEFT, padx=5)
        tb.Button(btns_admin, text='Guardar Evento', bootstyle='success', command=self.create_event).pack(side=LEFT, padx=5)

        # Tabla visual de eventos
        self.tree = tb.Treeview(self, columns=('id', 'name', 'date', 'location', 'price', 'genre', 'artist'), show='headings', bootstyle='primary')
        self.tree.heading('id', text='ID')
        self.tree.heading('name', text='Nombre')
        self.tree.heading('date', text='Fecha')
        self.tree.heading('location', text='Lugar')
        self.tree.heading('price', text='Precio')
        self.tree.heading('genre', text='Género')
        self.tree.heading('artist', text='Artista')

        self.tree.column('id', width=40, anchor='center')
        self.tree.column('name', width=160)
        self.tree.column('date', width=90, anchor='center')
        self.tree.column('location', width=150)
        self.tree.column('price', width=80, anchor='center')
        self.tree.column('genre', width=110)
        self.tree.column('artist', width=150)

        self.tree.pack(fill=BOTH, expand=YES, padx=20, pady=20)

    def refresh(self):
        fullname = self.controller.current_fullname
        role = self.controller.current_role

        self.label_user.config(text=f'🎧 Bienvenido, {fullname}   |   Acceso: {role.capitalize()}')

        if role == 'admin':
            self.admin_frame.pack(fill=X, padx=20, pady=20, before=self.tree)
        else:
            self.admin_frame.pack_forget()

        for i in self.tree.get_children(): 
            self.tree.delete(i)
        
        for ev in load_events():
            self.tree.insert('', 'end', values=(
                ev['id'], ev['name'], ev['date'], ev['location'],
                ev['price'], ev['genre'], ev['artist']
            ))

    def clear_event_form(self):
        for entry in (self.e_name, self.e_date, self.e_loc, self.e_price, self.e_genre, self.e_artist):
            entry.delete(0, 'end')

    def create_event(self):
        name = self.e_name.get().strip()
        date = self.e_date.get().strip()
        loc = self.e_loc.get().strip()
        price = self.e_price.get().strip()
        genre = self.e_genre.get().strip()
        artist = self.e_artist.get().strip()

        if not all([name, date, loc, price, genre, artist]):
            messagebox.showwarning('Atención', 'Por favor, llena todas las casillas.')
            return

        save_event(name, date, loc, price, genre, artist)
        self.clear_event_form()
        self.refresh()
        messagebox.showinfo('¡Éxito!', 'Evento guardado correctamente.')

# --- INICIO DEL PROGRAMA ---
if __name__ == '__main__':
    app = App()
    app.mainloop()
    