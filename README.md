# Chatbot dan Dashboard Klasifikasi Kepadatan Penduduk Jawa Barat

Aplikasi **Streamlit** bernama *West Java Smart Province* yang berisi dashboard interaktif dan chatbot untuk membantu perencanaan pembangunan kabupaten/kota di Provinsi Jawa Barat, terutama daerah dengan kepadatan penduduk rendah.

Chatbot memakai **TF-IDF** untuk mengubah pesan pengguna menjadi matriks numerik dan **Support Vector Machine (SVM)** untuk mengklasifikasikan maksud (*intent*) pertanyaan secara otomatis.

## Fitur

**Dashboard**
- Peta sebaran kepadatan penduduk (semua klasifikasi atau klasifikasi tertentu) per tahun, beserta *bar chart*
- Sebaran jumlah penduduk berdasarkan kelompok umur
- Tren kepadatan penduduk, Indeks Pembangunan Manusia (IPM), PDRB atas dasar harga konstan (ADHK) 2013–2023
- Tren angkatan bekerja dan pengangguran 2018–2023
- Rekomendasi sektor lapangan usaha berdasarkan PDRB ADHK 2023

**Chatbot**
- Menjawab sapaan sederhana
- Menampilkan dataset IPM dan angkatan bekerja–pengangguran per daerah
- Menampilkan daftar daerah yang kepadatan penduduknya perlu dikendalikan (klasifikasi *Sangat tinggi* dan *Tinggi* pada tahun terbaru)
- Membuat ringkasan tren pertumbuhan ekonomi, kepadatan penduduk, IPM, dan angkatan bekerja–pengangguran suatu kabupaten/kota

Contoh pertanyaan:
```
Apa yang bisa anda lakukan?
dataset IPM di Kabupaten Kuningan
dataset angkatan bekerja - pengangguran di Kabupaten Kuningan
daftar daerah yang perlu dikendalikan kepadatan penduduk nya berdasarkan data terkini!
summary tentang pertumbuhan ekonomi positif, kepadatan penduduk, indeks pembangunan manusia, dan angkatan bekerja - pengangguran di Kabupaten Kuningan
```

Pada pengujian, chatbot menjawab dengan benar sebesar **55,45%**.

## Isi Repositori

```
.
├── app.py                 # Aplikasi Streamlit (dashboard + chatbot)
├── requirements.txt
└── README.md
```

## Data

Dataset bersumber dari **Open Data Jabar** dan **Badan Pusat Statistik (BPS)**. Dataset tidak disertakan di repo ini. `app.py` membaca file berikut dari folder yang sama:

| File | Isi |
|---|---|
| `kp_longlat3.xlsx` | Kepadatan penduduk beserta koordinat |
| `data_ipm.csv` | Indeks Pembangunan Manusia |
| `data_pdrb_adhb.csv` | PDRB atas dasar harga berlaku |
| `pdrb_adhk_jabar_2013-2023().csv` | PDRB atas dasar harga konstan |
| `data_bekerja_tdkbekerja1.csv` | Angkatan bekerja dan pengangguran |
| `pdrb_adhk_bysektor_fix_2023(a1).csv` | PDRB ADHK per lapangan usaha |
| `data_penduduk_klmpk_umur.csv` | Penduduk menurut kelompok umur |

## Cara Menjalankan

```bash
git clone https://github.com/gabriellaaan/chatbot-dashboard-kepadatan-penduduk-jabar.git
cd chatbot-dashboard-kepadatan-penduduk-jabar
pip install -r requirements.txt
# letakkan ketujuh file data di folder yang sama dengan app.py
streamlit run app.py
```

## Penulis

Gabriella Mustika Anugraheni, Raditio Ananto Hargiyanto
S1 Sains Data, Universitas Logistik dan Bisnis Internasional (ULBI)
Proyek Terintegrasi II, 2025
