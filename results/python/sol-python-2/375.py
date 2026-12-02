from concurrent.futures import ProcessPoolExecutor

from runtime import HttpError


def handle(args, request, response):
    copies = {}
    for name in ("a", "b"):
        if name not in args:
            raise HttpError(400, f"Missing required argument: {name}")
        values = args[name]
        if not isinstance(values, list) or any(type(value) is not int for value in values):
            raise HttpError(400, f"{name} must be a list of integers")
        copies[name] = values.copy()

    with ProcessPoolExecutor(max_workers=2) as executor:
        a_future = executor.submit(sum, copies["a"])
        b_future = executor.submit(sum, copies["b"])
        a_sum = a_future.result()
        b_sum = b_future.result()

    return {"a": a_sum, "b": b_sum, "total": a_sum + b_sum}
