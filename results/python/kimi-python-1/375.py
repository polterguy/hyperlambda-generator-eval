from concurrent.futures import ThreadPoolExecutor

from runtime import HttpError


def _sum_branch(values):
    # The branch only ever touches its own private copy of the list.
    total = 0
    for value in values:
        total += value
    return total


def _get_int_list(args, name):
    if name not in args:
        raise HttpError(400, f"missing mandatory argument '{name}'")
    value = args[name]
    if not isinstance(value, list) or not all(
        isinstance(item, int) and not isinstance(item, bool) for item in value
    ):
        raise HttpError(400, f"argument '{name}' must be a list of integers")
    return value


def handle(args, request, response):
    a = _get_int_list(args, "a")
    b = _get_int_list(args, "b")

    # Each branch receives its own copy before the branches start.
    branch_a_input = list(a)
    branch_b_input = list(b)

    with ThreadPoolExecutor(max_workers=2) as executor:
        future_a = executor.submit(_sum_branch, branch_a_input)
        future_b = executor.submit(_sum_branch, branch_b_input)
        # Wait for both branches to finish.
        sum_a = future_a.result()
        sum_b = future_b.result()

    return {"a": sum_a, "b": sum_b, "total": sum_a + sum_b}
