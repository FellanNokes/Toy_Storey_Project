def format_compact(value: float | int, unit: str = "") -> str:
    """Format numbers compactly with k/M suffixes and no commas."""
    if value is None:
        return "–"

    abs_val = abs(value)
    if abs_val >= 1_000_000:
        formatted = f"{value / 1_000_000:.1f}M"
    elif abs_val >= 100_000:
        formatted = f"{value / 1_000:.1f}k"
    else:
        formatted = f"{value:.0f}"

    return f"{formatted}{unit}"
