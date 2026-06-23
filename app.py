import streamlit as st
import numpy as np
import pandas as pd
import joblib

saved = joblib.load("simulator.pkl")

model = saved["model"]
baseline_pred = saved["baseline_pred"]

def run_simulation(iklan, diskon):
    input_data = np.array([[iklan, diskon]])
    prediction = model.predict(input_data)[0]
    delta = prediction - baseline_pred
    return prediction, delta

st.title("Simulator Kebijakan Keuntungan Toko")
st.write("Gunakan slider untuk menguji skenario 'What-If'.")

st.sidebar.header("Tuas Kebijakan (Intervensi)")
iklan_slider = st.sidebar.slider("Anggaran Iklan (Juta)", 0, 50, 10)
diskon_slider = st.sidebar.slider("Besaran Diskon (%)", 0, 50, 10)

hasil_pred, delta = run_simulation(iklan_slider, diskon_slider)

col1, col2 = st.columns(2)

col1.metric("Prediksi Keuntungan", f"Rp {hasil_pred:.2f} Jt", f"{delta:.2f} Jt")
col2.write(f"Skenario ini menghasilkan perubahan sebesar {delta:.2f} Juta dibandingkan kondisi baseline.")

data_plot = pd.DataFrame({
    'Skenario': ['Baseline', 'Intervensi'],
    'Keuntungan': [baseline_pred, hasil_pred]
})

st.bar_chart(data=data_plot, x='Skenario', y='Keuntungan')

st.subheader("HISTORY")

if "history" not in st.session_state:
    st.session_state.history = []

if st.button("Simpan Skenario"):
    st.session_state.history.append({
        "Iklan (Juta)": iklan_slider,
        "Diskon (%)": diskon_slider,
        "Keuntungan (Juta)": round(hasil_pred, 2)
    })

st.subheader("Analisis Risiko Strategi")

warning = []

if diskon_slider > 30:
    warning.append("Diskon terlalu tinggi, berisiko mengurangi margin keuntungan.")

if iklan_slider < 5:
    warning.append("Anggaran iklan terlalu rendah, potensi pasar tidak maksimal.")

if hasil_pred < baseline_pred:
    warning.append("Strategi ini menghasilkan keuntungan lebih rendah dari baseline.")

if warning:
    for w in warning:
        st.warning(w)
else:
    st.success("Strategi tergolong aman dan cukup optimal.")


if st.session_state.history:
    df_hist = pd.DataFrame(st.session_state.history)
    st.dataframe(df_hist)

    if st.button("HAPUS HISTORY"):
        st.session_state.history = []

    csv = df_hist.to_csv(index=False).encode('utf-8')

    st.download_button(
        label="Download History CSV",
        data=csv,
        file_name="history_simulasi.csv",
        mime="text/csv"
    )
