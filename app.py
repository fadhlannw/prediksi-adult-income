import json

import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Prediksi Adult Income", layout="centered")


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

st.title("Prediksi Adult Income")
st.write("Aplikasi ini memprediksi apakah penghasilan tahunan seseorang melebihi 50.000 dolar AS "
         "berdasarkan model Decision Tree terbaik pada portofolio Machine Learning (Unit 7).")

with st.form("formulir"):
    kiri, kanan = st.columns(2)
    isian = {}
    isian["age"] = kiri.number_input("Usia (tahun)", R["age"][0], R["age"][1], 38, key="age")
    isian["hours_per_week"] = kanan.number_input("Jam kerja per minggu", R["hours_per_week"][0], R["hours_per_week"][1], 40, key="hours_per_week")
    isian["education_level"] = kiri.selectbox("Jenjang pendidikan", list(P["education_level"]), index=1, key="education_level")
    isian["workclass"] = kanan.selectbox("Jenis pemberi kerja (workclass)", list(P["workclass"]), key="workclass")
    isian["marital_status"] = kiri.selectbox("Status pernikahan", list(P["marital_status"]), key="marital_status")
    isian["occupation"] = kanan.selectbox("Pekerjaan (occupation)", list(P["occupation"]), key="occupation")
    isian["relationship"] = kiri.selectbox("Posisi dalam keluarga", list(P["relationship"]), key="relationship")
    isian["race"] = kanan.selectbox("Ras", list(P["race"]), key="race")
    isian["sex"] = kiri.selectbox("Jenis kelamin", list(P["sex"]), key="sex")
    isian["native_country"] = kanan.selectbox("Negara asal", list(P["native_country"]), key="native_country")
    isian["capital_gain"] = kiri.number_input("Capital gain", R["capital_gain"][0], R["capital_gain"][1], 0, key="capital_gain")
    isian["capital_loss"] = kanan.number_input("Capital loss", R["capital_loss"][0], R["capital_loss"][1], 0, key="capital_loss")
    with st.expander("Pengaturan lanjutan"):
        isian["fnlwgt"] = st.number_input("fnlwgt (bobot survei)", 0, 2_000_000, int(cfg["fnlwgt_median"]), key="fnlwgt")
    kirim = st.form_submit_button("Prediksi")

if kirim:
    X = susun_fitur(isian, cfg)
    kelas = int(model.predict(X)[0])
    peluang = float(model.predict_proba(X)[0, 1])
    st.subheader("Hasil prediksi")
    st.metric("Kelas penghasilan", ">50K" if kelas == 1 else "<=50K")
    st.write(f"Peluang kelas >50K menurut model: {peluang:.1%}")
    st.progress(peluang)
    st.caption("Model dilatih pada data Sensus 1994 Amerika Serikat. Hasil ini untuk latihan "
               "dan tidak dipakai untuk menilai individu sungguhan.")
