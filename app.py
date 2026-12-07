import streamlit as st
import base64
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error

# --- SETTING HALAMAN ---
st.set_page_config(page_title="Estimasi Harga Rumah Jabodetabek", page_icon="🏠", layout="wide")

# --- CSS BIAR CANTIK ---
st.markdown("""
<style>
   .stApp { background-color: #FFFFFF !important; }
[data-testid="stAppViewContainer"] { background-color: #FFFFFF !important; }
    div[data-testid="stWidgetLabel"] p { color: #1A237E !important; font-weight: bold !important; }
    label p { color: #1A237E !important; }
    .stSelectbox label, .stSlider label, .stNumberInput label { color: #1A237E !important; }
input, select, textarea {
    background-color: white !important;
    color: black !important;
}
div[data-baseweb="select"] > div {
    background-color: white !important;
    color: black !important;
}
div[data-testid="stMetric"] {
    background-color: white !important;
    padding: 15px !important;
    border-radius: 15px !important;
    box-shadow: 0px 4px 15px rgba(0,0,0,0.1) !important;
    border-left: 5px solid #1E88E5 !important;
}
div[data-testid="stMetric"] label p {
    color: #1A237E !important;
    font-weight: bold !important;
    font-size: 16px !important;
}
div[data-testid="stMetric"] div {
    color: #111111 !important;
    font-weight: bold !important;
}
p, span, div {
    color: #111111;
}
    .big-price {
        background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
        padding: 25px; border-radius: 15px; color: white;
        box-shadow: 0 4px 15px rgba(0,0,0,0.15);
    }
    .big-price h2 { color: white; margin: 0; font-size: 38px; }
    .big-price p { color: #E3F2FD; margin: 0; }
    .metric-card {
        background: white; padding: 18px; border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08); border-left: 5px solid #1E88E5;
    }
    .stButton>button { background-color: #1E88E5; color: white; border-radius: 10px; height: 45px; font-weight: bold; width: 100%; }
    h1, h2, h3 { color: #1A237E; }
</style>
""", unsafe_allow_html=True)

# --- LOAD DATA & MODEL ---
@st.cache_data
def load_data():
    return pd.read_csv("dataset_rumah.csv")

df = load_data()

# PENTING: drop_first=False biar lokasi kebaca semua
X = pd.get_dummies(df.drop(columns=["harga"]), columns=["lokasi"], drop_first=False)
y = df["harga"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# GANTI MODEL KE LinearRegression BIAR HARGA LANGSUNG BERUBAH PAS DIGESER
model = LinearRegression()
model.fit(X_train, y_train)
y_pred = model.predict(X_test)
r2 = r2_score(y_test, y_pred)
mae = mean_absolute_error(y_test, y_pred)

# --- BANNER FOTO RUMAH ---
def get_img_base64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

try:
    img_base64 = get_img_base64("rumah.jpg")
    st.markdown(f"""
    <div style="
        background-image: linear-gradient(rgba(0,0,0,0.65), rgba(0,0,0,0.65)), url('data:image/jpeg;base64,{img_base64}');
        background-size: cover;
        background-position: center;
        height: 280px;
        border-radius: 15px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
        margin-bottom: 20px;
        ">
        <p style="color: white; font-size: 16px; margin-top: 12px; text-shadow: 2px 2px 8px black; background: rgba(0,0,0,0.55); padding: 5px 15px; border-radius: 8px;">Data Mining | Prediksi Harga Rumah Berdasarkan Spesifikasi</p>
    </div>
    """, unsafe_allow_html=True)
except:
    st.title("🏠 Estimasi Harga Rumah Jabodetabek")

# --- LAYOUT 2 KOLOM ---
col_kiri, col_kanan = st.columns([1, 1.8])

with col_kiri:
    st.markdown("### 📝 Masukkan Spesifikasi Rumah")
    st.markdown("Isi data rumah yang mau kamu cek harganya:")
    lokasi = st.selectbox("📍 Lokasi", sorted(df["lokasi"].unique()))
    luas_tanah = st.number_input("📐 Luas Tanah (m²)", min_value=20, max_value=2000, value=100, step=10)
    luas_bangunan = st.number_input("🏡 Luas Bangunan (m²)", min_value=20, max_value=2000, value=80, step=10)
    kamar_tidur = st.slider("🛏️ Jumlah Kamar Tidur", 1, 10, 3)
    kamar_mandi = st.slider("🚿 Jumlah Kamar Mandi", 1, 10, 2)
    hitung = st.button("🔍 HITUNG ESTIMASI HARGA", use_container_width=True)

with col_kanan:
    input_data = pd.DataFrame([{
        "luas_tanah": luas_tanah,
        "luas_bangunan": luas_bangunan,
        "kamar_tidur": kamar_tidur,
        "kamar_mandi": kamar_mandi,
        "lokasi": lokasi
    }])
    input_encoded = pd.get_dummies(input_data, columns=["lokasi"], drop_first=False)
    input_encoded = input_encoded.reindex(columns=X.columns, fill_value=0)
    prediksi = model.predict(input_encoded)[0]
    # Biar gak minus kalau input kecil
    if prediksi < 0:
        prediksi = 0

    st.markdown(f"""
    <div class="big-price">
        <p>💰 Estimasi Harga Rumah Kamu</p>
        <h2>Rp {prediksi:,.0f}</h2>
        <p>{lokasi} | {luas_tanah} m² Tanah | {luas_bangunan} m² Bangunan | {kamar_tidur} Kamar Tidur | {kamar_mandi} Kamar Mandi</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"<div class='metric-card'><b>🎯 Akurasi (R²)</b><br><h3>{r2:.2f}</h3><p style='color:gray; font-size:12px;'>Semakin dekat 1, semakin akurat</p></div>", unsafe_allow_html=True)
    with c2:
        st.markdown(f"<div class='metric-card'><b>📊 Rata-rata Error</b><br><h3>Rp {mae:,.0f}</h3><p style='color:gray; font-size:12px;'>Selisih rata-rata prediksi</p></div>", unsafe_allow_html=True)
    with c3:
        st.markdown(f"<div class='metric-card'><b>📦 Total Data</b><br><h3>{len(df)} Rumah</h3><p style='color:gray; font-size:12px;'>Data latih dari Kaggle</p></div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 📈 Hubungan Luas Bangunan vs Harga")
    st.markdown("Semakin besar bangunan, cenderung semakin mahal. Titik biru = data rumah asli.")
    st.scatter_chart(df, x="luas_bangunan", y="harga", color="#1E88E5")

st.markdown("---")
st.markdown("<p style='text-align:center; color:gray;'>Dibuat oleh Husni | Proyek Data Mining - Semester 7 | Linear Regression</p>", unsafe_allow_html=True)