import json
import os
from pathlib import Path

import file_helper
import jsonc_converter


class tasks_file:
    default_dev_merge = "DevLightning"

    def __init__(self):
        self.original_location:Path|None = None
        self.mod_built = ""
        self.folder_name = ""
        self.dev_merge_name:str = ""
        self.objects:list[Path] = []
        self.required_dependencies:list[str] = []
        self.optional_dependencies:list[str] = []
        self.optional_active_dependencies:list[int] = []

    @staticmethod
    def initialize_native(files: file_helper.file_helper, test_env_path:Path) -> list[tasks_file]:
        if not test_env_path.is_dir():
            raise Exception()
        output:dict[str, tasks_file] = dict()
        with open(test_env_path / "tasks.txt", mode="r", newline="") as t:
            mode = "none"
            for line in t:
                line = line.rstrip()
                # lines end with a line feed by default
                if len(line) >= 2 and line[0].isupper() and line[-1] == ":":
                    mode = line[0:-1]
                    continue

                match mode:
                    case "Tasks":
                        if line.startswith("*"):
                            cmd = command()
                            cmd.from_line(line[1:])
                            match cmd.instr:
                                case "newMod":
                                    tf = tasks_file()
                                    tf.folder_name = cmd.arguments["name"].strip("\"")
                                    output[tf.folder_name] = tf
                                case "copy":
                                    copied_file = Path(cmd.arguments["from"].strip("\""))
                                    output[cmd.arguments["toMod"].strip("\"")].examine_and_add(files, copied_file)
                                case _:
                                    pass
                        else:
                            mode = "none"
                    case "DevMods":
                        if len(line) >= 2:
                            dep = line[1:].lstrip()
                            if line.startswith("#"):
                                for m in output.values():
                                    m.optional_dependencies.append(dep)
                            elif line.startswith("*"):
                                for m in output.values():
                                    m.optional_active_dependencies.append(len(m.optional_dependencies))
                                    m.optional_dependencies.append(dep)
                        else:
                            mode = "none"
                    case _:
                        pass
        return [v for v in output.values()]

    def __str__(self) -> str:
        return f'''id: {self.mod_built}
devMerge name: {self.dev_merge_name if len(self.dev_merge_name) > 0 else tasks_file.default_dev_merge}
folder location: {self.folder_name}
assets: {(os.pathsep + " ").join([str(p) for p in self.objects]) }
dependencies: {", ".join(["!" + r for r in self.required_dependencies] \
                         + ["*" + self.optional_dependencies[i] for i in range(len(self.optional_dependencies)) if i in self.optional_active_dependencies] \
                         + [self.optional_dependencies[i] for i in range(len(self.optional_dependencies)) if i not in self.optional_active_dependencies])}'''

    def to_file_contents(self) -> str:
        output = "Tasks:\n"
        cmdA = command()
        cmdA.instr = "strings"
        cmdA.flags.add("onlyOnUpdate")
        output += str(cmdA)
        return output

    def examine_and_add(self, files:file_helper.file_helper, copied_file:Path):
        self.objects.append(copied_file)
        if copied_file.is_file() and copied_file.stem == "modMeta":
            if copied_file.suffix in (".json", ".jsonc"):
                cloned = copied_file.copy(files.temp / (self.folder_name + "_modMeta" + copied_file.suffix))
                try:
                    new_cloned = jsonc_converter.remove_comments(cloned)
                    cloned.unlink()
                    cloned = new_cloned
                except:
                    pass
                with cloned.open() as fs:
                    data:dict[str,str|dict[str,str]] = json.load(fs)
                self.mod_built = data["mod_id"]
                self.required_dependencies = [*data["dependencies"].keys()] # type: ignore
                cloned.unlink()

class command:
    def __init__(self) -> None:
        self.instr = ""
        self.arguments:dict[str, str] = dict()
        self.flags:set[str] = set()

    def __str__(self) -> str:
        flags = list(self.flags)
        arg_keys = list(self.arguments.keys())
        flags.sort()
        arg_keys.sort()
        return "* " + self.instr + "".join([" --" + f for f in flags]) + "".join([" -" + k + " " + self.arguments[k] for k in arg_keys])
    
    def from_line(self, line):
        self.arguments.clear()
        self.flags.clear()
        items = line.split(" ")
        i = 0
        while i < len(items):
            if items[i].startswith("\"") and not items[i].endswith("\""):
                items[i] += " " + items.pop(i + 1)
                continue
            i += 1
        items = [i for i in items if i != ""]
        self.instr = items.pop(0)
        i = 0
        while i < len(items):
            if items[i].startswith("---"):
                pass
            elif items[i].startswith("--"):
                self.flags.add(items[i][2:])
            elif items[i].startswith("-"):
                self.arguments[items[i][1:]] = items[i+1]
                i += 1
            i += 1