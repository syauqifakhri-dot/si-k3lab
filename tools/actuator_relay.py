import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "audit_logs.sqlite"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            actor TEXT NOT NULL,
            event_type TEXT NOT NULL,
            risk_level TEXT NOT NULL,
            details TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def record_audit_log(actor: str, event_type: str, risk_level: str, details: str):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO audit_logs (timestamp, actor, event_type, risk_level, details) VALUES (?, ?, ?, ?, ?)",
        (now, actor, event_type, risk_level, details)
    )
    conn.commit()
    conn.close()

def get_all_logs():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT event_id, timestamp, actor, event_type, risk_level, details FROM audit_logs ORDER BY event_id DESC LIMIT 50")
    rows = cursor.fetchall()
    conn.close()
    return rows

def evaluate_actuators(gas_ppm: float, temp_c: float, sustained_seconds: int) -> dict:
    """
    Threshold Gas TLV = 50 PPM, Suhu Kritis = 45 C.
    Aturan RB-03 & Guardrail: Sirine/Relay hanya aktif jika melampaui ambang batas >= 3 detik berturut-turut.
    """
    GAS_THRESHOLD = 50.0
    TEMP_THRESHOLD = 45.0

    is_over_threshold = (gas_ppm > GAS_THRESHOLD) or (temp_c > TEMP_THRESHOLD)

    if is_over_threshold and sustained_seconds >= 3:
        return {
            "exhaust_fan": "ON (KECEPATAN PENUH)",
            "siren_alarm": "ON (AKTIF - DARURAT)",
            "status": "BAHAYA",
            "message": f"KONFIRMASI {sustained_seconds} DETIK: Ambang batas terlampaui! Relay Exhaust Fan & Sirine diaktifkan."
        }
    elif is_over_threshold and sustained_seconds < 3:
        return {
            "exhaust_fan": "STANDBY (VERIFIKASI)",
            "siren_alarm": "OFF (FILTER NOISE)",
            "status": "WASPADA",
            "message": f"Deteksi lonjakan ({sustained_seconds}/3 detik). Menunggu konfirmasi 3 detik untuk mencegah false alarm (RB-03)."
        }
    else:
        return {
            "exhaust_fan": "OFF (NORMAL)",
            "siren_alarm": "OFF (AMAN)",
            "status": "AMAN",
            "message": "Parameter lingkungan laboratorium berada dalam batas aman."
        }