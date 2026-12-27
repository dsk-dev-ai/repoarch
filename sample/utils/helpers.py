def sanitize(value):
    return value


def parse_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0
