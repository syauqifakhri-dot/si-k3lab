import sys
from pathlib import Path

# Pastikan root folder terbaca oleh Python
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

import streamlit as st
from engine.forward_chaining import load_chemicals, evaluate_chemical_combination
from engine.iot_listener import PRESET_SCENARIOS
from tools.actuator_relay import evaluate_actuators, record_audit_log, get_all_logs

# ==========================================
# KONFIGURASI HALAMAN & TEMA DESAIN K3
# ==========================================
st.set_page_config(
    page_title="SI-K3LAB | Smart Safety & Emergency Response Assistant",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS Tema Industrial Lab Safety & Emergency Command Center
st.markdown("""
<style>
    /* Latar Belakang Utama */
    .stApp {
        background-color: #0B1120;
        color: #F8FAFC;
    }
    /* Header Banner K3 */
    .k3-header {
        background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
        border-left: 6px solid #F59E0B;
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.4);
    }
    .k3-title {
        font-size: 1.8rem;
        font-weight: 800;
        color: #F8FAFC;
        margin: 0;
        letter-spacing: 0.5px;
    }
    .k3-subtitle {
        font-size: 0.95rem;
        color: #94A3B8;
        margin-top: 0.3rem;
    }
    /* Kartu Status Risiko */
    .risk-card {
        padding: 1.25rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        border: 1px solid rgba(255,255,255,0.1);
    }
    .risk-AMAN {
        background-color: rgba(16, 185, 129, 0.15);
        border-left: 6px solid #10B981;
    }
    .risk-WASPADA {
        background-color: rgba(245, 158, 11, 0.15);
        border-left: 6px solid #F59E0B;
    }
    .risk-BAHAYA {
        background-color: rgba(239, 68, 68, 0.22);
        border-left: 6px solid #EF4444;
        animation: pulse-danger 1.8s infinite;
    }
    @keyframes pulse-danger {
        0% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.5); }
        70% { box-shadow: 0 0 0 12px rgba(239, 68, 68, 0); }
        100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); }
    }
    /* Kartu IoT & Actuator */
    .iot-box {
        background-color: #1E293B;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #334155;
        text-align: center;
    }
    .emergency-hotline {
        background-color: #7F1D1D;
        color: #FEF2F2;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #EF4444;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# SIDEBAR: RBAC & KONTROL SIMULASI IOT
# ==========================================
with st.sidebar:
    st.markdown("### 🔐 Akses Pengguna (RBAC)")
    user_role = st.selectbox(
        "Pilih Peran Aktif:",
        ["Praktikan (Mahasiswa)", "Laboran / Asisten Lab", "Administrator K3"]
    )
    actor_name = st.text_input("Nama / NIM Pengakses:", value="Syauqi - 202410715190")

    st.divider()
    st.markdown("### 📡 Simulator Sensor IoT (ESP32)")
    preset_choice = st.selectbox("Preset Skenario Lingkungan:", list(PRESET_SCENARIOS.keys()))
    preset_vals = PRESET_SCENARIOS[preset_choice]

    gas_ppm = st.slider("Konsentrasi Gas Berbahaya (PPM)", 0.0, 200.0, float(preset_vals["gas_ppm"]), 1.0)
    temp_c = st.slider("Suhu Ruangan Lab (°C)", 15.0, 80.0, float(preset_vals["temp_c"]), 0.5)
    humidity = st.slider("Kelembaban Udara (%)", 20.0, 100.0, float(preset_vals["humidity"]), 1.0)
    sustained_sec = st.number_input("Durasi Pembacaan Tinggi (Detik)", min_value=0, max_value=30, value=int(preset_vals["duration"]))

    st.divider()
    st.markdown("""
    <div class="emergency-hotline">
        🚨 DARURAT KAMPUS UBHARA<br>
        Tim K3 & Medis: Ext. 119 / 0812-0000-K3LAB<br>
        Titik Kumpul: Lapangan Utama Gedung B
    </div>
    """, unsafe_allow_html=True)

# ==========================================
# HEADER UTAMA
# ==========================================
st.markdown(f"""
<div class="k3-header">
    <p class="k3-title">🛡️ SI-K3LAB — Smart Safety & Emergency Response Assistant</p>
    <p class="k3-subtitle">
        Sistem Pendamping Keselamatan Laboratorium Berbasis Expert System (Forward Chaining), Risk Matrix & IoT Control |
        <b>Role Aktif:</b> {user_role}
    </p>
</div>
""", unsafe_allow_html=True)

# Evaluasi Status IoT & Actuator secara Real-Time
actuator_state = evaluate_actuators(gas_ppm, temp_c, sustained_sec)

# ==========================================
# PANEL PEMANTAUAN IOT & ACTUATOR (ATAS)
# ==========================================
st.subheader("📊 Pemantauan Lingkungan Lab & Status Actuator Real-Time")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(label="Sensor Gas (MQ-2)", value=f"{gas_ppm} PPM", delta="Ambang: 50 PPM", delta_color="inverse")
with col2:
    st.metric(label="Sensor Suhu (DHT22)", value=f"{temp_c} °C", delta="Ambang: 45 °C", delta_color="inverse")
with col3:
    fan_icon = "🟢" if "OFF" in actuator_state["exhaust_fan"] else "🔴"
    st.markdown(f"""
    <div class="iot-box">
        <small style="color:#94A3B8;">RELAY EXHAUST FAN</small><br>
        <strong style="font-size:1.1rem;">{fan_icon} {actuator_state['exhaust_fan']}</strong>
    </div>
    """, unsafe_allow_html=True)
with col4:
    siren_icon = "🟢" if "OFF" in actuator_state["siren_alarm"] else "🚨"
    st.markdown(f"""
    <div class="iot-box">
        <small style="color:#94A3B8;">SIRINE TANGGAP DARURAT</small><br>
        <strong style="font-size:1.1rem;">{siren_icon} {actuator_state['siren_alarm']}</strong>
    </div>
    """, unsafe_allow_html=True)

# Tampilkan Banner Peringatan IoT
st.markdown(f"""
<div class="risk-card risk-{actuator_state['status']}" style="margin-top:1rem;">
    <strong>Status Lingkungan [{actuator_state['status']}]:</strong> {actuator_state['message']}
</div>
""", unsafe_allow_html=True)

# Catat ke Audit Log otomatis jika terjadi kondisi BAHAYA IoT
if actuator_state["status"] == "BAHAYA":
    if st.session_state.get("last_iot_alert") != f"{gas_ppm}-{temp_c}":
        record_audit_log(
            actor="SYSTEM_IOT_SENSOR",
            event_type="ACTUATOR_EMERGENCY_TRIGGER",
            risk_level="BAHAYA",
            details=f"Gas: {gas_ppm} PPM, Suhu: {temp_c} C ({sustained_sec}s). Exhaust & Sirine AKTIF."
        )
        st.session_state["last_iot_alert"] = f"{gas_ppm}-{temp_c}"

st.divider()

# ==========================================
# TABS NAVIGASI MODUL UTAMA
# ==========================================
tab1, tab2, tab3 = st.tabs([
    "🧪 Evaluasi Bahan Kimia (MSDS)",
    "🧯 Protokol First-Aid & Evakuasi",
    "📜 Audit Log & Tata Kelola (Admin/Laboran)"
])

chemicals_data = load_chemicals()
chem_options = {f"{c['name']} [{c['formula']}]": c["chem_id"] for c in chemicals_data}

# --- TAB 1: EVALUASI PRA-EKSPERIMEN ---
with tab1:
    st.markdown("#### Simulasi Kompatibilitas Reagen & Rekomendasi APD Wajib")
    c_left, c_right = st.columns([1, 1.3])

    with c_left:
        selected_label_1 = st.selectbox("Pilih Bahan Kimia Pertama:", list(chem_options.keys()), index=0)
        selected_label_2 = st.selectbox("Pilih Bahan Kimia Kedua:", list(chem_options.keys()), index=1)

        eval_btn = st.button("🔍 Evaluasi Risiko & Cek MSDS", type="primary", use_container_width=True)

    with c_right:
        if eval_btn or "last_chem_result" in st.session_state:
            if eval_btn:
                id1 = chem_options[selected_label_1]
                id2 = chem_options[selected_label_2]
                res = evaluate_chemical_combination(id1, id2)
                st.session_state["last_chem_result"] = res

                record_audit_log(
                    actor=f"{actor_name} ({user_role})",
                    event_type="CHEMICAL_EVALUATION",
                    risk_level=res["risk"]["level"],
                    details=f"Evaluasi {selected_label_1} + {selected_label_2} -> Rule: {res['matched_rule_id']} (Skor: {res['risk']['score']})"
                )
            else:
                res = st.session_state["last_chem_result"]

            r_level = res["risk"]["level"]
            st.markdown(f"""
            <div class="risk-card risk-{r_level}">
                <h4 style="margin:0;">Tingkat Risiko: {r_level} (Indeks Matriks: {res['risk']['score']}/25)</h4>
                <p style="margin:0.4rem 0;"><b>Identifikasi Reaksi ({res['matched_rule_id']}):</b> {res['reaction_type']}</p>
                <p style="margin:0.4rem 0;">{res['warning_text']}</p>
                <p style="margin:0;"><b>Tindakan Wajib:</b> {res['emergency_sop']}</p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("**🦺 Checklist Alat Pelindung Diri (APD) Wajib:**")
            for apd in res["apd_list"]:
                st.checkbox(apd, value=True, disabled=True, key=f"apd_{apd}")

# --- TAB 2: FIRST AID PROTOCOL ---
with tab2:
    st.markdown("#### Panduan Pertolongan Pertama (First-Aid Protocol) & Katalog MSDS")
    selected_chem_aid = st.selectbox("Pilih Bahan Kimia yang Terpapar:", list(chem_options.keys()), key="aid_select")
    chosen_id = chem_options[selected_chem_aid]
    chosen_chem = next(c for c in chemicals_data if c["chem_id"] == chosen_id)

    st.info(f"**Klasifikasi Bahaya ({chosen_chem['formula']}):** {chosen_chem['hazard_class']}")
    st.warning(f"**🚑 Langkah Pertolongan Pertama (First-Aid):**\n\n{chosen_chem['first_aid']}")

    st.markdown("**Rute Evakuasi Darurat Laboratorium:**")
    st.markdown("""
    1. Hentikan seluruh aktivitas eksperimen dan matikan pemanas/sumber listrik jika aman dilakukan.
    2. Jangan menggunakan lift; ikuti jalur panah hijau menuju **Tangga Darurat Timur/Barat**.
    3. Lapor segera ke **Asisten Lab / Petugas K3** di titik kumpul.
    """)

# --- TAB 3: AUDIT LOG & RBAC ---
with tab3:
    st.markdown("#### Rekaman Audit Insiden & Pemicuan Actuator (SQLite)")
    if user_role == "Praktikan (Mahasiswa)":
        st.warning("🔒 Akses Terbatas (RBAC): Hanya **Laboran** dan **Administrator K3** yang dapat melihat seluruh log audit dan melakukan override kontrol.")
    else:
        if user_role == "Administrator K3":
            st.markdown("**Panel Kontrol Manual Actuator (Admin Override):**")
            ov1, ov2 = st.columns(2)
            with ov1:
                if st.button("🌀 Uji Paksa Exhaust Fan (ON)"):
                    record_audit_log(actor_name, "MANUAL_OVERRIDE_FAN", "WASPADA", "Admin mengaktifkan Exhaust Fan secara manual.")
                    st.success("Perintah uji Exhaust Fan dicatat ke Audit Log.")
            with ov2:
                if st.button("🔕 Reset / Matikan Sirine Darurat"):
                    record_audit_log(actor_name, "MANUAL_RESET_SIREN", "AMAN", "Admin mereset status Sirine Darurat.")
                    st.success("Status Sirine di-reset dan dicatat ke Audit Log.")

        logs = get_all_logs()
        if logs:
            formatted_logs = [
                {
                    "ID": row[0],
                    "Waktu": row[1],
                    "Aktor": row[2],
                    "Jenis Event": row[3],
                    "Level Risiko": row[4],
                    "Detail Kejadian": row[5],
                }
                for row in logs
            ]
            st.dataframe(formatted_logs, use_container_width=True, hide_index=True)
        else:
            st.info("Belum ada catatan audit tersimpan.")