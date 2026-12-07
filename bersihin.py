import pandas as pd
import re

df = pd.read_csv("dataset_rumah.csv")
print("Kolom asli:", df.columns.tolist())

# Bikin semua huruf kecil
df.columns = [c.lower().strip() for c in df.columns]

# Cari kolom yang kita butuh
def cari(keyword_list):
    for c in df.columns:
        for k in keyword_list:
            if k in c:
                return c
    return None

col_harga = cari(["price", "harga"])
col_tanah = cari(["land", "tanah", "lt"])
col_bangunan = cari(["building", "bangunan", "lb"])
col_tidur = cari(["bedroom", "tidur", "kt"])
col_mandi = cari(["bathroom", "mandi", "km"])
col_lokasi = cari(["location", "lokasi", "city", "kota", "area", "wilayah"])

print(f"Harga: {col_harga}, Tanah: {col_tanah}, Bangunan: {col_bangunan}, Tidur: {col_tidur}, Mandi: {col_mandi}, Lokasi: {col_lokasi}")

df_baru = pd.DataFrame()
df_baru["harga"] = df[col_harga]
df_baru["luas_tanah"] = df[col_tanah]
df_baru["luas_bangunan"] = df[col_bangunan]
df_baru["kamar_tidur"] = df[col_tidur]
df_baru["kamar_mandi"] = df[col_mandi]
df_baru["lokasi"] = df[col_lokasi]

# Bersihin angka - buang tulisan Rp, titik, koma, dll
for col in ["harga", "luas_tanah", "luas_bangunan", "kamar_tidur", "kamar_mandi"]:
    df_baru[col] = df_baru[col].astype(str).str.replace(r"[^0-9]", "", regex=True)
    df_baru[col] = pd.to_numeric(df_baru[col], errors="coerce")

# Bersihin lokasi - ambil cuma Jakarta Barat, Bekasi, dll. Buang kata Utara/Selatan yang bikin error
# Kita sederhanakan jadi nama kota besar aja
def sederhanakan_lokasi(x):
    x = str(x).lower()
    if "jakarta" in x:
        return "Jakarta"
    if "bekasi" in x:
        return "Bekasi"
    if "bogor" in x:
        return "Bogor"
    if "depok" in x:
        return "Depok"
    if "tangerang" in x:
        return "Tangerang"
    return "Jakarta"

df_baru["lokasi"] = df_baru["lokasi"].apply(sederhanakan_lokasi)

df_baru = df_baru.dropna()
df_baru = df_baru[(df_baru["harga"] > 100000000) & (df_baru["harga"] < 10000000000)]
df_baru = df_baru[(df_baru["luas_tanah"] > 10) & (df_baru["luas_tanah"] < 2000)]
df_baru = df_baru[(df_baru["luas_bangunan"] > 10) & (df_baru["luas_bangunan"] < 2000)]

df_baru.to_csv("dataset_rumah.csv", index=False)
print(f"BERHASIL! Total data bersih: {len(df_baru)}")
print(df_baru.head(10))