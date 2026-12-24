import json

import joblib
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Prediksi Adult Income",
    page_icon="◈",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Custom CSS: Calm Liquid Glass (Deep Muted Blue & Matte Charcoal, Ultra-Lightweight)
st.markdown(
    """
    <style>
        /* Reset & Tipografi Bersih */
        html, body, [class*="css"] {
            font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "Inter", sans-serif;
            -webkit-font-smoothing: antialiased;
        }

        /* Latar Belakang Charcoal Matte + Muted Blue Ambience Halus (Statis = Ringan) */
        .stApp {
            background-color: #181E27;
            background-image:
                radial-gradient(at 15% 10%, rgba(56, 84, 118, 0.22) 0px, transparent 55%),
                radial-gradient(at 85% 90%, rgba(42, 62, 89, 0.18) 0px, transparent 50%);
            background-attachment: fixed;
            color: #E2E8F0;
        }

        /* Sembunyikan chrome bawaan Streamlit yang tidak perlu */
        #MainMenu, footer, header[data-testid="stHeader"] {
            visibility: hidden;
            height: 0;
        }

        /* Ruang utama lebih proporsional */
        .block-container {
            padding-top: 2.8rem;
            padding-bottom: 3rem;
            max-width: 720px;
        }

        /* Header Minimalis */
        .app-kicker {
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: #7FA3C7;
            margin-bottom: 0.45rem;
        }

        .app-title {
            font-size: 2rem;
            font-weight: 600;
            letter-spacing: -0.025em;
            color: #F1F5F9;
            margin: 0 0 0.5rem 0;
            line-height: 1.2;
        }

        .app-subtitle {
            font-size: 0.92rem;
            color: #94A3B8;
            line-height: 1.55;
            margin-bottom: 1.8rem;
        }

        /* Container Form: Liquid Glass Halus & Matte */
        [data-testid="stForm"] {
            background: rgba(35, 43, 56, 0.62);
            border: 1px solid rgba(148, 175, 206, 0.14);
            border-radius: 18px;
            padding: 1.65rem 1.75rem 1.5rem 1.75rem;
            box-shadow:
                0 12px 32px rgba(8, 12, 18, 0.28),
                inset 0 1px 0 rgba(255, 255, 255, 0.05);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
        }

        /* Label Input */
        label[data-testid="stWidgetLabel"] p {
            font-size: 0.8rem !important;
            font-weight: 500 !important;
            color: #A8B8CB !important;
            letter-spacing: 0.01em;
        }

        /* Input & Selectbox: Bersih, Tanpa Border Keras */
        .stNumberInput input,
        div[data-baseweb="select"] > div {
            background-color: rgba(20, 26, 35, 0.65) !important;
            border: 1px solid rgba(148, 175, 206, 0.14) !important;
            border-radius: 10px !important;
            color: #E8EEF5 !important;
            font-size: 0.88rem !important;
            transition: border-color 0.2s ease, background-color 0.2s ease;
        }

        .stNumberInput input:focus,
        div[data-baseweb="select"] > div:focus-within {
            border-color: rgba(114, 152, 194, 0.55) !important;
            background-color: rgba(20, 26, 35, 0.88) !important;
            box-shadow: none !important;
        }

        /* Expander Pengaturan Lanjutan */
        div[data-testid="stExpander"] {
            background: rgba(20, 26, 35, 0.35);
            border: 1px solid rgba(148, 175, 206, 0.1) !important;
            border-radius: 12px !important;
            margin-top: 0.5rem;
        }

        div[data-testid="stExpander"] summary {
            font-size: 0.82rem;
            color: #94A3B8;
        }

        /* Tombol Prediksi: Muted Deep Blue Matte (Tanpa Glow) */
        div[data-testid="stFormSubmitButton"] > button {
            width: 100%;
            margin-top: 0.85rem;
            padding: 0.68rem 1.2rem;
            border-radius: 11px;
            border: 1px solid rgba(147, 182, 220, 0.28);
            background: linear-gradient(180deg, #3A5678 0%, #2D4561 100%);
            color: #F1F5F9;
            font-size: 0.9rem;
            font-weight: 500;
            letter-spacing: 0.01em;
            cursor: pointer;
            transition: transform 0.15s ease, background 0.2s ease, border-color 0.2s ease;
        }

        div[data-testid="stFormSubmitButton"] > button:hover {
            background: linear-gradient(180deg, #436287 0%, #344F6F 100%);
            border-color: rgba(147, 182, 220, 0.45);
            color: #FFFFFF;
        }

        div[data-testid="stFormSubmitButton"] > button:active {
            transform: scale(0.99);
        }

        /* Kartu Hasil Prediksi */
        .result-card {
            margin-top: 1.5rem;
            padding: 1.5rem 1.75rem;
            border-radius: 18px;
            background: rgba(35, 43, 56, 0.68);
            border: 1px solid rgba(148, 175, 206, 0.16);
            box-shadow:
                0 12px 32px rgba(8, 12, 18, 0.28),
                inset 0 1px 0 rgba(255, 255, 255, 0.05);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
        }

        .result-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1rem;
        }

        .result-label {
            font-size: 0.78rem;
            font-weight: 500;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: #8EA3BC;
        }

        .result-badge {
            font-size: 0.76rem;
            font-weight: 600;
            padding: 0.26rem 0.68rem;
            border-radius: 999px;
            letter-spacing: 0.02em;
        }

        .badge-high {
            background: rgba(74, 144, 198, 0.18);
            color: #93C5FD;
            border: 1px solid rgba(147, 197, 253, 0.25);
        }

        .badge-low {
            background: rgba(148, 163, 184, 0.14);
            color: #CBD5E1;
            border: 1px solid rgba(148, 163, 184, 0.2);
        }

        .result-value {
            font-size: 2.35rem;
            font-weight: 600;
            letter-spacing: -0.03em;
            color: #F8FAFC;
            line-height: 1.1;
            margin-bottom: 0.35rem;
        }

        .result-prob-text {
            font-size: 0.86rem;
            color: #94A3B8;
            margin-bottom: 0.85rem;
        }

        .result-prob-text strong {
            color: #DCE6F2;
            font-weight: 600;
        }

        /* Progress Bar Kustom Tipis & Smooth */
        .bar-track {
            width: 100%;
            height: 6px;
            background: rgba(15, 21, 29, 0.75);
            border-radius: 999px;
            overflow: hidden;
            border: 1px solid rgba(148, 175, 206, 0.08);
        }

        .bar-fill {
            height: 100%;
            border-radius: 999px;
            background: linear-gradient(90deg, #3B5B82 0%, #6B9AC4 100%);
            transition: width 0.5s cubic-bezier(0.22, 1, 0.36, 1);
        }

        .result-note {
            margin-top: 1.1rem;
            padding-top: 0.9rem;
            border-top: 1px solid rgba(148, 175, 206, 0.1);
            font-size: 0.76rem;
            color: #6E8199;
            line-height: 1.5;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def muat_model():
    model = joblib.load("model_terbaik_decision_tree.joblib")
    with open("peta_mapping.json", encoding="utf-8") as f:
        konfigurasi = json.load(f)
    return model, konfigurasi


def susun_fitur(isian, konfigurasi):
    """Mengubah isian formulir menjadi satu baris fitur numerik sesuai kolom model."""
    peta = konfigurasi["peta"]
    baris = {
        "age": isian["age"],
        "workclass": peta["workclass"][isian["workclass"]],
        "fnlwgt": isian["fnlwgt"],
        "education_num": peta["education_level"][isian["education_level"]],
        "marital_status": peta["marital_status"][isian["marital_status"]],
        "occupation": peta["occupation"][isian["occupation"]],
        "relationship": peta["relationship"][isian["relationship"]],
        "race": peta["race"][isian["race"]],
        "sex": peta["sex"][isian["sex"]],
        "capital_gain": isian["capital_gain"],
        "capital_loss": isian["capital_loss"],
        "hours_per_week": isian["hours_per_week"],
        "native_country": peta["native_country"][isian["native_country"]],
    }
    return pd.DataFrame([baris])[model.feature_names_in_]


model, cfg = muat_model()
P, R = cfg["peta"], cfg["rentang"]

# Header Bersih
st.markdown(
    """
    <div class="app-kicker">Machine Learning · Decision Tree</div>
    <h1 class="app-title">Prediksi Adult Income</h1>
    <p class="app-subtitle">
        Estimasi apakah penghasilan tahunan melebihi USD 50.000 berdasarkan profil demografis dan pekerjaan.
    </p>
    """,
    unsafe_allow_html=True,
)

# Formulir Input
with st.form("formulir"):
    kiri, kanan = st.columns(2, gap="medium")
    isian = {}
    isian["age"] = kiri.number_input("Usia (tahun)", R["age"][0], R["age"][1], 38, key="age")
    isian["hours_per_week"] = kanan.number_input("Jam kerja per minggu", R["hours_per_week"][0], R["hours_per_week"][1], 40, key="hours_per_week")
    isian["education_level"] = kiri.selectbox("Jenjang pendidikan", list(P["education_level"]), index=1, key="education_level")
    isian["workclass"] = kanan.selectbox("Jenis pemberi kerja", list(P["workclass"]), key="workclass")
    isian["marital_status"] = kiri.selectbox("Status pernikahan", list(P["marital_status"]), key="marital_status")
    isian["occupation"] = kanan.selectbox("Pekerjaan", list(P["occupation"]), key="occupation")
    isian["relationship"] = kiri.selectbox("Posisi dalam keluarga", list(P["relationship"]), key="relationship")
    isian["race"] = kanan.selectbox("Ras", list(P["race"]), key="race")
    isian["sex"] = kiri.selectbox("Jenis kelamin", list(P["sex"]), index=1, key="sex")
    isian["native_country"] = kanan.selectbox("Negara asal", list(P["native_country"]), key="native_country")
    isian["capital_gain"] = kiri.number_input("Capital gain", R["capital_gain"][0], R["capital_gain"][1], 0, key="capital_gain")
    isian["capital_loss"] = kanan.number_input("Capital loss", R["capital_loss"][0], R["capital_loss"][1], 0, key="capital_loss")

    with st.expander("Pengaturan lanjutan"):
        isian["fnlwgt"] = st.number_input("fnlwgt (bobot survei)", 0, 2_000_000, int(cfg["fnlwgt_median"]), key="fnlwgt")

    kirim = st.form_submit_button("Jalankan Prediksi")

# Hasil Prediksi
if kirim:
    X = susun_fitur(isian, cfg)
    kelas = int(model.predict(X)[0])
    peluang = float(model.predict_proba(X)[0, 1])
    persen = peluang * 100

    label_kelas = ">50K" if kelas == 1 else "<=50K"
    badge_class = "badge-high" if kelas == 1 else "badge-low"
    badge_text = "Di atas ambang" if kelas == 1 else "Di bawah ambang"

    st.markdown(
        f"""
        <div class="result-card">
            <div class="result-header">
                <span class="result-label">Hasil Prediksi</span>
                <span class="result-badge {badge_class}">{badge_text}</span>
            </div>
            <div class="result-value">{label_kelas}</div>
            <div class="result-prob-text">
                Estimasi probabilitas kelas &gt;50K: <strong>{persen:.1f}%</strong>
            </div>
            <div class="bar-track">
                <div class="bar-fill" style="width: {min(max(persen, 2.0), 100.0):.1f}%;"></div>
            </div>
            <div class="result-note">
                Model dilatih menggunakan data Sensus Amerika Serikat tahun 1994 untuk keperluan portofolio dan pembelajaran.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
