from runtime import HttpError, path, virtual, db_path, log

def handle(args, request, response):
    import shutil

    source = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/notes.txt")
    destination = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/notes-copy.txt")

    try:
        shutil.copyfile(source, destination)
        with open(destination, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        raise HttpError(404, "The source file was not found.")
