
import sqlite3
from pathlib import Path
from datetime import date, timedelta


# ======================================
# 1. MENENTUKAN LOKASI DATABASE
# ======================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_DIR = BASE_DIR / "database"

DATABASE_PATH = DATABASE_DIR / "cassavacare.db"

SCHEMA_PATH = DATABASE_DIR / "schema.sql"


# ======================================
# 2. DAFTAR KATEGORI PENYAKIT
# ======================================

DISEASES = [
    (
        0,
        "CBB",
        "Cassava Bacterial Blight",
        "Penyakit hawar bakteri yang menyerang tanaman singkong.",
        "Bercak pada daun, perubahan warna, dan gejala layu."
    ),
    (
        1,
        "CBSD",
        "Cassava Brown Streak Disease",
        "Penyakit virus yang dikenal dengan gejala garis cokelat pada singkong.",
        "Perubahan warna dan pola klorosis pada daun."
    ),
    (
        2,
        "CGM",
        "Cassava Green Mottle",
        "Penyakit virus yang menimbulkan pola belang hijau pada daun singkong.",
        "Permukaan daun menunjukkan pola belang dan perubahan bentuk."
    ),
    (
        3,
        "CMD",
        "Cassava Mosaic Disease",
        "Penyakit mosaik singkong yang menyebabkan perubahan pola warna daun.",
        "Pola mosaik, klorosis, dan perubahan bentuk daun."
    ),
    (
        4,
        "HEALTHY",
        "Healthy",
        "Daun singkong yang termasuk kategori sehat.",
        "Tidak menunjukkan gejala penyakit yang dikenali dalam dataset."
    )
]


# ======================================
# 2.1 REKOMENDASI PENANGANAN PENYAKIT
# ======================================

DISEASE_RECOMMENDATIONS = {

    "CBB": {
        "items": [
            "Gunakan stek batang yang berasal dari tanaman sehat.",
            "Bersihkan alat pertanian setelah digunakan pada tanaman yang terinfeksi.",
            "Lakukan rotasi tanaman dengan tanaman bukan inang apabila memungkinkan.",
            "Singkirkan tanaman yang terinfeksi dan jangan gunakan batangnya sebagai bahan tanam."
        ],
        "note": "Utamakan penggunaan bahan tanam sehat dan sanitasi lahan untuk membantu mengurangi penyebaran penyakit.",
        "source": "FiBL - Management of Major Cassava Diseases",
        "source_url": "https://www.accessagriculture.org/sites/default/files/2025-12/FiBL%20African%20Organic%20Agriculture%20-%20Cassava.pdf"
    },

    "CBSD": {
        "items": [
            "Gunakan stek batang dari tanaman yang terbukti sehat dan bebas gejala.",
            "Periksa kondisi daun, batang, dan akar tanaman secara berkala.",
            "Jangan menggunakan batang dari tanaman yang menunjukkan gejala penyakit sebagai bahan tanam.",
            "Pilih varietas singkong toleran atau tahan penyakit yang sesuai dengan rekomendasi setempat."
        ],
        "note": "Penyakit ini disebabkan oleh virus. Pencegahan melalui bahan tanam sehat dan pemantauan tanaman menjadi langkah penting.",
        "source": "Pacific Pests, Pathogens and Weeds - Cassava Brown Streak Disease",
        "source_url": "https://apps.lucidcentral.org/ppp_v9/text/web_full/entities/cassava_brown_streak_disease_439.htm"
    },

    "CGM": {
        "items": [
            "Pilih stek batang dari tanaman yang tidak menunjukkan gejala penyakit.",
            "Amati pertumbuhan daun dan kondisi tanaman secara berkala.",
            "Singkirkan tanaman yang menunjukkan gejala dan musnahkan sesuai arahan petugas pertanian.",
            "Hindari memindahkan stek dari tanaman yang dicurigai terinfeksi ke lahan lain."
        ],
        "note": "Sumber rujukan menyebutkan bahwa pengendalian kimia tidak direkomendasikan untuk penyakit ini. Penyakit ini juga memiliki persebaran geografis yang terbatas sehingga hasil deteksi perlu dikonfirmasi.",
        "source": "Pacific Pests, Pathogens and Weeds - Cassava Green Mottle",
        "source_url": "https://apps.lucidcentral.org/ppp_v12/text/web_mini/entities/cassava_green_mottle_068.htm"
    },

    "CMD": {
        "items": [
            "Gunakan stek batang dari tanaman yang sehat dan bebas gejala mosaik.",
            "Pilih varietas singkong tahan atau toleran sesuai rekomendasi pertanian setempat.",
            "Periksa tanaman secara rutin untuk mengetahui gejala penyakit sejak awal.",
            "Singkirkan tanaman yang terinfeksi dan jangan gunakan batangnya sebagai bahan tanam."
        ],
        "note": "Penyakit mosaik singkong disebabkan oleh virus. Penyebaran dapat terjadi melalui bahan tanam terinfeksi dan kutu kebul sebagai vektor.",
        "source": "FAO - Cassava Farmer Field Schools",
        "source_url": "https://www.fao.org/4/i3447e/i3447e.pdf"
    },

    "HEALTHY": {
        "items": [
            "Pertahankan kondisi tanaman dengan melakukan pemantauan secara rutin.",
            "Gunakan stek batang yang berasal dari tanaman sehat untuk penanaman berikutnya.",
            "Jaga kebersihan lahan dan alat pertanian.",
            "Lakukan pengamatan terhadap perubahan warna dan bentuk daun."
        ],
        "note": "Daun termasuk kategori sehat berdasarkan kelas yang dikenali model. Tetap lakukan pemantauan karena hasil deteksi tidak menjamin tanaman bebas dari semua jenis penyakit.",
        "source": "Panduan pemeliharaan umum tanaman singkong.",
        "source_url": None
    }

}

# ======================================
# 2.2 INFORMASI DETAIL PENYAKIT
# ======================================

DISEASE_DETAILS = {

    "CBB": {
        "description": (
            "Cassava Bacterial Blight merupakan penyakit hawar "
            "bakteri pada tanaman singkong yang dapat menyerang "
            "daun dan batang."
        ),

        "symptoms": (
            "Bercak basah berbentuk sudut pada daun, bercak "
            "kecokelatan, daun layu dan gugur, serta dapat "
            "muncul eksudat atau cairan bakteri pada tangkai "
            "dan batang."
        ),

        "cause": (
            "Bakteri Xanthomonas axonopodis pv. manihotis."
        ),

        "transmission": (
            "Dapat menyebar melalui stek batang terinfeksi, "
            "percikan air hujan, alat pertanian yang "
            "terkontaminasi, dan aktivitas serangga."
        ),

        "impact": (
            "Serangan dapat menyebabkan kerusakan jaringan, "
            "daun gugur, tanaman melemah, dan pada kondisi "
            "berat menyebabkan batang kehilangan daun."
        ),

        "prevention": [
            "Gunakan stek batang yang berasal dari tanaman sehat.",
            "Bersihkan alat pertanian setelah digunakan.",
            "Hindari memindahkan bahan tanam dari area terinfeksi.",
            "Lakukan pemantauan tanaman secara berkala."
        ]
    },


    "CBSD": {
        "description": (
            "Cassava Brown Streak Disease merupakan penyakit "
            "virus pada singkong yang dapat menyerang daun, "
            "batang, dan umbi."
        ),

        "symptoms": (
            "Area kekuningan atau klorosis di sepanjang tulang "
            "daun, garis cokelat pada batang, serta kerusakan "
            "jaringan berwarna cokelat pada umbi."
        ),

        "cause": (
            "Virus penyebab Cassava Brown Streak Disease "
            "(cassava brown streak viruses)."
        ),

        "transmission": (
            "Penyebaran dapat terjadi melalui stek tanaman "
            "yang terinfeksi dan kutu kebul (Bemisia tabaci)."
        ),

        "impact": (
            "Dapat menyebabkan kerusakan jaringan umbi, "
            "penurunan kualitas hasil panen, pertumbuhan "
            "tanaman terganggu, dan pada varietas rentan "
            "dapat menyebabkan tanaman mengalami kematian pucuk."
        ),

        "prevention": [
            "Gunakan bahan tanam yang sehat dan bebas gejala.",
            "Pilih varietas toleran berdasarkan rekomendasi setempat.",
            "Periksa kondisi daun, batang, dan umbi secara berkala.",
            "Jangan gunakan stek dari tanaman yang dicurigai terinfeksi."
        ]
    },


    "CGM": {
        "description": (
            "Cassava Green Mottle merupakan kategori penyakit "
            "pada singkong yang ditandai dengan bercak atau "
            "pola belang pada daun."
        ),

        "symptoms": (
            "Daun muda dapat menunjukkan bercak kuning, "
            "pola tidak merata, perubahan bentuk daun, "
            "dan pada kondisi tertentu pertumbuhan tanaman "
            "dapat terhambat."
        ),

        "cause": (
            "Dikaitkan dengan Cassava Green Mottle Virus. "
            "Klasifikasi taksonomi virus ini masih perlu "
            "mengikuti referensi ilmiah yang digunakan."
        ),

        "transmission": (
            "Dapat menyebar melalui stek batang dari tanaman "
            "terinfeksi. Nematoda juga disebut sebagai "
            "kemungkinan jalur penyebaran dalam sebagian "
            "referensi, tetapi belum dipastikan."
        ),

        "impact": (
            "Dapat menyebabkan perubahan bentuk daun, "
            "pertumbuhan tanaman terhambat, serta ukuran "
            "umbi dan batang menjadi lebih kecil."
        ),

        "prevention": [
            "Gunakan stek dari tanaman yang tidak menunjukkan gejala.",
            "Hindari memindahkan stek dari tanaman yang dicurigai sakit.",
            "Amati perubahan warna dan bentuk daun.",
            "Konsultasikan dugaan penyakit dengan petugas pertanian."
        ]
    },


    "CMD": {
        "description": (
            "Cassava Mosaic Disease merupakan penyakit virus "
            "yang menyebabkan perubahan pola warna dan "
            "bentuk daun singkong."
        ),

        "symptoms": (
            "Pola mosaik berupa kombinasi warna hijau dan "
            "kuning pada daun, daun mengecil, keriting, "
            "berkerut, atau mengalami perubahan bentuk."
        ),

        "cause": (
            "Kelompok virus penyebab Cassava Mosaic Disease "
            "(cassava mosaic begomoviruses)."
        ),

        "transmission": (
            "Dapat menyebar melalui stek batang terinfeksi "
            "dan kutu kebul (Bemisia tabaci)."
        ),

        "impact": (
            "Dapat menghambat pertumbuhan tanaman, mengurangi "
            "luas permukaan daun, dan menurunkan hasil "
            "umbi pada serangan berat."
        ),

        "prevention": [
            "Gunakan stek dari tanaman yang sehat.",
            "Pilih varietas tahan atau toleran yang direkomendasikan.",
            "Periksa tanaman secara rutin untuk mengenali gejala awal.",
            "Jangan gunakan batang dari tanaman terinfeksi sebagai bahan tanam."
        ]
    },


    "HEALTHY": {
        "description": (
            "Healthy merupakan kategori daun singkong yang "
            "secara visual tidak menunjukkan gejala penyakit "
            "yang dikenali dalam lima kelas klasifikasi model."
        ),

        "symptoms": (
            "Daun memiliki warna yang relatif merata dan "
            "bentuk yang tampak normal tanpa gejala visual "
            "penyakit yang menjadi cakupan klasifikasi."
        ),

        "cause": (
            "Tidak terdapat penyebab penyakit pada kategori ini."
        ),

        "transmission": (
            "Tidak berlaku karena kategori ini merupakan "
            "kelas daun sehat."
        ),

        "impact": (
            "Tidak menunjukkan gejala gangguan yang dikenali "
            "dalam kategori klasifikasi CassavaCare."
        ),

        "prevention": [
            "Gunakan stek batang dari tanaman sehat.",
            "Jaga kebersihan lahan dan alat pertanian.",
            "Lakukan pemantauan kondisi tanaman secara berkala.",
            "Perhatikan perubahan warna dan bentuk daun."
        ]
    }

}


# ======================================
# 3. MEMBUAT KONEKSI DATABASE
# ======================================

def get_connection():

    connection = sqlite3.connect(
        str(DATABASE_PATH),
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# ======================================
# 4. INISIALISASI DATABASE
# ======================================

def init_db():

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(
            f"File schema tidak ditemukan: {SCHEMA_PATH}"
        )

    schema = SCHEMA_PATH.read_text(encoding="utf-8")

    connection = get_connection()

    try:

        connection.executescript(schema)

        connection.executemany(
            """
            INSERT OR IGNORE INTO diseases
            (class_index, code, name, description, symptoms)
            VALUES (?, ?, ?, ?, ?)
            """,
            DISEASES
        )

        connection.commit()

        print("Database CassavaCare berhasil diinisialisasi.")

    except sqlite3.Error:
        connection.rollback()
        raise

    finally:
        connection.close()


# ======================================
# 5. MENYIMPAN RIWAYAT UPLOAD
# ======================================

def save_upload_record(original_filename, stored_filename):

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            INSERT INTO detection_history
            (
                original_filename,
                stored_filename,
                status
            )
            VALUES (?, ?, 'uploaded')
            """,
            (
                Path(original_filename).name,
                stored_filename
            )
        )

        connection.commit()

        return cursor.lastrowid

    except sqlite3.Error:
        connection.rollback()
        raise

    finally:
        connection.close()


# ======================================
# 5.1 MENYIMPAN HASIL PREDIKSI CNN
# ======================================

def save_prediction_result(history_id, class_index, confidence):

    history_id = int(history_id)

    class_index = int(class_index)

    confidence = float(confidence)

    if not 0.0 <= confidence <= 1.0:
        raise ValueError(
            "Nilai confidence harus berada antara 0 dan 1."
        )

    connection = get_connection()

    try:

        disease = connection.execute(
            """
            SELECT id
            FROM diseases
            WHERE class_index = ?
            """,
            (class_index,)
        ).fetchone()

        if disease is None:
            raise ValueError(
                f"Kategori penyakit dengan class_index "
                f"{class_index} tidak ditemukan."
            )

        cursor = connection.execute(
            """
            UPDATE detection_history

            SET
                disease_id = ?,
                confidence = ?,
                status = 'predicted'

            WHERE id = ?
            """,
            (
                disease["id"],
                confidence,
                history_id
            )
        )

        if cursor.rowcount == 0:
            raise ValueError(
                f"Riwayat deteksi dengan ID {history_id} tidak ditemukan."
            )

        connection.commit()

        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ======================================
# 6. MENGAMBIL RIWAYAT DETEKSI
# ======================================

def get_history(limit=50):

    limit = max(1, min(int(limit), 200))

    connection = get_connection()

    try:

        rows = connection.execute(
            """
            SELECT
                h.id,
                h.original_filename,
                h.stored_filename,
                h.status,
                h.confidence,
                h.created_at,
                d.name AS disease_name

            FROM detection_history AS h

            LEFT JOIN diseases AS d
                ON h.disease_id = d.id

            ORDER BY h.id ASC

            LIMIT ?
            """,
            (limit,)
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()



# ======================================
# 7. MENGAMBIL DATA INFORMASI PENYAKIT
# ======================================

def get_diseases():

    connection = get_connection()

    try:

        rows = connection.execute(
            """
            SELECT
                id,
                class_index,
                code,
                name,
                description,
                symptoms

            FROM diseases

            ORDER BY class_index ASC
            """
        ).fetchall()

        diseases = []

        for row in rows:

            disease = dict(row)

            # Mengambil detail informasi berdasarkan kode
            details = DISEASE_DETAILS.get(
                disease["code"],
                {}
            )

            # Memperbarui deskripsi dan gejala
            disease["description"] = details.get(
                "description",
                disease["description"]
            )

            disease["symptoms"] = details.get(
                "symptoms",
                disease["symptoms"]
            )

            # Informasi tambahan
            disease["cause"] = details.get("cause", "")

            disease["transmission"] = details.get(
                "transmission", ""
            )

            disease["impact"] = details.get(
                "impact", ""
            )

            disease["prevention"] = details.get(
                "prevention", []
            )

            # Mengambil rekomendasi penanganan
            recommendation = DISEASE_RECOMMENDATIONS.get(
                disease["code"],
                {}
            )

            disease["recommendations"] = recommendation.get(
                "items", []
            )

            disease["recommendation_note"] = recommendation.get(
                "note", ""
            )

            disease["recommendation_source"] = recommendation.get(
                "source", ""
            )

            disease["recommendation_url"] = recommendation.get(
                "source_url"
            )

            diseases.append(disease)

        return diseases

    finally:
        connection.close()



# ======================================
# 8. MENGAMBIL DATA STATISTIK DETEKSI
# ======================================

def get_statistics():

    connection = get_connection()

    try:

        # ==================================
        # A. RINGKASAN STATISTIK
        # ==================================

        summary_row = connection.execute(
            """
            SELECT
                COUNT(*) AS total_upload,

                SUM(
                    CASE WHEN status = 'predicted'
                    THEN 1 ELSE 0 END
                ) AS total_predicted,

                SUM(
                    CASE WHEN status = 'uploaded'
                    THEN 1 ELSE 0 END
                ) AS total_waiting,

                SUM(
                    CASE WHEN status = 'failed'
                    THEN 1 ELSE 0 END
                ) AS total_failed

            FROM detection_history
            """
        ).fetchone()

        summary = {
            "total_upload": int(summary_row["total_upload"] or 0),
            "total_predicted": int(summary_row["total_predicted"] or 0),
            "total_waiting": int(summary_row["total_waiting"] or 0),
            "total_failed": int(summary_row["total_failed"] or 0)
        }


        # ==================================
        # B. DISTRIBUSI LIMA KATEGORI
        # ==================================

        distribution_rows = connection.execute(
            """
            SELECT
                d.class_index,
                d.code,
                d.name,

                COUNT(h.id) AS total

            FROM diseases AS d

            LEFT JOIN detection_history AS h
                ON d.id = h.disease_id
                AND h.status = 'predicted'

            GROUP BY
                d.id,
                d.class_index,
                d.code,
                d.name

            ORDER BY d.class_index ASC
            """
        ).fetchall()

        disease_distribution = [
            dict(row) for row in distribution_rows
        ]


        # ==================================
        # C. AKTIVITAS UPLOAD TUJUH HARI TERAKHIR
        # ==================================

        today = date.today()

        start_date = today - timedelta(days=6)

        activity_rows = connection.execute(
            """
            SELECT
                date(created_at) AS activity_date,
                COUNT(*) AS total

            FROM detection_history

            WHERE date(created_at) BETWEEN ? AND ?

            GROUP BY date(created_at)

            ORDER BY activity_date ASC
            """,
            (
                start_date.isoformat(),
                today.isoformat()
            )
        ).fetchall()

        activity_map = {
            row["activity_date"]: int(row["total"])
            for row in activity_rows
        }

        daily_activity = []

        for offset in range(6, -1, -1):

            current_day = today - timedelta(days=offset)

            day_string = current_day.isoformat()

            daily_activity.append({
                "date": day_string,
                "label": current_day.strftime("%d %b"),
                "total": activity_map.get(day_string, 0)
            })

        max_daily_activity = max(
            (item["total"] for item in daily_activity),
            default=0
        )


        # ==================================
        # D. HASIL AKHIR STATISTIK
        # ==================================

        return {
            "summary": summary,
            "disease_distribution": disease_distribution,
            "daily_activity": daily_activity,
            "max_daily_activity": max_daily_activity
        }

    finally:
        connection.close()
