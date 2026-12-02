import os
from runtime import path, virtual

def handle(args, request, response):
    folder = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"
    real_folder = path(folder)
    files = []
    for entry in os.listdir(real_folder):
        real_entry = os.path.join(real_folder, entry)
        if os.path.isfile(real_entry):
            files.append(virtual(real_entry))
    files.sort()
    return files
