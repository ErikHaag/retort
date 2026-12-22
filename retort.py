from pathlib import Path
import sys

import file_helper
import tasks_file
import prompt_utils
import zip_mod

class configuration:
    def __init__(self) -> None:
        self.root_modded_dir:Path | None = None
        self.zipped_mods:list[zip_mod.zip_mod] = []
        self.task_files:list[tasks_file.tasks_file] = []

    def read_file(self, p: Path) -> None:
        pass

    def write_file(self, p: Path) -> None:
        with p.open("w+") as f:
            if self.root_modded_dir is not None:
                f.write(str(self.root_modded_dir))
            f.write(",")
            f.write(str(len(self.task_files)))
            



def setup():
    global files
    global config
    files = file_helper.file_helper(sys.argv[0])
    files.create_folders()
    config = configuration()
    if files.config_file.exists():
        config.read_file(files.config_file)
    
    for zipped in files.zips.iterdir():
        try:
            zipped_wrapper = zip_mod.zip_mod()
            zipped_wrapper.bind_folder(files, zipped)
            config.zipped_mods.append(zipped_wrapper)
        except Exception as e:
            print(str(e))
    

def main():
    print("Initializing")
    setup()

    menu_id:str = "main"
    while True:
        match menu_id:
            case "main":
                match prompt_utils.prompt_options("What would you like to do?", ["exit"], include_back=False):
                    case "exit":
                        break
            case _:
                print("Unknown menu \"" + menu_id + "\"")
                menu_id = "main"
    print("goodbye")

if __name__ == "__main__":
    main()