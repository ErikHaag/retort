import os
from pathlib import Path

class file_helper:
    def __init__(self, argv:str) -> None:
        self.app_dir = Path(argv).parent
        self.mod_info = self.app_dir / "info"
        self.zips = self.app_dir / "zipped"
        self.temp = self.app_dir / "temp"
        self.tasks = self.app_dir / "tasks"
        self.outputs = self.app_dir / "output"
        self.config_file = self.app_dir / "configuration.txt"

    def create_folders(self) -> None:
        self.mod_info.mkdir(exist_ok=True)
        self.zips.mkdir(exist_ok=True)
        self.temp.mkdir(exist_ok=True)
        self.tasks.mkdir(exist_ok=True)
        self.outputs.mkdir(exist_ok=True)