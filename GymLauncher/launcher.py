import platform
import subprocess
import psutil
import socket 

def detect_system():
    if platform.system() == "Windows":
        return "W"
    elif platform.system() == "Darwin":
        return "M"
    else:
        raise RuntimeError("Unsupported operating system.")


def start_backend(path):

    system = detect_system()
    if( system == "W"):
        backend_init = subprocess.Popen(
            ["mvnw.cmd", "spring-boot:run"],
            cwd=path,
        )
    elif(system == "M"):
        backend_init = subprocess.Popen(
            ["./mvnw", "spring-boot:run"],
            cwd=path,
        )
    return backend_init

def start_frontend(path):
    system = detect_system()
    if(system == "W"):
            frontend_init = subprocess.Popen(
            ["npm.cmd", "start"],
            cwd=path,
        )
    elif(system == "M"):
        frontend_init = subprocess.Popen(
            ["npm", "start"],
            cwd=path,
        )
    return frontend_init

def is_running(process):
    if process.poll() is None:
        return True
    return False

def stop_process(process):
    if not is_running(process):
        return True

    try:
        process.terminate()
        try:
            process.wait(timeout=8)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)
        return not is_running(process)
    except Exception as e:
        print(f"Error stopping process: {e}")
        return False
    
def stop_all_process(process):
    try:
        parent = psutil.Process(process.pid)
    except psutil.NoSuchProcess:
        print("No existe el padre")
        return not is_running(process)
    
    children = parent.children(recursive=True)

    for child in children:
        try:
            child.terminate()
        except psutil.NoSuchProcess:
            pass
        except psutil.AccessDenied:
            print(f"este hijo no se pudo terminar {child}")
            continue
        
    terminados ,vivos = psutil.wait_procs(children, timeout=5)
    
    for child in vivos:
        try:
            child.kill()
        except psutil.NoSuchProcess:
            pass
        except psutil.AccessDenied:
            print(f"No se pudo detener el proceso {child.pid}")

    terminados ,vivos = psutil.wait_procs(vivos, timeout=5)    
    parent_stopped = stop_process(process)
    return parent_stopped and not vivos

def is_port_open(port):
    try:
        with socket.socket() as sock:
            sock.settimeout(0.5)
            result = sock.connect_ex(("127.0.0.1",port))
            return result == 0
        
    except OSError as e:
        print(f"Error checking port {port}: {e}")
        return False
    


