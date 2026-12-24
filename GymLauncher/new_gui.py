import customtkinter as ctk
from tkinter import messagebox
import config
import launcher
import webbrowser
import threading
import updater
import time

process_backend = None
process_frontend = None

is_updating = False
is_stopping = False
close_requested = False

startup_time = None
check_task_id = None

COLOR_BACKGROUND = "#191828"
COLOR_CARD = "#272538"
COLOR_PRIMARY = "#A335D5"
COLOR_HOVER = "#862AB0"
COLOR_TEXT = "#FFFFFF"
COLOR_SECONDARY = "#C084FC"
COLOR_SUCCESS = "#4ADE80"
COLOR_ERROR = "#F87171"
COLOR_WARNING = "#FBBF24"

def check_servers():
    global check_task_id
    check_task_id = None
    if process_backend is None or process_frontend is None:
        return

    backend_running = launcher.is_running(process_backend)
    frontend_running = launcher.is_running(process_frontend)

    backend_ready = launcher.is_port_open(8080)
    frontend_ready = launcher.is_port_open(3000)

    update_server_status(
        backend_status_label,
        backend_ready,
        backend_running
        )
    
    update_server_status(
        frontend_status_label,
        frontend_ready,
        frontend_running
    )

    if not backend_running or not frontend_running:
        status_label.configure(
            text="Error al iniciar los servidores",
            text_color=COLOR_ERROR
        )
        boton_open.configure(state="disabled")
        return

    
    elapsed_time = time.monotonic() - startup_time
    
    if backend_ready and frontend_ready:
        status_label.configure(
            text="Aplicacion lista",
            text_color=COLOR_SUCCESS
        )
        boton_open.configure(state="normal")
    elif elapsed_time >= 60:
        status_label.configure(
            text="Tiempo de arranque agotado",
            text_color=COLOR_ERROR
        )
    else:
        check_task_id = window.after(1000,check_servers)

    
    
def open_application():
    if process_frontend is not None:
        webbrowser.open("http://localhost:3000/")

def start_application():
    global process_backend, process_frontend, startup_time

    if launcher.is_port_open(8080) or launcher.is_port_open(3000):
        messagebox.showerror(
            "Puertos ocupados",
            "El puerto 8080 o 3000 está siendo utilizado."
        )
        return
        
    startup_time = time.monotonic()
    try:
        process_backend = launcher.start_backend(config.ROOT_BACK)
        process_frontend = launcher.start_frontend(config.ROOT_FRONT)
        status_label.configure(
            text="Iniciando aplicacion",
            text_color="orange"
        )
        print("Backend:", launcher.is_running(process_backend))
        print("Frontend:", launcher.is_running(process_frontend))
        boton_init.configure(state="disabled")
        boton_stop.configure(state="normal")
        boton_update.configure(state="disabled")
        boton_open.configure(state="disabled")
    except Exception as e:
        print(f"Error al iniciar: {e}")

        status_label.configure(
            text="Error al iniciar la aplicación",
            text_color=COLOR_ERROR
        )

        boton_open.configure(state="disabled")

        if process_backend is not None or process_frontend is not None:
            boton_init.configure(state="disabled")
            boton_update.configure(state="disabled")
            boton_stop.configure(state="normal")

        else:
            boton_init.configure(state="normal")
            boton_update.configure(state="normal")
            boton_stop.configure(state="disabled")

        return

    check_servers()

def update_application():
    print("Iniciando tarea...")

    backend_flag = False
    frontend_flag = False
    try:
        if updater.validate_repository(config.ROOT_BACK, "Backend"):
            backend_flag = updater.update_repository(config.ROOT_BACK, "Backend")

        if updater.validate_repository(config.ROOT_FRONT, "Frontend"):
            frontend_flag = updater.update_repository(config.ROOT_FRONT, "Frontend")
    except Exception as e:
        print(f"Error durante la actualización: {e}")
    finally:
        success = backend_flag and frontend_flag
        window.after(0, update_finished, success)
        #window.after(1000, check_servers)

def stop_application():
    backend_stopped = False
    frontend_stopped = False

    try:
        if process_backend is not None:
            backend_stopped = launcher.stop_all_process(
                process_backend
            )
        else:
            backend_stopped = True

    except Exception as e:
        print(f"Error al detener backend: {e}")

    try:
        if process_frontend is not None:
            frontend_stopped = launcher.stop_all_process(
                process_frontend
            )
        else:
            frontend_stopped = True

    except Exception as e:
        print(f"Error al detener frontend: {e}")

    window.after(
        0,
        stop_finished,
        backend_stopped,
        frontend_stopped
    )

def start_stop():
    global is_stopping, check_task_id

    if is_stopping or is_updating:
        return

    if check_task_id is not None:
        window.after_cancel(check_task_id)
        check_task_id = None

    boton_stop.configure(state="disabled")
    boton_init.configure(state="disabled")
    boton_update.configure(state="disabled")
    boton_open.configure(state="disabled")

    status_label.configure(
        text="Deteniendo aplicación...",
        text_color="orange"
    )

    is_stopping = True

    hilo = threading.Thread(target=stop_application)
    hilo.start()   

def stop_finished(backend_stopped, frontend_stopped):
    global process_backend, process_frontend
    global is_stopping, close_requested

    if backend_stopped:
        process_backend = None

    if frontend_stopped:
        process_frontend = None

    is_stopping = False

    if backend_stopped and frontend_stopped:
        print("Los dos procesos se detuvieron")

        status_label.configure(
            text="Aplicación detenida",
            text_color=COLOR_ERROR
        )

        backend_status_label.configure(
            text="● Detenido",
            text_color=COLOR_ERROR
        )

        frontend_status_label.configure(
            text="● Detenido",
            text_color=COLOR_ERROR
        )

        boton_init.configure(state="normal")
        boton_update.configure(state="normal")
        boton_stop.configure(state="disabled")
        boton_open.configure(state="disabled")

        if close_requested:
            close_requested = False
            window.destroy()

    else:
        print("Error al detener los procesos")
        print("Backend detenido:", backend_stopped)
        print("Frontend detenido:", frontend_stopped)

        status_label.configure(
            text="Error al detener la aplicación",
            text_color="orange"
        )

        boton_init.configure(state="disabled")
        boton_update.configure(state="disabled")
        boton_stop.configure(state="normal")
        boton_open.configure(state="disabled")

        if close_requested:
            close_requested = False

            messagebox.showerror(
                "Error",
                "No se pudieron detener todos los procesos."
            )

def start_update():
    global is_updating
    boton_update.configure(state="disabled")
    boton_init.configure(state="disabled")

    status_label.configure(
        text="Actualizando...",
        text_color="orange"
    )
    is_updating = True
    hilo = threading.Thread(target=update_application)
    hilo.start()
    

def update_finished(success):
    global is_updating
    boton_update.configure(state="normal")
    boton_init.configure(state="normal")
    if (success):
        status_label.configure(
            text="Actualización terminada",
            text_color=COLOR_SUCCESS
        )
    else:
        status_label.configure(
            text="Hubo un error en la actualizacion",
            text_color="orange"
        )
    is_updating = False

def on_close():
    global close_requested

    if is_updating:
        messagebox.showwarning(
            "Actualización en curso",
            "Espera a que termine la actualización."
        )
        return

    if is_stopping:
        messagebox.showwarning(
            "Detención en curso",
            "Espera a que termine la detención."
        )
        return

    respuesta = messagebox.askyesno(
        "Cerrar aplicación",
        "¿Estás seguro de que deseas salir?"
    )

    if not respuesta:
        return

    if process_backend is None and process_frontend is None:
        window.destroy()
        return

    close_requested = True
    start_stop()

def update_server_status(label, ready, running):

    if ready:
        label.configure(
            text="● Conectado",
            text_color=COLOR_SUCCESS
        )

    elif running:
        label.configure(
            text="● Iniciando...",
            text_color=COLOR_WARNING
        )

    else:
        label.configure(
            text="● Detenido",
            text_color=COLOR_ERROR
        )    


ctk.set_appearance_mode("dark")

window = ctk.CTk()
window.geometry("500x700")
window.title("Lady Gym Launcher")
window.configure(fg_color=COLOR_BACKGROUND)
window.resizable(False, False)

# Título
title_label = ctk.CTkLabel(
    window,
    text="Lady Gym & CareSpa",
    font=("Arial", 30, "bold"),
    text_color=COLOR_SECONDARY
)
title_label.pack(pady=(35, 10))

subtitle_label = ctk.CTkLabel(
    window,
    text="Administrador del sistema",
    font=("Arial", 12,"bold"),
    text_color=COLOR_TEXT
)
subtitle_label.pack(pady=5)

# Contenedor de servidores
servers_frame = ctk.CTkFrame(
    window,
    fg_color="transparent"
)

servers_frame.pack(pady=15)

#Tarjeta de backendf
backend_frame = ctk.CTkFrame(
    servers_frame,
    width=210,
    height=135,
    fg_color=COLOR_CARD,
    corner_radius=16,
    border_width=1,
    border_color="#49405F"
)

backend_frame.grid(row=0, column=0, padx=8)

backend_frame.grid_propagate(False)

#etiquetas de backend
backend_title = ctk.CTkLabel(
    backend_frame,
    text="Backend",
    font=("Arial", 18, "bold"),
    text_color=COLOR_TEXT
)

backend_title.pack(pady=(15, 5))

backend_status_label = ctk.CTkLabel(
    backend_frame,
    text="Detenido",
    font=("Arial", 14),
    text_color=COLOR_ERROR
)

backend_status_label.pack(pady=5)

backend_port = ctk.CTkLabel(
    backend_frame,
    text="Puerto 8080",
    font=("Arial", 12),
    text_color=COLOR_SECONDARY
)

backend_port.pack()

#Tarjeta de frontend 
frontend_frame = ctk.CTkFrame(
    servers_frame,
    width=210,
    height=120,
    fg_color=COLOR_CARD,
    corner_radius=16,
    border_width=1,
    border_color="#49404F"
)

frontend_frame.grid(row=0, column=1, padx=8)

frontend_frame.grid_propagate(False)

#Etiquetas del frontend
frontend_title = ctk.CTkLabel(
    frontend_frame,
    text="Frontend",
    font=("Arial", 18, "bold"),
    text_color=COLOR_TEXT
)

frontend_title.pack(pady=(15, 5))

frontend_status_label = ctk.CTkLabel(
    frontend_frame,
    text="Detenido",
    font=("Arial", 14),
    text_color=COLOR_ERROR
)

frontend_status_label.pack(pady=5)

frontend_port = ctk.CTkLabel(
    frontend_frame,
    text="Puerto 3000",
    font=("Arial", 12),
    text_color=COLOR_SECONDARY
)

frontend_port.pack()

# Estado de la aplicación
status_label = ctk.CTkLabel(
    window,
    text="Aplicación detenida",
    text_color=COLOR_ERROR,
    font=("Arial", 16, "bold")
)
status_label.pack(pady=(15,20))

# Contenedor de acciones
actions_frame = ctk.CTkFrame(
    window,
    fg_color=COLOR_CARD,
    corner_radius=18,
    border_width=1,
    border_color="#49405F"
)

actions_frame.pack(
    pady=20,
    padx=35,
    fill="x"
)



# Botón iniciar
boton_init = ctk.CTkButton(
    actions_frame,
    text="Iniciar aplicación",
    command=start_application,
    state="normal",
    width=320,
    height=45,
    corner_radius=12,
    fg_color=COLOR_PRIMARY,
    text_color=COLOR_TEXT,
    hover_color=COLOR_HOVER,
    font=("Arial", 16, "bold")
)
boton_init.pack(pady=(20, 10))

# Botón actualizar
boton_update = ctk.CTkButton(
    actions_frame,
    text="Actualizar aplicación",
    command=start_update,
    state="normal",
    width=320,
    height=45,
    corner_radius=12,
    fg_color=COLOR_PRIMARY,
    text_color=COLOR_TEXT,
    hover_color=COLOR_HOVER,
    font=("Arial", 16, "bold")
)
boton_update.pack(pady=10)

# Botón detener
boton_stop = ctk.CTkButton(
    actions_frame,
    text="Detener aplicación",
    command=start_stop,
    state="disabled",
    width=320,
    height=45,
    corner_radius=12,
    fg_color="#622F44",
    text_color=COLOR_TEXT,
    hover_color="#803B58",
    font=("Arial", 16, "bold")
)
boton_stop.pack(pady=10)

# Botón abrir
boton_open = ctk.CTkButton(
    actions_frame,
    text="Abrir aplicación",
    command=open_application,
    state="disabled",
    width=320,
    height=45,
    corner_radius=12,
    fg_color=COLOR_CARD,
    text_color=COLOR_TEXT,
    hover_color=COLOR_HOVER,
    font=("Arial", 16, "bold")
)
boton_open.pack(pady=(10, 20))

# Pie de página
footer_frame = ctk.CTkFrame(
    window,
    fg_color="transparent"
)

footer_frame.pack(
    side="bottom",
    fill="x",
    pady=15
)

footer_label = ctk.CTkLabel(
    footer_frame,
    text="Lady Gym Software  |  Versión 1.0.0",
    font=("Arial", 12),
    text_color=COLOR_SECONDARY
)

footer_label.pack()


# Cierre seguro
window.protocol("WM_DELETE_WINDOW", on_close)

# Iniciar interfaz
window.mainloop()





