import copy
from concurrent.futures import ThreadPoolExecutor

from runtime import HttpError


def _validate_list(name, value):
    if not isinstance(value, list):
        raise HttpError(400, f'argument "{name}" must be a list of integers')
    for item in value:
        if isinstance(item, bool) or not isinstance(item, int):
            raise HttpError(400, f'argument "{name}" must be a list of integers')
    return value


def _sum_branch(data):
    # A branch sees only its own copy of the data, nothing outside itself.
    return sum(data)


def handle(args, request, response):
    if not isinstance(args, dict):
        raise HttpError(400, "request body must be a JSON object")
    if "a" not in args:
        raise HttpError(400, 'missing mandatory argument "a"')
    if "b" not in args:
        raise HttpError(400, 'missing mandatory argument "b"')

    list_a = _validate_list("a", args["a"])
    list_b = _validate_list("b", args["b"])

    # Each branch gets its own copy of its list, made before the branches start.
    copy_a = copy.deepcopy(list_a)
    copy_b = copy.deepcopy(list_b)

    # Run the two branches in parallel and wait for both to finish.
    with ThreadPoolExecutor(max_workers=2) as executor:
        future_a = executor.submit(_sum_branch, copy_a)
        future_b = executor.submit(_sum_branch, copy_b)
        sum_a = future_a.result()
        sum_b = future_b.result()

    return {
        "a": sum_a,
        "b": sum_b,
        "total": sum_a + sum_b,
    }
