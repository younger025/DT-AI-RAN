def format_db(value: float) -> str:
    return f"{value:.1f} dB"


def format_dbm(value: float) -> str:
    return f"{value:.1f} dBm"


def format_mbps(value: float) -> str:
    return f"{value:.1f} Mbps"


def format_percent(value: float) -> str:
    return f"{value * 100:.1f}%"
