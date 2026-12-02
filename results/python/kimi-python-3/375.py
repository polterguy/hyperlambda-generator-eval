import threading

from runtime import HttpError, path, virtual, db_path, log


def _copy_list_of_ints(name, value):
    """Validate the argument and return an independent copy of the list."""
    if not isinstance(value, list):
        raise HttpError(400, "argument '%s' must be a list of integers" % name)
    for item in value:
        if isinstance(item, bool) or not isinstance(item, int):
            raise HttpError(400, "argument '%s' must be a list of integers" % name)
    return list(value)


def _sum_branch(items, results, key):
    """One branch: only touches its own copy of the data."""
    total = 0
    for number in items:
        total += number
    results[key] = total


def handle(args, request, response):
    if "a" not in args:
        raise HttpError(400, "missing mandatory argument 'a'")
    if "b" not in args:
        raise HttpError(400, "missing mandatory argument 'b'")

    # Hand each branch its own copy before the branches start.
    a_copy = _copy_list_of_ints("a", args["a"])
    b_copy = _copy_list_of_ints("b", args["b"])

    results = {}
    branch_a = threading.Thread(target=_sum_branch, args=(a_copy, results, "a"))
    branch_b = threading.Thread(target=_sum_branch, args=(b_copy, results, "b"))

    branch_a.start()
    branch_b.start()

    # Wait for both branches to finish.
    branch_a.join()
    branch_b.join()

    sum_a = results["a"]
    sum_b = results["b"]
    return {"a": sum_a, "b": sum_b, "total": sum_a + sum_b}
