import streamlit as st
import pandas as pd
from pymongo import MongoClient
from bson.objectid import ObjectId

# --- KONEKSI DATABASE ---
@st.cache_resource
def init_connection():
    return MongoClient("mongodb://localhost:27017/")

client = init_connection()
db = client["akademik"]

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title="Sistem Akademik Mongod", layout="wide")

st.title("🎓 Sistem Informasi Akademik (Full CRUD)")
st.markdown("---")

# --- SIDEBAR NAVIGASI ---
menu = st.sidebar.selectbox("Pilih Menu", ["Mahasiswa", "Dosen", "Mata Kuliah", "Kelas", "Jadwal"])

# --- 1. MENU MAHASISWA ---
if menu == "Mahasiswa":
    st.header("📋 Manajemen Data Mahasiswa")
    tab1, tab2, tab3 = st.tabs(["Lihat Data", "Tambah Mahasiswa", "Update/Hapus"])

    with tab1:
        data = list(db.mahasiswa.find())
        if data:
            df = pd.DataFrame(data)
            df['_id'] = df['_id'].astype(str)
            st.dataframe(df, use_container_width=True)
        else: st.info("Data kosong.")

    with tab2:
        with st.form("add_mhs"):
            nim = st.text_input("NIM")
            nama = st.text_input("Nama")
            jurusan = st.text_input("Jurusan")
            angkatan = st.number_input("Angkatan", min_value=2020, max_value=2026)
            if st.form_submit_button("Simpan"):
                db.mahasiswa.insert_one({"nim": nim, "nama": nama, "jurusan": jurusan, "angkatan": angkatan})
                st.success("Berhasil disimpan!"); st.rerun()

    with tab3:
        list_nim = [m['nim'] for m in db.mahasiswa.find()]
        if list_nim:
            pilih = st.selectbox("Pilih NIM", list_nim)
            mhs = db.mahasiswa.find_one({"nim": pilih}) # Perbaikan: find_one
            if st.button("Hapus Mahasiswa"):
                db.mahasiswa.delete_one({"nim": pilih})
                st.warning("Terhapus!"); st.rerun()

# --- 2. MENU DOSEN ---
elif menu == "Dosen":
    st.header("👨‍🏫 Manajemen Data Dosen")
    tab1, tab2 = st.tabs(["Lihat Dosen", "Tambah Dosen"])
    
    with tab1:
        data = list(db.dosen.find())
        if data:
            df = pd.DataFrame(data)
            # FIX: Ubah list/array menjadi string agar tidak error pyarrow
            if 'spesialisasi' in df.columns:
                df['spesialisasi'] = df['spesialisasi'].apply(lambda x: ", ".join(x) if isinstance(x, list) else x)
            
            st.table(df.drop(columns=['_id']))
        else:
            st.info("Data dosen kosong.")
    
    with tab2:
        with st.form("add_dosen"):
            nidn = st.text_input("NIDN")
            nama = st.text_input("Nama Dosen")
            # Kita simpan sebagai string saja agar seragam
            bidang = st.text_input("Bidang Spesialisasi") 
            if st.form_submit_button("Simpan Dosen"):
                if nidn and nama:
                    db.dosen.insert_one({
                        "nidn": nidn, 
                        "nama": nama, 
                        "spesialisasi": bidang  # Tersimpan sebagai String
                    })
                    st.success("Dosen berhasil ditambah!")
                    st.rerun()

# --- 3. MENU MATA KULIAH ---
elif menu == "Mata Kuliah":
    st.header("📚 Manajemen Mata Kuliah")
    tab1, tab2 = st.tabs(["Lihat MK", "Tambah MK"])
    
    with tab1:
        data = list(db.matakuliah.find())
        if data: st.table(pd.DataFrame(data).drop(columns=['_id']))

    with tab2:
        with st.form("add_mk"):
            kode = st.text_input("Kode MK")
            nama = st.text_input("Nama MK")
            sks = st.number_input("SKS", min_value=1, max_value=6)
            if st.form_submit_button("Simpan MK"):
                db.matakuliah.insert_one({"kode_mk": kode, "nama_mk": nama, "sks": sks})
                st.rerun()

# --- 4. MENU KELAS ---
elif menu == "Kelas":
    st.header("🏫 Manajemen Data Kelas")
    tab1, tab2 = st.tabs(["Lihat Kelas", "Tambah Kelas"])
    
    with tab1:
        # Aggregate untuk join data MK dan Dosen
        pipeline = [
            {"$lookup": {"from": "matakuliah", "localField": "matakuliah_id", "foreignField": "_id", "as": "mk"}},
            {"$lookup": {"from": "dosen", "localField": "dosen_id", "foreignField": "_id", "as": "dsn"}},
            {"$unwind": "$mk"}, {"$unwind": "$dsn"},
            {"$project": {"ID Kelas": "$id_kelas", "Mata Kuliah": "$mk.nama_mk", "Dosen": "$dsn.nama", "Kapasitas": "$kapasitas"}}
        ]
        data_kelas = list(db.kelas.aggregate(pipeline))
        if data_kelas: st.table(data_kelas)
        else: st.info("Data kelas kosong.")

    with tab2:
        with st.form("add_kelas"):
            id_kls = st.text_input("ID Kelas (KLS-01)")
            # Ambil pilihan dari koleksi lain
            mk_opts = {m['nama_mk']: m['_id'] for m in db.matakuliah.find()}
            dsn_opts = {d['nama']: d['_id'] for d in db.dosen.find()}
            
            pilih_mk = st.selectbox("Pilih MK", list(mk_opts.keys())) if mk_opts else None
            pilih_dsn = st.selectbox("Pilih Dosen", list(dsn_opts.keys())) if dsn_opts else None
            kapasitas = st.number_input("Kapasitas", 1, 100)
            
            if st.form_submit_button("Buat Kelas"):
                if pilih_mk and pilih_dsn:
                    db.kelas.insert_one({
                        "id_kelas": id_kls,
                        "matakuliah_id": mk_opts[pilih_mk],
                        "dosen_id": dsn_opts[pilih_dsn],
                        "kapasitas": kapasitas
                    })
                    st.success("Kelas Dibuat!"); st.rerun()

# --- 5. MENU JADWAL ---
elif menu == "Jadwal":
    st.header("📅 Manajemen Jadwal Perkuliahan")
    tab1, tab2 = st.tabs(["Lihat Jadwal", "Atur Jadwal"])

    with tab1:
        # Join Jadwal ke Kelas untuk info lengkap
        pipeline = [
            {"$lookup": {"from": "kelas", "localField": "kelas_id", "foreignField": "_id", "as": "kls"}},
            {"$unwind": "$kls"},
            {"$project": {"Kelas": "$kls.id_kelas", "Hari": "$hari", "Jam": "$jam_mulai", "Ruang": "$ruangan"}}
        ]
        data_jdwl = list(db.jadwal.aggregate(pipeline))
        if data_jdwl: st.table(data_jdwl)
        else: st.info("Jadwal kosong.")

    with tab2:
        with st.form("add_jadwal"):
            kls_opts = {k['id_kelas']: k['_id'] for k in db.kelas.find()}
            pilih_kls = st.selectbox("Pilih Kelas", list(kls_opts.keys())) if kls_opts else None
            hari = st.selectbox("Hari", ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"])
            jam = st.text_input("Jam (Contoh 08:00)")
            ruang = st.text_input("Ruangan")
            
            if st.form_submit_button("Simpan Jadwal"):
                if pilih_kls:
                    db.jadwal.insert_one({
                        "kelas_id": kls_opts[pilih_kls],
                        "hari": hari,
                        "jam_mulai": jam,
                        "ruangan": ruang
                    })
                    st.success("Jadwal Disimpan!"); st.rerun()