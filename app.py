import streamlit as st # untuk web interaktif berbasis python
import random # untuk mengambil data random
from sklearn.feature_extraction.text import TfidfVectorizer #transform teks ke numerik
from sklearn.svm import SVC  # Import SVC untuk Support Vector Machine memprediksi representasi numerik dari patterns terhadap tag mana
from streamlit_option_menu import option_menu # untuk tampilan menu
from pathlib import Path
import pandas as pd
import re #untuk matching string saat pencarian nama karyawan
import plotly.graph_objects as go #untuk membuat visual interaktif
import plotly.express as px #untuk bikin column chart interaktif
#import matplotlib as plt

DATA_DIR = Path(__file__).parent / 'data'
df_kp = pd.read_excel(DATA_DIR / 'kepadatan_penduduk.xlsx')
df_ipm = pd.read_csv(DATA_DIR / 'ipm.csv')
df_pdrb = pd.read_csv(DATA_DIR / 'pdrb_adhb.csv')
df_pdrb1 = pd.read_csv(DATA_DIR / 'pdrb_adhk_2013_2023.csv')
df_emp = pd.read_csv(DATA_DIR / 'angkatan_kerja.csv')
df_sektor_pdrb = pd.read_csv(DATA_DIR / 'pdrb_adhk_sektor_2023.csv')
df_resident = pd.read_csv(DATA_DIR / 'penduduk_kelompok_umur.csv')

intents = [

    {
        "tag": "Salam",
        "patterns": ["Assalamualaikum",'assalamualaikum'],
        "responses": ["Wa'alaikumussalam, ada yang bisa dibantu?","Wa'alaikumussalam, apa yang ingin anda tanyakan?"]
    },

    {
        "tag": "greeting",
        "patterns": ["Hai Chatbot", "Hai","Halo Chatbot","Halo"],
        "responses": ["Halo, apa yang ingin anda tanyakan?","Halo, apa yang ingin anda tanyakan?","Hai, apa yang ingin anda tanyakan?"]
    },

    {
        "tag": "goodbye",
        "patterns": ["Sampai jumpa", "Selamat tinggal"],
        "responses": ["Sampai jumpa kembali", "Sampai juga kamu"]
    },
    {
        "tag": "thanks",
        "patterns": ["Terima kasih atas penjelasannya 😊", "Terima kasih banyak", "Terima kasih ya"],
        "responses": ["Sama-sama 😊", "Senang bisa membantu 😊"]
    },


    {
        "tag": "chatbot_identity",
        "patterns": ["Siapa kamu?", "Siapa anda?"],
        "responses": ["Saya adalah chatbot", "Saya adalah chatbot yang bisa membantu anda"]
    },

    {
        "tag": "chatbot_capability",
        "patterns": ["Apa yang bisa anda lakukan?","Apa tujuan anda?","Apa yang bisa anda kerjakan?"],
        "responses": ["Saya bisa menjawab pertanyaan dan memberikan bantuan tentang informasi seperti berikut ini: \n",
                      "1. Menjawab pertanyaan sapaan sederhana seperti **Hai Chatbot**, **Halo Chatbot!**, dan salam seperti **Assalamualaikum** \n",
                      "2. Menampilkan dataset IPM dan angkatan kerja - pengangguran dengan perintah",
                      "**tampilkan dataset indeks pembangunan manusia di [nama daerah]** atau **tampilkan dataset angkatan bekerja - pengangguran di [nama daerah]** \n"
                      "3. Menampilkan data pada daerah yang kepadatan penduduknya perlu dikendalikan di Jawa Barat dengan perintah",
                      "   **Berikan daftar daerah yang perlu dikendalikan kepadatan penduduk nya berdasarkan data terkini!** \n",
                      "4. Membuat summary tren pertumbuhan ekonomi positif, kepadatan penduduk, indeks pembangunan manusia, dan angkatan bekerja - pengangguran di kota /kabupaten dengan cara",
                      "   **Buatkan summary tentang pertumbuhan ekonomi positif, kepadatan penduduk, indeks pembangunan manusia, dan angkatan bekerja - pengangguran di [nama daerah]** atau",
                      '   **Buatkan kesimpulan tentang pertumbuhan pdrb adhk, kepadatan penduduk, ipm, dan angkatan bekerja - pengangguran di**']
    },

    {
        "tag": "random_input",
        "patterns": ["abcdef","skdjafnoasf","asjfdnkajfiuaf","121uhui***66JHAFHSF"],
        "responses": ["Maaf, saya tidak mengerti apa yang anda maksud"]
    },

    {
        "tag": "failed_tren_mix",
        "patterns": [
                     "summarie tent petubuhan ekonomi positip, kepdtan pendudu, indek pembangun manusa, dan angkatan bekerj - penganggur di",
                     "kesimpula tentan petumbuhan pdrb adhk, kepadatan penduduk, ip, dan angkatan bekerj - pengang di [nama daerah]",
                     "tampilkan datast indek pembangun manusa di [nama daerah]"],
        "responses": ["Maaf, saya tidak mengerti apa yang anda maksud. Terdapat kesalahan penulisan (typo) jadi tolong masukkan kata kunci dengan benar ya 😊"]
    },
    {
        "tag": "get_tren_mix",
        "patterns" : ["summary tentang pertumbuhan ekonomi positif, kepadatan penduduk, indeks pembangunan manusia, dan angkatan bekerja - pengangguran di [nama daerah]",
                      "kesimpulan tentang pertumbuhan pdrb adhk, kepadatan penduduk, ipm, dan angkatan bekerja - pengangguran di [nama daerah]"],
        "responses" : ["Mengambil data untuk daerah terkait"]
    },

    
    {
        "tag": "get_data_ipm_daerah",
        "patterns": ["dataset indeks pembangunan manusia di [nama daerah]",
                     "dataset IPM di [nama daerah]"],
        "responses":["Baiklah, berikut adalah dataset indeks pembangunan manusia yang anda minta"]
    },


    {
        "tag": "get_data_emp_daerah",
        "patterns": ["dataset angkatan bekerja dan pengangguran di [nama daerah]",
                     "dataset angkatan bekerja - pengangguran di [nama daerah]"],
        "responses":["Baiklah, berikut adalah dataset pdrb_adh yang anda minta"]
    },

    {
        "tag": "get_kp_ditekan",
        "patterns": ["daftar daerah yang perlu dikendalikan kepadatan penduduk nya berdasarkan data terkini!",
                     "list wilayah yang perlu dikendalikan kepadatan penduduk nya berdasarkan data terkini!"],
        "responses":["Baiklah, berikut adalah dataset yang anda minta"]
    }
]

# Vectorizer = segmentation, tokenization, stemming, penghitungan skor TF(seberapa sering) dan IDF (seberapa penting)
# Classifier = model prediksi tags mana yang akan keluar berdasarkan pattern nya dengan SVM
vectorizer = TfidfVectorizer()
clf = SVC(kernel='linear', random_state=42)  # Menggunakan kernel linear (dapat disesuaikan)

# Preprocess the data atau perulangan untuk memasukkan setiap nilai pada pattern dan tag
tags = []
patterns = []
for intent in intents:
    for pattern in intent['patterns']:
        tags.append(intent['tag'])
        patterns.append(pattern)

# training the model
# Melakukan pelatihan model
x = vectorizer.fit_transform(patterns)  # Mengubah teks menjadi fitur numerik
y = tags  # Label/tag
# Melatih model SVM dengan data
clf.fit(x, y)

#Fungsi untuk ekstrak kota atau kabupaten
def extract_daerah_tren_mix(input_text):
    # Regex yang menangkap nama dengan satu atau dua kata
    match = re.search(r"(?i)summary tentang pertumbuhan ekonomi positif, kepadatan penduduk, indeks pembangunan manusia, dan angkatan bekerja - pengangguran di ([\w\s]+)|kesimpulan tentang pertumbuhan pdrb adhk, kepadatan penduduk, ipm, dan angkatan bekerja - pengangguran di ([\w\s]+)", input_text)
    if match:
        for i in range(1, 3):
            if match.group(i):
                return match.group(i).strip()  # Mengembalikan daerah dengan spasi dihilangkan di tepi
    return None


#Fungsi untuk ekstrak kota atau kabupaten
def extract_daerah_df_kp(input_text):
    # Regex yang menangkap nama dengan satu atau dua kata
    match = re.search(r"(?i)tampilkan dataset jumlah kepadatan penduduk di ([\w\s]+)|dataset jumlah kepadatan penduduk di ([\w\s]+) ", input_text)
    if match:
        for i in range(1, 2):
            if match.group(i):
                return match.group(i).strip()  # Mengembalikan daerah dengan spasi dihilangkan di tepi
    return None

def extract_daerah_df_ipm(input_text):
    # Regex yang menangkap nama dengan satu atau dua kata
    match = re.search(r"(?i)dataset indeks pembangunan manusia di ([\w\s]+)|dataset IPM di ([\w\s]+) ", input_text)
    if match:
        for i in range(1, 3):
            if match.group(i):
                return match.group(i).strip()  # Mengembalikan daerah dengan spasi dihilangkan di tepi
    return None

def extract_daerah_df_pdrb(input_text):
    #Regex yang menangkap kalimat dengan satu atau dua kata
    match = re.search(r"(?i)dataset produk domestik regional bruto atas dasar harga berlaku di ([\w\s]+)",input_text)
    if match:
        for i in range(1,2):
            if match.group(i):
                return match.group(i).strip() #Mengembalikan kalimat dengan spasi dihilangkan di tepi
    return None

def extract_daerah_df_emp(input_text):
    #Regex yang menangkap kalimat dengan satu atau dua kata
    match = re.search(r"(?i)dataset angkatan bekerja dan pengangguran di ([\w\s]+)|dataset angkatan bekerja - pengangguran di ([\w\s]+)",input_text)
    if match:
        for i in range(1,3):
            if match.group(i):
                return match.group(i).strip() #Mengembalikan kalimat dengan spasi dihilangkan di tepi
    return None


#fungsi untuk segment skor performance dan potential
def chatbot(input_text):
    input_text_transformed = vectorizer.transform([input_text])
    tag = clf.predict(input_text_transformed)[0]
    
    # Kumpulkan semua tag dari intents
    available_tags = [intent['tag'] for intent in intents]
    
    # Jika tag hasil prediksi ada di available_tags, proses responsnya
    if tag in available_tags:
        # Cek apakah intent adalah untuk mendapatkan informasi karyawan
        if tag == "get_head_employee":
            return df_kp.head()
            
        elif tag == "get_tren_mix":
            daerah_mix = extract_daerah_tren_mix(input_text)
            #kp_longlat3
            match_daerah_kp = df_kp[df_kp['nama_kabupaten_kota'].str.strip().str.lower().eq(daerah_mix.strip().lower())]
            #ipm
            match_daerah_ipm = df_ipm[df_ipm['nama_kabupaten_kota'].str.strip().str.lower().eq(daerah_mix.strip().lower())]
            #pdrb adhb
            #match_daerah_pdrb = df_pdrb[df_pdrb['nama_kabupaten_kota'].str.contains(daerah_mix,case=False, na=False)]
            #pdrb adhk
            match_daerah_pdrb1 = df_pdrb1[df_pdrb1['nama_kabupaten_kota'].str.strip().str.lower().eq(daerah_mix.strip().lower())]
            #df_emp bekerja
            match_daerah_emp = df_emp[df_emp['nama_kabupaten_kota'].str.strip().str.lower().eq(daerah_mix.strip().lower())]
            #df_pdrb_sektor
            match_daerah_sektor = df_sektor_pdrb[df_sektor_pdrb['nama_kabupaten_kota'].str.strip().str.lower().eq(daerah_mix.strip().lower())]
            
            if any([not match_daerah_kp.empty, not match_daerah_ipm.empty, not match_daerah_pdrb1.empty,not match_daerah_emp.empty]):
                
                #pdrb adhk
                fig_pdrb_adhk = px.line(
                match_daerah_pdrb1,
                x='tahun',
                y='pdrb_adhk',
                title=f'Tren PDRB ADHK {daerah_mix}',
                markers=True
                )
                st.plotly_chart(fig_pdrb_adhk)
                st.write(f'Tren produk domestik regional bruto atas dasar harga (PDRB ADHK) yang cenderung naik menandakan pertumbuhan ekonomi positif di {daerah_mix}')
                
                #bikin bar chart sektor pdrb_adhk
                # Urutkan berdasarkan nilai secara descending
                df_bar_sektor = match_daerah_sektor.sort_values(by='pdrb_adhk_int', ascending=True)

                # Menambahkan kolom 'Warna' untuk memberi warna khusus pada nilai terbesar
                max_sektor = df_bar_sektor['pdrb_adhk_int'].max()
                kategori_max_sektor = df_bar_sektor[df_bar_sektor['pdrb_adhk_int'] == max_sektor]['lapangan usaha'].iloc[0]

                df_bar_sektor['Warna'] = df_bar_sektor['pdrb_adhk_int'].apply(lambda x: 'red' if x == max_sektor else 'blue')

                # Membuat horizontal bar chart dengan warna berdasarkan kolom 'Warna'
                fig_bar_sektor = px.bar(df_bar_sektor, x='pdrb_adhk_int', y='lapangan usaha', orientation='h',
                            color='Warna',
                            color_discrete_map={'aa': 'red', 'blue': 'lightblue'},  # Peta warna
                            hover_data={'pdrb_adhk': True},
                            title=f"Rekomendasi Sektor Lapangan Usaha di {daerah_mix} Berdasarkan Tahun 2023")
                
                fig_bar_sektor.update_layout(showlegend=False)
                # Menampilkan chart
                st.plotly_chart(fig_bar_sektor)
                st.write(f'Sektor **{kategori_max_sektor}** merupakan nilai produk domestik regional bruto atas dasar harga konstan tertinggi di {daerah_mix} dan menjadi sektor yang berpotensi paling menguntungkan untuk investor danai.')

                #df untuk sektor lapangan usaha
                df_bar_sektor_summary = df_bar_sektor.drop(columns=df_bar_sektor.columns[-1])
                st.subheader(f'Data Rekomendasi Sektor Lapangan Usaha {daerah_mix}')
                st.dataframe(df_bar_sektor_summary)

                #kp
                fig_kp = px.line(
                match_daerah_kp,
                x='tahun',
                y='kepadatan_penduduk',
                title=f'Tren Kepadatan Penduduk {daerah_mix}',
                markers=True,
                hover_data={'klasifikasi_kepadatan_penduduk': True} 
                )
                st.plotly_chart(fig_kp)
                #st.write("Tren Kepadatan Penduduk ")
                #ipm
                fig_ipm = px.line(
                match_daerah_ipm,
                x='tahun',
                y='indeks_pembangunan_manusia',
                title=f'Tren Indeks Pembangunan Manusia {daerah_mix}',
                markers=True,
                hover_data={'klasifikasi_ipm': True} 
                )
                st.plotly_chart(fig_ipm)
                st.write(f'Tren indeks pembangunan manusia yang cenderung naik menandakan peningkatan kualitas hidup masyarakat di {daerah_mix}')
                st.write("Notes: **Rata-rata IPM** Kota/Kabupaten di Jawa Barat **sebesar 72,45**")
                #angkatan bekerja
                fig_pdrb_emp1 = px.line(
                match_daerah_emp,
                x='tahun',
                y='angkatan_bekerja',
                title=f'Tren Angkatan Bekerja {daerah_mix}',
                markers=True
                )
                st.plotly_chart(fig_pdrb_emp1)
                #angkatan pengangguran
                fig_pdrb_emp2 = px.line(
                match_daerah_emp,
                x='tahun',
                y='angkatan_pengangguran',
                title=f'Tren Angkatan Pengangguran {daerah_mix}',
                markers=True
                )
                st.plotly_chart(fig_pdrb_emp2)

                
            else:
                return f"Tidak ditemukan data gabungan yang anda maksud untuk daerah '{daerah_mix}'."
        
        elif tag == "get_kp_ditekan":
            #daerah_kp_ditekan = extract_daerah_kp_ditekan(input_text)
            max_kp = df_kp['tahun'].max()
            filter_kp_ditekan = df_kp[(df_kp['klasifikasi_kepadatan_penduduk'].isin(['Sangat tinggi', 'Tinggi']))&
                                      (df_kp['tahun']== max_kp)]
            filter_kp_ditekan = filter_kp_ditekan[['nama_kabupaten_kota',
                                            'kepadatan_penduduk','klasifikasi_kepadatan_penduduk','tahun']].sort_values(
                                                             by='kepadatan_penduduk',ascending=False
                                                         )
            #filter_kp_ditekan.drop_duplicates()
            return filter_kp_ditekan
    
        elif tag == "get_data_daerah":
            daerah_df = extract_daerah_df_kp(input_text)
            match_daerah_df = df_kp[df_kp['nama_kabupaten_kota'].str.contains(daerah_df,case=False, na=False)]
            return match_daerah_df
        
        elif tag == "get_data_ipm_daerah":
            df_ipm_daerah = extract_daerah_df_ipm(input_text)
            match_df_ipm = df_ipm[df_ipm['nama_kabupaten_kota'].str.contains(df_ipm_daerah, case=False, na=False)]
            return match_df_ipm
        
        elif tag == "get_data_pdrb_daerah":
            nama_daerah_pdrb = extract_daerah_df_pdrb(input_text)
            match_df_pdrb = df_pdrb[df_pdrb['nama_kabupaten_kota'].str.contains(nama_daerah_pdrb,case=False,na=False)]
            return match_df_pdrb
        
        elif tag == "get_data_emp_daerah":
            nama_daerah_emp = extract_daerah_df_emp(input_text)
            match_df_emp = df_emp[df_emp['nama_kabupaten_kota'].str.contains(nama_daerah_emp,case=False,na=False)]
            return match_df_emp
        

        elif tag == 'get_head_employee':
            return df_kp()
        else:
            # Proses intent yang umum seperti greeting, thanks, dll.
            for intent in intents:
                if intent['tag'] == tag:
                    # Jangan ubah bagian ini
                    if tag in [
                         
                        "chatbot_capability", "manfaat_kepadatan_penduduk"
                    ]:
                        return "\n".join(intent['responses'])  # Gabungkan semua respons dengan newline
                    else:
                        return random.choice(intent['responses'])

        # Jika tag tidak ditemukan dalam intents, berikan respons default
        return ''
    else:
        # Jika tag tidak ditemukan dalam intents, berikan respons default
        return ''
                         
# Menginisialisasi daftar history pesan user
if "messages" not in st.session_state:
    st.session_state.messages = []
        
#kode untuk menampilkan sidebar menu utama, input dari user, dan jawaban yang relevan        
with st.sidebar:
    selected = option_menu(
        menu_title= 'West Java Smart Province',
        options= ['Dashboard','Tanya Chatbot'],
        icons= ['bar-chart','chat'],
        menu_icon= 'robot',
        default_index=0
    )
#if Dashboard
if (selected == 'Dashboard'):
    
    st.subheader("🏯 Dashboard West Java Smart Province")
    col1, col2, col3, col4 = st.columns(4)

    # col1.metric(label="Category A", value="100", delta="-11")
    # col2.metric(label="Category B", value="200", delta="+11")
    # col3.metric(label="Category C", value="122", delta="+20")
    # col4.metric(label="Category D", value="100", delta="-10")

    with st.expander("-- **Klik disini** untuk Lihat Peta Sebaran Kepadatan Penduduk Secara Keseluruhan / Beberapa Klasifikasi 📍--", expanded=False):
        st.subheader('Berdasarkan Keseluruhan Klasifikasi Kepadatan Penduduk')
        val_thn1 = df_kp['tahun'].unique()
        filter_thn1 = st.selectbox("Pilih tahun",val_thn1)
        df_kp_thn = df_kp.loc[df_kp['tahun']== filter_thn1]
        fig = px.scatter_mapbox(
            df_kp_thn,
            lat="latitude",
            lon="longitude",
            size="kepadatan_penduduk",
            color="klasifikasi_kepadatan_penduduk",  # Gunakan kolom klasifikasi sebagai legend
            text="nama_kabupaten_kota",
            category_orders={"klasifikasi_kepadatan_penduduk": ["Sangat tinggi", "Tinggi", "Sedang", "Rendah", "Sangat Rendah"]},  # Urutan legend
            color_discrete_sequence=px.colors.sequential.Reds[::-1],  # Gradasi warna merah (dibalik agar lebih intuitif)
            title="Sebaran Kepadatan Penduduk Berdasarkan Seluruh Klasifikasi",
            zoom=4,  # Level zoom
            height=600
        )

        # Menambahkan style map
        fig.update_layout(mapbox_style="carto-positron")

        #sebaran horizontal bar chart
        # Membuat horizontal bar chart dengan warna berdasarkan kolom 'Warna'
        df_kp_tahun_sort = df_kp.sort_values(by='kepadatan_penduduk',ascending=True)

        fig_bar_kp = px.bar(df_kp_tahun_sort, x='kepadatan_penduduk', y='nama_kabupaten_kota', orientation='h',
                            hover_data={'klasifikasi_kepadatan_penduduk': True},
                            title=f"Bar Chart Sebaran Kepadatan Penduduk Berdasarkan Tahun {filter_thn1}")

        # # Menampilkan bar chart
        # st.plotly_chart(fig_bar_kp)

        # Menampilkan peta dalam expander
        st.plotly_chart(fig, use_container_width=True)

        # Menampilkan bar chart
        st.plotly_chart(fig_bar_kp)

        #Subehedaer dataframe peta
        st.subheader('Berikut data keseluruhan klasifikasi kepadatan penduduk berdasarkan di atas')
        st.dataframe(df_kp_thn) 


    #with col1:
        st.subheader('Berdasarkan Klasifikasi Kepadatan Penduduk Tertentu')
        val_thn = df_kp['tahun'].unique()
        filter_thn = st.selectbox("Pilih Tahun",val_thn)

        #with col2:
            #kls_kp_all = ['Sangat tinggi','Tinggi','Sedang','Rendah','Sangat rendah','Default']
        kls_kp = df_kp['klasifikasi_kepadatan_penduduk'].unique()
        filter_kls_kp = st.selectbox("Pilih Jenis Klasifikasi", kls_kp)
        
        #st.dataframe(df_kp)
        df_kp_thn_kls = df_kp.loc[(df_kp['tahun']== filter_thn)& (df_kp['klasifikasi_kepadatan_penduduk']==filter_kls_kp)]
        #st.subheader("Sebaran Kepadatan Penduduk")
        fig = px.scatter_mapbox(
            df_kp_thn_kls,
            lat="latitude",
            lon="longitude",
            size="kepadatan_penduduk",
            color="klasifikasi_kepadatan_penduduk",  # Gunakan kolom klasifikasi sebagai legend
            text="nama_kabupaten_kota",
            #category_orders={"klasifikasi_kepadatan_penduduk": ["Sangat rendah", "Rendah", "Sedang", "Tinggi", "Sangat tinggi"]},  # Urutan legend
            category_orders={"klasifikasi_kepadatan_penduduk": ["Sangat tinggi", "Tinggi", "Sedang", "Rendah", "Sangat Rendah"]},  # Urutan legend
            color_discrete_sequence=px.colors.sequential.Reds[::-1],  # Gradasi warna merah (dibalik agar lebih intuitif)
            title="Sebaran Kepadatan Penduduk Berdasarkan Klasifikasi Tertentu",
            zoom=4,  # Level zoom
            height=600
        )

        # Menambahkan style map
        fig.update_layout(mapbox_style="carto-positron")

        # Menampilkan peta
        st.plotly_chart(fig, use_container_width=True)

        # Membuat horizontal bar chart dengan warna berdasarkan kolom 'Warna'
        df_kp_tahun_kls_sort = df_kp_thn_kls.sort_values(by='kepadatan_penduduk',ascending=True)

        fig_bar_kp_kls = px.bar(df_kp_tahun_kls_sort, x='kepadatan_penduduk', y='nama_kabupaten_kota', orientation='h',
                            hover_data={'klasifikasi_kepadatan_penduduk': True},
                            title=f"Bar Chart Sebaran Kepadatan Penduduk Berdasarkan Tahun {filter_thn}")
        st.plotly_chart(fig_bar_kp_kls)
        
        #Subehedaer dataframe peta
        st.subheader('Berikut data beberapa klasifikasi kepadatan penduduk berdasarkan di atas')
        st.dataframe(df_kp_thn_kls) 
    #bagian sebaran penduduk (dewasa, lansia, dll)
    #with col1:
    
    st.subheader('Sebaran Jumlah Penduduk Berdasarkan Klasifikasi Umur')
    #filter tahun
    res_thn = df_resident['tahun'].unique()
    filter_thn_res = st.selectbox("Pilih Tahun.",res_thn)

    #filter daerah
    res_region = df_resident['nama_kabupaten_kota'].unique()
    filter_region_res = st.selectbox("Pilih Kota/Kab",res_region)
    
    df_fil_res = df_resident.loc[(df_resident['tahun']==filter_thn_res)&
                                 (df_resident['nama_kabupaten_kota']==filter_region_res)]
    #groupby
    df1_a = df_fil_res.groupby(["kode_kabupaten_kota","nama_kabupaten_kota", "klasifikasi_umur"])["jumlah_penduduk"].sum().reset_index()
    
    #bar chart
    df_sorted_res = df1_a.sort_values(by='jumlah_penduduk', ascending=False)

    # Membuat horizontal bar chart dengan warna berdasarkan kolom 'Warna'
    fig_res_fil = px.bar(df_sorted_res, x='klasifikasi_umur', y='jumlah_penduduk', orientation='v',
                
                title=f"Sebaran Jumlah Penduduk Berdasarkan Klasifikasi Umur Pada {filter_region_res}")
    st.plotly_chart(fig_res_fil)
    #st.write(f"Bayi-balita: 00-04| Anak-anak:04-09| Remaja Awal:10-14| Remaja Akhir:15-19| Dewasa: 20-59| Lansia: >60")
    st.write('Notes:')
    st.write(f"Dewasa: 20-59 thn| Anak-anak:04-09 thn| Remaja Awal:10-14 thn| Bayi-balita: 00-04 (bln/thn| Remaja Akhir:15-19 thn | Lansia: >60 thn")

    #tampili df region filter
    with st.expander('--Klik disini jika ingin lihat data berdasarkan bar chart di atas--'):
         st.dataframe(df_sorted_res)
    # Menampilkan chart
    #fig.show()


    #bagain kp
    st.subheader('Linear Tren Kepadatan Penduduk 2013-2023')
    val_daerah_kp = df_kp['nama_kabupaten_kota'].unique()
    filter_daerah_kp = st.selectbox("Pilih Kota/Kab.",val_daerah_kp)
    
    df_tren_kp = df_kp.loc[df_kp['nama_kabupaten_kota']==filter_daerah_kp]
    
    fig_tren_kp = px.line(
                    df_tren_kp,
                x='tahun',
                y='kepadatan_penduduk',
                title=f'Tren Kepadatan Penduduk {filter_daerah_kp}',
                markers=True,
                hover_data={'klasifikasi_kepadatan_penduduk': True}
                )
    st.plotly_chart(fig_tren_kp)

    with st.expander('--Klik disini jika ingin lihat data berdasarkan tren di atas --'):
         st.dataframe(df_tren_kp)
    #bagian ipm
    st.subheader('Linear Tren Indeks Pembangunan Manusia 2013-2023')
    val_daerah_ipm = df_ipm['nama_kabupaten_kota'].unique()
    filter_daerah_ipm = st.selectbox("Pilih .Kota/Kab",val_daerah_ipm)
    
    df_tren_ipm = df_ipm.loc[df_ipm['nama_kabupaten_kota']==filter_daerah_ipm]
    
    fig_tren_ipm = px.line(
                    df_tren_ipm,
                x='tahun',
                y='indeks_pembangunan_manusia',
                title=f'Tren PDRB ADHK {filter_daerah_ipm}',
                markers=True,
                hover_data= {'klasifikasi_ipm':True}
                )
    st.plotly_chart(fig_tren_ipm)
    with st.expander('--Klik disini jika ingin lihat data berdasarkan tren di atas --'):
         st.dataframe(df_tren_ipm)
    
    #bagian pdrb_adhk
    st.subheader('Linear Tren PDRB ADHK 2013-2023')
    val_daerah_adhk = df_pdrb1['nama_kabupaten_kota'].unique()
    filter_daerah_adhk = st.selectbox("Pilih .Kota/Kab.",val_daerah_adhk)
    
    df_tren_adhk = df_pdrb1.loc[df_pdrb1['nama_kabupaten_kota']==filter_daerah_adhk]
    
    fig_tren_adhk = px.line(
                    df_tren_adhk,
                x='tahun',
                y='pdrb_adhk',
                title=f'Tren PDRB ADHK {filter_daerah_adhk}',
                markers=True
                )
    st.plotly_chart(fig_tren_adhk)

    with st.expander('--Klik disini jika ingin lihat data berdasarkan tren di atas --'):
         st.dataframe(df_tren_adhk)

    #bagian sekor adhk
    st.subheader('Rekomendasi Sektor Lapangan Usaha Kepadatan Penduduk Rendah Berdasarkan Tahun 2023')
    val_daerah_spdrb = df_sektor_pdrb['nama_kabupaten_kota'].unique()
    filter_daerah_spdrb = st.selectbox("Pilih Kota/Kab",val_daerah_spdrb)
    df_spdrb = df_sektor_pdrb.loc[df_sektor_pdrb['nama_kabupaten_kota']==filter_daerah_spdrb]


    # Urutkan berdasarkan nilai secara descending
    df_bar_sektor1 = df_spdrb.sort_values(by='pdrb_adhk_int', ascending=True)

    # Menambahkan kolom 'Warna' untuk memberi warna khusus pada nilai terbesar
    #df_bar_sektor['Warna'] = df_bar_sektor['pdrb_adhk'].apply(lambda x: 'red' if x == df_bar_sektor['pdrb_adhk'].max() else 'blue')
    # Membuat horizontal bar chart dengan warna berdasarkan kolom 'Warna'
    fig_bar_sektor = px.bar(df_bar_sektor1, x='pdrb_adhk_int', y='lapangan usaha', orientation='h',
                    hover_data={'pdrb_adhk': True},title=f"Rekomendasi Sektor Lapangan Usaha di {filter_daerah_spdrb} Yang Menguntungkan Untuk Investor")

    # Menampilkan chart
    st.plotly_chart(fig_bar_sektor)
    
    #df untuk sektor lapangan usaha
    df_spdrb1 = df_spdrb.drop(columns=df_spdrb.columns[-1])
    with st.expander('--Klik disini jika ingin lihat data rekomendasi sektor lapangan usaha di atas --'):
         #st.dataframe(df_tren_kp)
        st.subheader(f'Data Rekomendasi Sektor Lapangan Usaha {filter_daerah_spdrb}')
        st.dataframe(df_spdrb1)

    #bagian bekerja
    st.subheader('Linear Tren Angkatan Bekerja 2018-2023')
    val_daerah_emp = df_emp['nama_kabupaten_kota'].unique()
    filter_daerah_emp = st.selectbox("Pilih Kota/Kab",val_daerah_emp)
    
    df_tren_emp = df_emp.loc[df_emp['nama_kabupaten_kota']==filter_daerah_emp]
    
    fig_tren_emp = px.line(
                    df_tren_emp,
                x='tahun',
                y='angkatan_bekerja',
                title=f'Tren Angkatan Bekerja {filter_daerah_emp}',
                markers=True
                )
    st.plotly_chart(fig_tren_emp)
    with st.expander('--Klik disini jika ingin lihat data berdasarkan tren di atas --'):
         st.dataframe(df_tren_emp)

    #bagian pengangguan
    st.subheader('Linear Tren Angkatan Pengangguran 2018-2023')
    val_daerah_emp = df_emp['nama_kabupaten_kota'].unique()
    filter_daerah_emp = st.selectbox("Pilih Kota/Kab..",val_daerah_emp)
    
    df_tren_emp = df_emp.loc[df_emp['nama_kabupaten_kota']==filter_daerah_emp]
    
    fig_tren_emp = px.line(
                    df_tren_emp,
                x='tahun',
                y='angkatan_pengangguran',
                title=f'Tren Angkatan Pengangguran {filter_daerah_emp}',
                markers=True
                )
    st.plotly_chart(fig_tren_emp)
    with st.expander('--Klik disini jika ingin lihat data berdasarkan tren di atas --'):
         st.dataframe(df_tren_emp)


#if Tanya Kabot
if (selected == 'Tanya Chatbot'):
    def main():
        st.header("💬 **Chatbot Kepadatan Penduduk**")
        st.write(" Selamat datang di Chatbot. Silahkan tanyakan **Apa yang bisa anda kerjakan?** untuk mengetahui kapabilitas Chatbot🤗")
        #st.image('fitur_emp.jpg')
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        prompt = st.chat_input('Silahkan tanya disini')
        if prompt:
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                message_placeholder = st.empty()
                full_response = chatbot(prompt)
                
                # Inisialisasi full_response_text sebagai string kosong
                full_response_text = ""

                # Cek apakah full_response adalah dataframe
                if isinstance(full_response, pd.DataFrame):
                    if full_response.equals(df_kp.head()):  # Jika head dari dataframe
                        st.dataframe(full_response)
                        full_response_text = "Berikut adalah data head yang anda minta"
                    
                    else:
                        st.dataframe(full_response)
                        full_response_text = "Berikut adalah data yang anda minta"
                   
                else:
                    full_response_text = full_response  # Ini adalah jawaban teks dari chatbot
                    #return st.plotly_chart(fig)
                message_placeholder.markdown(full_response_text)

            # Simpan respons chatbot ke dalam sesi
            st.session_state.messages.append({"role": "assistant", "content": full_response_text})

    if __name__ == '__main__':
        main()
