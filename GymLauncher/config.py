from pathlib import Path
import platform

try:
    ROOT_BACK = Path.home() / "IdeaProjects" / "GymAplication"
    ROOT_FRONT = Path.home() / "IdeaProjects" / "gym-frontend"
except Exception as e:
    print("Error path was not found")

if platform.system() == "Windows":
    ROOT_BACK = Path(r"C:\Users\Carmen Rojas\IdeaProjects\GymAplication")
    ROOT_FRONT = Path(r"C:\Users\Carmen Rojas\IdeaProjects\gym-frontend")
elif platform.system() == "Darwin":
    ROOT_BACK = Path('/Users/eliasvelazquez/IdeaProjects/GymAplication')
    ROOT_FRONT = Path('/Users/eliasvelazquez/IdeaProjects/gym-frontend')
else:
    raise RuntimeError("Unsupported operating system.")



