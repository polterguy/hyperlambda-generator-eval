from concurrent.futures import ProcessPoolExecutor

from runtime import HttpError


def handle(args, request, response):
    inputs = {}
    for name in ("a", "b"):
        values = args.get(name)
        if not isinstance(values, list) or any(type(value) is not int for value in values):
            raise HttpError(400, f"{name} must be a list of integers")
        inputs[name] = values.copy()

    with ProcessPoolExecutor(max_workers=2) as executor:
        future_a = executor.submit(sum, inputs["a"])
        future_b = executor.submit(sum, inputs["b"])
        a = future_a.result()
        b = future_b.result()

    return {"a": a, "b": b, "total": a + b}
