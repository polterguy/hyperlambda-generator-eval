from concurrent.futures import ThreadPoolExecutor

from runtime import HttpError


def handle(args, request, response):
    def validate_list(name):
        if name not in args:
            raise HttpError(400, f"Missing required argument: {name}")
        value = args[name]
        if not isinstance(value, list) or any(
            not isinstance(item, int) or isinstance(item, bool) for item in value
        ):
            raise HttpError(400, f"Argument {name} must be a list of integers")
        return value.copy()

    a_copy = validate_list("a")
    b_copy = validate_list("b")

    with ThreadPoolExecutor(max_workers=2) as executor:
        a_future = executor.submit(sum, a_copy)
        b_future = executor.submit(sum, b_copy)
        a_sum = a_future.result()
        b_sum = b_future.result()

    return {"a": a_sum, "b": b_sum, "total": a_sum + b_sum}
