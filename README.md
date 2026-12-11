# CassavaCare – Sistem Deteksi Penyakit Daun Singkong

CassavaCare merupakan aplikasi berbasis web yang dikembangkan untuk membantu mengenali penyakit pada tanaman singkong (*cassava*) melalui citra daun menggunakan metode *Convolutional Neural Network* (CNN).

Aplikasi ini memungkinkan pengguna mengunggah gambar daun singkong untuk diproses oleh sistem. Hasil pengembangan diarahkan untuk membantu proses identifikasi penyakit serta memberikan informasi mengenai penyakit yang menyerang tanaman singkong.

Proyek ini dikembangkan untuk memenuhi tugas mata kuliah **Rekayasa Perangkat Lunak (RPL), Kelompok 7**.

![Status](https://img.shields.io/badge/status-in%20development-yellow)
![Backend](https://img.shields.io/badge/backend-Flask-blue)
![Database](https://img.shields.io/badge/database-SQLite-lightgrey)
![Model](https://img.shields.io/badge/model-CNN%20%2F%20MobileNetV2-green)

---

## 📖 Daftar Isi

- [Latar Belakang](#latar-belakang)
- [Tujuan Pengembangan](#tujuan-pengembangan)
- [Fitur Aplikasi](#fitur-aplikasi)
- [Kategori Penyakit](#kategori-penyakit)
- [Teknologi yang Digunakan](#teknologi-yang-digunakan)
- [Dataset](#dataset)
- [Struktur Repository](#struktur-repository)
- [Cara Menjalankan Aplikasi](#cara-menjalankan-aplikasi)
- [Status Pengembangan](#status-pengembangan)
- [Anggota Tim](#anggota-tim)
- [Lisensi](#lisensi)

---

## Latar Belakang

Tanaman singkong merupakan salah satu tanaman pangan yang memiliki manfaat penting bagi masyarakat. Namun, produktivitas tanaman singkong dapat terganggu oleh berbagai penyakit yang menyerang bagian daun.

Identifikasi penyakit secara manual terkadang membutuhkan pengetahuan khusus karena beberapa penyakit memiliki gejala visual yang hampir serupa.

Oleh karena itu, CassavaCare dikembangkan sebagai aplikasi berbasis web yang memanfaatkan teknologi pengolahan citra dan metode CNN untuk membantu proses identifikasi penyakit daun singkong secara lebih praktis.

Dengan adanya aplikasi ini, pengguna diharapkan dapat memperoleh informasi awal mengenai kondisi daun singkong melalui gambar yang diunggah.

---

## Tujuan Pengembangan

1. Mengembangkan aplikasi berbasis web untuk membantu identifikasi penyakit daun singkong.
2. Menerapkan metode *Convolutional Neural Network* (CNN) dalam klasifikasi citra daun.
3. Menyediakan informasi mengenai jenis penyakit pada tanaman singkong.
4. Menyediakan riwayat unggahan gambar untuk membantu pengguna melihat aktivitas deteksi.
5. Mengembangkan antarmuka yang mudah digunakan melalui komputer maupun perangkat mobile.

---

## Fitur Aplikasi

Fitur yang telah dikembangkan dan sedang disempurnakan dalam CassavaCare meliputi:

| Fitur | Deskripsi |
|---|---|
| Dashboard | Halaman utama yang menampilkan informasi dan navigasi aplikasi. |
| Deteksi Penyakit | Halaman untuk mengunggah gambar daun singkong. |
| Validasi Gambar | Memeriksa gambar yang diunggah sebelum diproses lebih lanjut. |
| Riwayat | Menyimpan dan menampilkan riwayat unggahan gambar. |
| Informasi Penyakit | Menyediakan informasi mengenai kategori penyakit daun singkong. |
| Statistik Deteksi | Bagian pengembangan untuk menyajikan statistik aktivitas deteksi. |
| Rekomendasi Penanganan | Bagian pengembangan untuk memberikan informasi penanganan penyakit. |

**Catatan:** Klasifikasi menggunakan model CNN dan integrasi hasil prediksi masih dalam tahap pengembangan.

---

## Kategori Penyakit

Dataset yang digunakan mencakup lima kategori klasifikasi daun singkong:

| Label | Kategori Penyakit |
|---|---|
| 0 | CBB – Cassava Bacterial Blight |
| 1 | CBSD – Cassava Brown Streak Disease |
| 2 | CGM – Cassava Green Mottle |
| 3 | CMD – Cassava Mosaic Disease |
| 4 | Healthy – Daun Sehat |

---

## Teknologi yang Digunakan

| Komponen | Teknologi |
|---|---|
| Bahasa Pemrograman | Python |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| Metode Klasifikasi | Convolutional Neural Network (CNN) |
| Arsitektur Model | MobileNetV2 |
| Editor Kode | Visual Studio Code |
| Version Control | Git dan GitHub |

---

## Dataset

Dataset yang digunakan dalam pengembangan CassavaCare adalah **Cassava Leaf Disease Classification** dari Kaggle.

Dataset tersebut digunakan sebagai sumber data gambar daun singkong untuk proses persiapan data, pelatihan, dan evaluasi model klasifikasi.

Dataset dan file model hasil pelatihan tidak disertakan langsung dalam repository karena ukuran file dan kebutuhan pengelolaannya.

---

## Struktur Repository

Struktur utama project CassavaCare:

```text
CassavaCare_Project/
│
├── backend/
│   └── run.py
│
├── frontend/
│   ├── templates/
│   └── static/
│
├── database/
│   ├── __init__.py
│   ├── db_connector.py
│   └── schema.sql
│
├── .gitignore
└── README.md
```

---

## Cara Menjalankan Aplikasi

### 1. Clone Repository

```bash
git clone https://github.com/ZidaneReffa/sistem-deteksi-penyakit-tanaman-cnn.git
```

### 2. Masuk ke Folder Project

```bash
cd sistem-deteksi-penyakit-tanaman-cnn
```

### 3. Membuat Virtual Environment

```bash
python -m venv .venv
```

### 4. Mengaktifkan Virtual Environment

Untuk Windows:

```bash
.venv\Scripts\activate
```

### 5. Install Dependencies

Apabila file `requirements.txt` tersedia:

```bash
pip install -r requirements.txt
```

### 6. Menjalankan Aplikasi

```bash
python -m backend.run
```

Setelah aplikasi berjalan, buka browser dan akses:

```text
http://127.0.0.1:5000
```

---

## Status Pengembangan

CassavaCare masih dalam tahap pengembangan secara bertahap.

Beberapa bagian yang telah dikembangkan meliputi:

- Pembuatan halaman dashboard.
- Pembuatan halaman deteksi penyakit.
- Implementasi validasi gambar.
- Pembuatan halaman riwayat unggahan.
- Pembuatan halaman informasi penyakit.
- Pengembangan tampilan antarmuka untuk perangkat desktop dan mobile.

Tahapan pengembangan selanjutnya meliputi integrasi model CNN, implementasi proses prediksi, penyempurnaan rekomendasi penanganan, dan pengembangan statistik deteksi.

---

## Anggota Tim

**Kelompok 7 – Rekayasa Perangkat Lunak**

---

## Lisensi

Project ini menggunakan lisensi yang tercantum dalam file [LICENSE](LICENSE) pada repository.
:::