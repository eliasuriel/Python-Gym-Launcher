import config
import updater
from pathlib import Path
import launcher





backend_exists = updater.path_exists(config.ROOT_BACK)
frontend_exists = updater.path_exists(config.ROOT_FRONT)




#if updater.validate_repository(config.ROOT_BACK, "Backend"):
    #updater.update_repository(config.ROOT_BACK, "Backend")

#if updater.validate_repository(config.ROOT_FRONT, "Frontend"):
    #updater.update_repository(config.ROOT_FRONT, "Frontend")


#process_backend = launcher.start_backend(config.ROOT_BACK)
#process_frontend = launcher.start_frontend(config.ROOT_FRONT)

#input("Press Enter to check processes...")

#print("Backend:", launcher.is_running(process_backend))
#print("Frontend:", launcher.is_running(process_frontend))

#input("Press Enter to stop processes...")

#launcher.stop_all_process(process_backend)
#launcher.stop_all_process(process_frontend)

#print("Backend:", launcher.is_running(process_backend))
#print("Frontend:", launcher.is_running(process_frontend))

print("Backend:", launcher.is_port_open(8080))
print("Frontend:", launcher.is_port_open(3000))