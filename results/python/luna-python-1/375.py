from concurrent.futures import ThreadPoolExecutor

from runtime import HttpError


def handle(args, request, response):
    lists = {}
    for name in ("a", "b"):
        value = args.get(name)
        if not isinstance(value, list) or any(
            not isinstance(item, int) or isinstance(item, bool) for item in value
        ):
            raise HttpError(400, f"{name} must be a list of integers")
        lists[name] = value.copy()

    with ThreadPoolExecutor(max_workers=2) as executor:
        future_a = executor.submit(sum, lists["a"])
        future_b = executor.submit(sum, lists["b"])
        sum_a = future_a.result()
        sum_b = future_b.result()

    return {"a": sum_a, "b": sum_b, "total": sum_a + sum_b}
