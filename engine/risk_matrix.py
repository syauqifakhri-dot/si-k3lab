def calculate_risk_matrix(severity: int, probability: int) -> dict:
    """
    Menghitung indeks risiko berdasarkan matriks 5x5 K3.
    Skor 1-4   : AMAN (Low)
    Skor 5-12  : WASPADA (Medium)
    Skor 15-25 : BAHAYA (Critical/High)
    """
    score = severity * probability

    if score >= 15:
        return {
            "score": score,
            "level": "BAHAYA",
            "badge_color": "#EF4444",
            "status_code": "CRITICAL_DANGER"
        }
    elif score >= 5:
        return {
            "score": score,
            "level": "WASPADA",
            "badge_color": "#F59E0B",
            "status_code": "WARNING"
        }
    else:
        return {
            "score": score,
            "level": "AMAN",
            "badge_color": "#10B981",
            "status_code": "SAFE"
        }