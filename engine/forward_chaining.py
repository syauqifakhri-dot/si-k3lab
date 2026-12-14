import json
from pathlib import Path
from engine.risk_matrix import calculate_risk_matrix

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

def load_chemicals() -> list:
    with open(DATA_DIR / "chemicals_master.json", "r", encoding="utf-8") as f:
        return json.load(f)

def load_rules() -> list:
    with open(DATA_DIR / "msds_rules.json", "r", encoding="utf-8") as f:
        return json.load(f)

def evaluate_chemical_combination(chem1_id: str, chem2_id: str) -> dict:
    chemicals = {c["chem_id"]: c for c in load_chemicals()}
    rules = load_rules()

    c1 = chemicals.get(chem1_id)
    c2 = chemicals.get(chem2_id)

    # Gabungkan APD wajib dan First Aid dari kedua bahan
    combined_apd = list(dict.fromkeys(c1["default_apd"] + c2["default_apd"]))
    first_aid_guides = {
        c1["name"]: c1["first_aid"],
        c2["name"]: c2["first_aid"]
    }

    # Jika memilih bahan yang sama
    if chem1_id == chem2_id:
        matrix = calculate_risk_matrix(2, 2)
        return {
            "matched_rule_id": "SELF-CHECK",
            "reaction_type": f"Penggunaan Tunggal: {c1['name']}",
            "warning_text": f"Kelas Bahaya: {c1['hazard_class']}. Gunakan sesuai standar operasional prosedur.",
            "emergency_sop": "Pastikan wadah tertutup rapat setelah pengambilan sampel.",
            "risk": matrix,
            "apd_list": c1["default_apd"],
            "first_aid": {c1["name"]: c1["first_aid"]}
        }

    # Forward Chaining Rule Matching (bolak-balik A+B atau B+A)
    matched_rule = None
    for rule in rules:
        pair = {rule["chem1_id"], rule["chem2_id"]}
        if pair == {chem1_id, chem2_id}:
            matched_rule = rule
            break

    # Aturan Bisnis RB-01: Jika kombinasi tidak ada di database, anggap WASPADA/BERISIKO
    if not matched_rule:
        matrix = calculate_risk_matrix(3, 3)
        return {
            "matched_rule_id": "RB-01-FALLBACK",
            "reaction_type": "Data Interaksi Tidak Terdaftar di MSDS Lokal",
            "warning_text": "PERINGATAN RB-01: Agen dilarang menyatakan aman pada kombinasi tanpa data MSDS resmi. Konsultasikan ke Laboran!",
            "emergency_sop": "Lakukan uji skala mikro di dalam Lemari Asam (Fume Hood) di bawah pengawasan asisten.",
            "risk": matrix,
            "apd_list": combined_apd,
            "first_aid": first_aid_guides
        }

    matrix = calculate_risk_matrix(matched_rule["severity"], matched_rule["probability"])
    return {
        "matched_rule_id": matched_rule["rule_id"],
        "reaction_type": matched_rule["reaction_type"],
        "warning_text": matched_rule["warning_text"],
        "emergency_sop": matched_rule["emergency_sop"],
        "risk": matrix,
        "apd_list": combined_apd,
        "first_aid": first_aid_guides
    }