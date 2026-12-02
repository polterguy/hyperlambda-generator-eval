from concurrent.futures import ThreadPoolExecutor

from runtime import path


def handle(args, request, response):
    jobs = [
        ("/modules/fine-tune-hyperlambda/generator-eval/workdir/part-1.txt", "one"),
        ("/modules/fine-tune-hyperlambda/generator-eval/workdir/part-2.txt", "two"),
        ("/modules/fine-tune-hyperlambda/generator-eval/workdir/part-3.txt", "three"),
    ]

    def write_file(job):
        virtual_path, content = job
        with open(path(virtual_path), "w", encoding="utf-8") as f:
            f.write(content)

    with ThreadPoolExecutor(max_workers=3) as executor:
        list(executor.map(write_file, jobs))

    contents = []
    for virtual_path, _ in jobs:
        with open(path(virtual_path), "r", encoding="utf-8") as f:
            contents.append(f.read())

    return ",".join(contents)
