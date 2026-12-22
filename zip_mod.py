import json
from pathlib import Path
import zipfile

import file_helper
import jsonc_converter

class zip_mod:
    def __init__(self) -> None:
        self.mod_id:str = ""
        self.compressed_name:str = ""
        self.required_dependencies:list[str] = []

    def bind_folder(self, files:file_helper.file_helper, p:Path) -> None:
        self.compressed_name = p.stem
        if not zipfile.is_zipfile(p):
            raise Exception("Invalid zip folder")
        is_jsonc = False
        with zipfile.ZipFile(p) as z:
            try:
                j = Path(z.extract("modMeta.jsonc", files.temp))
                is_jsonc = True
            except FileNotFoundError:
                j = Path(z.extract("modMeta.json", files.temp))
        if is_jsonc:
            j = jsonc_converter.remove_comments(j)
        with open(j) as f:
            data = json.load(f)
        j.unlink()
        self.mod_id = data["mod_id"]
        self.required_dependencies = list(data["dependencies"].keys())
