import subprocess
from pathlib import Path

def execute_command(command,path):
    result = subprocess.run(
            command,
            cwd=path,
            capture_output=True,
            text=True,
            timeout=120
        )
    return result

def path_exists(path):
    return Path(path).is_dir()

def validate_repository(path,nombre):
    if not path_exists(path):
        print(f"{nombre} path does not exist: {path}")
        return False
    try:
        status_result = execute_command(["git", "status"],path)
        
        if status_result.returncode == 0:
            print(f"{nombre} repository is valid.")
            print(status_result.stdout)
        else:
            print(f"{nombre} repository is not valid. Git status returned an error.")
            print(status_result.stderr)
            return False
        
        return True
    except FileNotFoundError as e:
        print(f"File or directory not found: {e}")
        return False
    except Exception as f:
        print(f"Error checking Git status: {f}")
        return False

def update_repository(path,nombre):
    if not path_exists(path):
        print(f"{nombre} path does not exist: {path}")
        return False
    try:
        pull_result = execute_command(["git","pull","--ff-only"],path)
        
        if(pull_result.returncode == 0):
            print(f"{nombre} pull completed")
            print(pull_result.stdout)
        else:
            print(f"{nombre} pull not completed. Git status returned an error.")
            print(pull_result.stderr)
            return False
        
        return True
    except FileNotFoundError as e:
            print(f"File or directory not found: {e}")
            return False
    except Exception as f:
        print(f"Error checking Git status: {f}")
        return False