from pathlib import Path
import sys
import os

import file_helper
import tasks_file

files = file_helper.file_helper(sys.argv[0])

files.create_folders()

tasks = tasks_file.tasks_file.initialize_native(files, Path("C:\\Users\\green\\source\\repos\\QuintessentialOM\\Quintessential\\TestEnvironment"))
print(str(tasks[0]))