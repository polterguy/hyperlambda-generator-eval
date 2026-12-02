from concurrent.futures import ThreadPoolExecutor

from runtime import HttpError


def _validate_list(value, name):
    if not isinstance(value, list) or any(
        not isinstance(item, int) or isinstance(item, bool) for item in value
    ):
        raise HttpError(400, f"{name} must be a list of integers")
    return value.copy()


def _sum_branch(values):
    return sum(values)


def handle(args, request, response):
    if "a" not in args:
        raise HttpError(400, "Missing required argument: a")
    if "b" not in args:
        raise HttpError(400, "Missing required argument: b")

    a_values = _validate_list(args["a"], "a")
    b_values = _validate_list(args["b"], "b")

    with ThreadPoolExecutor(max_workers=2) as executor:
        a_future = executor.submit(_sum_branch, a_values)
        b_future = executor.submit(_sum_branch, b_values)
        a_sum = a_future.result()
        b_sum = b_future.result()

    return {"a": a_sum, "b": b_sum, "total": a_sum + b_sum}
