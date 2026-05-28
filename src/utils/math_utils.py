import math


def db_to_linear(db: float) -> float:
    return 10.0 ** (db / 10.0)


def linear_to_db(value: float) -> float:
    if value <= 0:
        return -999.0
    return 10.0 * math.log10(value)


def clamp(value: float, min_value: float, max_value: float) -> float:
    return max(min_value, min(max_value, value))


def normalize(value: float, min_value: float, max_value: float) -> float:
    if max_value == min_value:
        return 0.5
    return (value - min_value) / (max_value - min_value)
