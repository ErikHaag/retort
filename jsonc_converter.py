from pathlib import Path
from typing import Literal


def remove_comments(file:Path) -> Path:
    if file.suffix != ".jsonc":
        # only works with jsonc files
        raise ValueError("File must have a suffix of \".jsonc\", got \"" + file.suffix + "\"")
    out_file = file.with_suffix(".json")
    with file.open(mode="r") as f:
        with out_file.open("w") as o:
            state:Literal["normal", "string", "escaped", "enter_comment", "normal_comment", "block_comment", "exiting_block_comment"]
            state = "normal"
            deny_write = False
            c = f.read(1)
            while len(c) == 1:
                match c:
                    case "\n":
                        if state == "normal_comment":
                            state = "normal"
                        elif state == "exiting_block_comment": 
                            state = "block_comment"
                    case "\"":
                        if state in ["normal", "escaped"]:
                            state = "string"
                        elif state == "string":
                            state = "normal"
                        elif state == "exiting_block_comment": 
                            state = "block_comment"
                    case "*":
                        if state == "enter_comment":
                            state = "block_comment"
                        elif state == "block_comment":
                            state = "exiting_block_comment"
                    case "/":
                        if state == "normal":
                            state = "enter_comment"
                        elif state == "escaped":
                            state = "string"
                        elif state == "enter_comment":
                            state = "normal_comment"
                        elif state == "exiting_block_comment":
                            state = "normal"
                            deny_write = True
                    case "\\":
                        if state == "string":
                            state = "escaped"
                        elif state == "escaped":
                            state = "normal"
                        elif state == "exiting_block_comment": 
                            state = "block_comment"
                    case _:
                        if state == "enter_comment":
                            o.write("/")
                            state = "normal"
                        if state == "exiting_block_comment": 
                            state = "block_comment"
                if not deny_write and state in ["normal", "string", "escaped"]:
                    o.write(c)
                deny_write = False
                c = f.read(1)
    file.unlink()
    return out_file