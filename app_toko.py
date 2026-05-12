import streamlit as st
from pymongo import MongoClient
import pandas as pd

# 1. PAKSA REFRESH DATA (Penting jika laptop sempat mati/lowbatt)
st.cache_data.clear()

# --- KONFIGURASI DATABASE ---
try:
    # Koneksi ke MongoDB Lokal
    client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=5000)
    db = client["toko_online"]
    
    # Inisialisasi Koleksi
    koleksi_produk = db["produk"]
    koleksi_pelanggan = db["pelanggan"]
    koleksi_transaksi = db["transaksi"]
    
    # Cek koneksi
    client.server_info() 
except Exception as e:
    st.error(f"❌ Gagal koneksi ke MongoDB: {e}")
    st.stop()

# --- FUNGSI INPUT DATA AWAL ---
def input_semua_data_awal():
    # Data Produk sesuai gambar e6bcb6.png
    if koleksi_produk.count_documents({}) == 0:
        koleksi_produk.insert_many([
            {"id_produk": 1, "nama_produk": "Laptop Asus", "harga": 8000000, "stok": 5},
            {"id_produk": 2, "nama_produk": "Mouse Logitech", "harga": 150000, "stok": 20},
            {"id_produk": 3, "nama_produk": "Keyboard Mechanical", "harga": 500000, "stok": 8},
            {"id_produk": 4, "nama_produk": "Monitor Samsung", "harga": 2000000, "stok": 12}
        ])
    
    # Data Pelanggan sesuai gambar e6bcb6.png
    if koleksi_pelanggan.count_documents({}) == 0:
        koleksi_pelanggan.insert_many([
            {"id_pelanggan": 101, "nama_pelanggan": "Andi", "alamat": "Jakarta", "no_telp": "08111111111"},
            {"id_pelanggan": 102, "nama_pelanggan": "Siti", "alamat": "Bandung", "no_telp": "08222222222"},
            {"id_pelanggan": 103, "nama_pelanggan": "Budi", "alamat": "Surabaya", "no_telp": "08333333333"},
            {"id_pelanggan": 104, "nama_pelanggan": "Dewi", "alamat": "Yogyakarta", "no_telp": "08444444444"}
        ])

    # Data Transaksi sesuai gambar e6bcb6.png
    if koleksi_transaksi.count_documents({}) == 0:
        koleksi_transaksi.insert_many([
            {"id_transaksi": 1001, "id_pelanggan": 101, "id_produk": 1, "jumlah_beli": 1, "total_harga": 8000000},
            {"id_transaksi": 1002, "id_pelanggan": 102, "id_produk": 2, "jumlah_beli": 2, "total_harga": 300000},
            {"id_transaksi": 1003, "id_pelanggan": 103, "id_produk": 3, "jumlah_beli": 1, "total_harga": 500000},
            {"id_transaksi": 1004, "id_pelanggan": 104, "id_produk": 4, "jumlah_beli": 1, "total_harga": 2000000}
        ])
    st.success("✅ Semua data awal berhasil di-import!")

# --- TAMPILAN ANTARMUKA ---
st.set_page_config(page_title="Sistem Toko Online", layout="wide")

# Sidebar Navigasi
with st.sidebar:
    st.header("⚙️ Navigasi")
    tab_pilihan = st.radio("Pilih Data:", ["Produk", "Pelanggan", "Transaksi"])
    aksi_pilihan = st.selectbox("Pilih Aksi:", ["Lihat Data", "Tambah Data"])
    
    st.divider()
    if st.button("🚀 Isi Data Awal dari Gambar"):
        input_semua_data_awal()

st.title("🏪 Manajemen Database Toko Online")
st.write(f"Database aktif: **{db.name}**")

# --- LOGIKA TAMPILAN ---

def tampilkan_tabel(koleksi, judul):
    st.header(judul)
    # Mengambil data dan menghapus field '_id' agar tidak muncul di tabel
    data = list(koleksi.find({}, {"_id": 0}))
    if data:
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("💡 Data masih kosong. Klik tombol di sidebar untuk mengisi data awal.")

# 1. TAB PRODUK
if tab_pilihan == "Produk":
    if aksi_pilihan == "Lihat Data":
        tampilkan_tabel(koleksi_produk, "📋 Daftar Produk")
    else:
        st.header("➕ Tambah Produk")
        with st.form("form_produk"):
            id_p = st.number_input("ID Produk", min_value=1)
            nama_p = st.text_input("Nama Produk")
            hrg_p = st.number_input("Harga", min_value=0)
            stk_p = st.number_input("Stok", min_value=0)
            if st.form_submit_button("Simpan Ke MongoDB"):
                koleksi_produk.insert_one({"id_produk":id_p, "nama_produk":nama_p, "harga":hrg_p, "stok":stk_p})
                st.success(f"Berhasil menyimpan {nama_p}!")

# 2. TAB PELANGGAN
elif tab_pilihan == "Pelanggan":
    if aksi_pilihan == "Lihat Data":
        tampilkan_tabel(koleksi_pelanggan, "👥 Daftar Pelanggan")
    else:
        st.header("➕ Tambah Pelanggan")
        with st.form("form_pelanggan"):
            id_c = st.number_input("ID Pelanggan", min_value=1)
            nama_c = st.text_input("Nama Pelanggan")
            alm_c = st.text_input("Alamat")
            telp_c = st.text_input("No Telp")
            if st.form_submit_button("Simpan Ke MongoDB"):
                koleksi_pelanggan.insert_one({"id_pelanggan":id_c, "nama_pelanggan":nama_c, "alamat":alm_c, "no_telp":telp_c})
                st.success(f"Berhasil menyimpan {nama_c}!")

# 3. TAB TRANSAKSI
elif tab_pilihan == "Transaksi":
    if aksi_pilihan == "Lihat Data":
        tampilkan_tabel(koleksi_transaksi, "🧾 Riwayat Transaksi")
    else:
        st.header("➕ Tambah Transaksi")
        with st.form("form_transaksi"):
            id_t = st.number_input("ID Transaksi", min_value=1)
            id_c_t = st.number_input("ID Pelanggan", min_value=1)
            id_p_t = st.number_input("ID Produk", min_value=1)
            jml_t = st.number_input("Jumlah Beli", min_value=1)
            tot_t = st.number_input("Total Harga", min_value=0)
            if st.form_submit_button("Simpan Ke MongoDB"):
                koleksi_transaksi.insert_one({
                    "id_transaksi":id_t, "id_pelanggan":id_c_t, 
                    "id_produk":id_p_t, "jumlah_beli":jml_t, "total_harga":tot_t
                })
                st.success("Transaksi berhasil dicatat!")