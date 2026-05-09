"""Typing behaviour comparison and risk classification."""

THRESHOLDS = {
    "strict": (80, 55),
    "relaxed": (60, 35),
    "temporary": (35, 15),
}


def _percent_deviation(stored: float, current: float) -> float:
    if stored == 0:
        return 100.0
    return min(abs(float(current) - float(stored)) / float(stored) * 100, 100.0)


def compare_typing_behavior(stored_wpm, stored_delay, current_wpm, current_delay, mode="relaxed"):
    wpm_dev = _percent_deviation(stored_wpm, current_wpm)
    delay_dev = _percent_deviation(stored_delay, current_delay)
    avg_deviation = (wpm_dev + delay_dev) / 2.0
    score = max(0, round(100 - avg_deviation))

    verified_threshold, suspicious_threshold = THRESHOLDS.get((mode or "relaxed").lower(), THRESHOLDS["relaxed"])
    if score >= verified_threshold:
        status = "Verified"
    elif score >= suspicious_threshold:
        status = "Suspicious"
    else:
        status = "Rejected"
    return score, status


def risk_from_status(status: str) -> str:
    return {"Verified": "LOW", "Suspicious": "MEDIUM", "Rejected": "HIGH"}.get(status, "MEDIUM")
