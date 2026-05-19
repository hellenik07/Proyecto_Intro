import os
import tkinter as tk
from tkinter import messagebox, ttk

# Rutas de archivos de datos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_FILE = os.path.join(BASE_DIR, 'users.txt')
EVENTS_FILE = os.path.join(BASE_DIR, 'events.txt')

# Utilidades de datos
def ensure_files_exist():
    if not os.path.exists(USERS_FILE):
        # usuario por defecto: admin / admin (rol: admin)
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            f.write('admin;admin;admin\n')
    if not os.path.exists(EVENTS_FILE):
        open(EVENTS_FILE, 'w', encoding='utf-8').close()


def load_users():
    users = {}
    with open(USERS_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split(';')
            if len(parts) >= 3:
                username, password, role = parts[0], parts[1], parts[2]
                users[username] = {'password': password, 'role': role}
    return users


def save_user(username, password, role='user'):
    users = load_users()
    if username in users:
        return False, 'El usuario ya existe.'
    with open(USERS_FILE, 'a', encoding='utf-8') as f:
        f.write(f"{username};{password};{role}\n")
    return True, 'Usuario registrado.'


def authenticate(username, password):
    users = load_users()
    user = users.get(username)
    if user and user['password'] == password:
        return True, user['role']
    return False, None


# Eventos
def load_events():
    events = []
    with open(EVENTS_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split('|')
            if len(parts) >= 4:
                eid, name, date, location = parts[0], parts[1], parts[2], parts[3]
                events.append({'id': eid, 'name': name, 'date': date, 'location': location})
    return events


def save_event(name, date, location):
    events = load_events()
    next_id = 1
    if events:
        try:
            next_id = int(events[-1]['id']) + 1
        except Exception:
            next_id = len(events) + 1
    with open(EVENTS_FILE, 'a', encoding='utf-8') as f:
        f.write(f"{next_id}|{name}|{date}|{location}\n")
    return True


# Interfaz gráfica
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Eventos de Música')
        self.geometry('700x450')
        self.resizable(False, False)

        ensure_files_exist()

        self.current_user = None
        self.current_role = None

        container = tk.Frame(self)
        container.pack(fill='both', expand=True)

        self.frames = {}
        for F in (LoginPage, RegisterPage, HomePage):
            page_name = F.__name__
            frame = F(parent=container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky='nsew')

        self.show_frame('LoginPage')

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()

    def login(self, username, role):
        self.current_user = username
        self.current_role = role
        home = self.frames['HomePage']
        home.refresh()
        self.show_frame('HomePage')

    def logout(self):
        self.current_user = None
        self.current_role = None
        self.show_frame('LoginPage')


class LoginPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        tk.Label(self, text='Iniciar sesión', font=('Arial', 18)).pack(pady=10)

        form = tk.Frame(self)
        form.pack(pady=10)

        tk.Label(form, text='Usuario:').grid(row=0, column=0, sticky='e')
        self.entry_user = tk.Entry(form)
        self.entry_user.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form, text='Contraseña:').grid(row=1, column=0, sticky='e')
        self.entry_pass = tk.Entry(form, show='*')
        self.entry_pass.grid(row=1, column=1, padx=5, pady=5)

        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text='Entrar', width=12, command=self.do_login).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text='Registrar', width=12, command=lambda: controller.show_frame('RegisterPage')).grid(row=0, column=1, padx=5)

    def do_login(self):
        username = self.entry_user.get().strip()
        password = self.entry_pass.get().strip()
        if not username or not password:
            messagebox.showwarning('Atención', 'Ingrese usuario y contraseña.')
            return
        ok, role = authenticate(username, password)
        if ok:
            self.entry_pass.delete(0, 'end')
            self.entry_user.delete(0, 'end')
            self.controller.login(username, role)
        else:
            messagebox.showerror('Error', 'Usuario o contraseña incorrectos.')


class RegisterPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        tk.Label(self, text='Registrar usuario', font=('Arial', 18)).pack(pady=10)

        form = tk.Frame(self)
        form.pack(pady=10)

        tk.Label(form, text='Usuario:').grid(row=0, column=0, sticky='e')
        self.entry_user = tk.Entry(form)
        self.entry_user.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form, text='Contraseña:').grid(row=1, column=0, sticky='e')
        self.entry_pass = tk.Entry(form, show='*')
        self.entry_pass.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(form, text='Rol:').grid(row=2, column=0, sticky='e')
        self.role_var = tk.StringVar(value='user')
        tk.Radiobutton(form, text='Usuario', variable=self.role_var, value='user').grid(row=2, column=1, sticky='w')
        tk.Radiobutton(form, text='Administrador', variable=self.role_var, value='admin').grid(row=2, column=1, sticky='e')

        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text='Registrar', width=12, command=self.do_register).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text='Volver', width=12, command=lambda: controller.show_frame('LoginPage')).grid(row=0, column=1, padx=5)

    def do_register(self):
        username = self.entry_user.get().strip()
        password = self.entry_pass.get().strip()
        role = self.role_var.get()
        if not username or not password:
            messagebox.showwarning('Atención', 'Ingrese usuario y contraseña.')
            return
        ok, msg = save_user(username, password, role)
        if ok:
            messagebox.showinfo('Listo', msg)
            self.entry_user.delete(0, 'end')
            self.entry_pass.delete(0, 'end')
            self.controller.show_frame('LoginPage')
        else:
            messagebox.showerror('Error', msg)


class HomePage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        top = tk.Frame(self)
        top.pack(fill='x', pady=5)

        self.label_user = tk.Label(top, text='')
        self.label_user.pack(side='left', padx=10)

        tk.Button(top, text='Cerrar sesión', command=self.controller.logout).pack(side='right', padx=10)

        self.main = tk.Frame(self)
        self.main.pack(fill='both', expand=True)

        # Area para crear eventos (visible solo para admin)
        self.admin_frame = tk.LabelFrame(self.main, text='Crear evento')
        tk.Label(self.admin_frame, text='Nombre:').grid(row=0, column=0, sticky='e')
        self.e_name = tk.Entry(self.admin_frame, width=30)
        self.e_name.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(self.admin_frame, text='Fecha:').grid(row=1, column=0, sticky='e')
        self.e_date = tk.Entry(self.admin_frame, width=30)
        self.e_date.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(self.admin_frame, text='Lugar:').grid(row=2, column=0, sticky='e')
        self.e_loc = tk.Entry(self.admin_frame, width=30)
        self.e_loc.grid(row=2, column=1, padx=5, pady=5)

        tk.Button(self.admin_frame, text='Crear evento', command=self.create_event).grid(row=3, column=0, columnspan=2, pady=8)

        # Area para listar eventos
        list_frame = tk.LabelFrame(self.main, text='Eventos disponibles')
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)

        columns = ('id', 'name', 'date', 'location')
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings')
        self.tree.heading('id', text='ID')
        self.tree.heading('name', text='Nombre')
        self.tree.heading('date', text='Fecha')
        self.tree.heading('location', text='Lugar')
        self.tree.column('id', width=40, anchor='center')
        self.tree.column('name', width=220)
        self.tree.column('date', width=120)
        self.tree.column('location', width=180)
        self.tree.pack(fill='both', expand=True)

        # layout admin frame and list
        self.admin_frame.pack_forget()
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)

    def refresh(self):
        user = self.controller.current_user
        role = self.controller.current_role
        self.label_user.config(text=f'Usuario: {user} ({role})')
        # mostrar u ocultar area admin
        if role == 'admin':
            self.admin_frame.pack(fill='x', padx=10, pady=5)
        else:
            self.admin_frame.pack_forget()
        # cargar eventos
        for i in self.tree.get_children():
            self.tree.delete(i)
        events = load_events()
        for ev in events:
            self.tree.insert('', 'end', values=(ev['id'], ev['name'], ev['date'], ev['location']))

    def create_event(self):
        name = self.e_name.get().strip()
        date = self.e_date.get().strip()
        loc = self.e_loc.get().strip()
        if not name or not date or not loc:
            messagebox.showwarning('Atención', 'Complete todos los campos del evento.')
            return
        save_event(name, date, loc)
        messagebox.showinfo('Listo', 'Evento creado correctamente.')
        self.e_name.delete(0, 'end')
        self.e_date.delete(0, 'end')
        self.e_loc.delete(0, 'end')
        self.refresh()


if __name__ == '__main__':
    app = App()
    app.mainloop()
