
from pathlib import Path
from uuid import uuid4
import sqlite3
import warnings

from PIL import Image, UnidentifiedImageError
from werkzeug.utils import secure_filename
from flask import Flask, render_template, jsonify, request

from database.db_connector import (
    init_db,
    save_upload_record,
    get_diseases
)


# ==================================================
# 1. KONFIGURASI LOKASI PROYEK
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

FRONTEND_DIR = BASE_DIR / "frontend"

UPLOAD_FOLDER = FRONTEND_DIR / "static" / "uploads"

# Membuat folder upload jika belum tersedia
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)


# ==================================================
# 2. KONFIGURASI APLIKASI FLASK
# ==================================================

app = Flask(
    __name__,
    template_folder=str(FRONTEND_DIR / "templates"),
    static_folder=str(FRONTEND_DIR / "static"),
    static_url_path="/static"
)

# Maksimal ukuran gambar 10 MB
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


# ==================================================
# 3. KONFIGURASI VALIDASI GAMBAR
# ==================================================

ALLOWED_FORMATS = {
    ".jpg": "JPEG",
    ".jpeg": "JPEG",
    ".png": "PNG",
    ".webp": "WEBP"
}

# Maksimal dimensi gambar 25 juta piksel
MAX_IMAGE_PIXELS = 25_000_000


# ==================================================
# 4. FUNGSI VALIDASI GAMBAR
# ==================================================

def validate_image(file):
    """
    Memeriksa ekstensi, format asli,
    integritas, dan dimensi gambar.
    """

    if file is None or not file.filename:
        return False, "Silakan pilih gambar terlebih dahulu."

    # Memeriksa ekstensi file
    extension = Path(file.filename).suffix.lower()

    expected_format = ALLOWED_FORMATS.get(extension)

    if expected_format is None:
        return False, "Format harus JPG, JPEG, PNG, atau WEBP."

    try:
        file.stream.seek(0)

        # Memeriksa format dan integritas gambar
        with warnings.catch_warnings():

            warnings.simplefilter(
                "error",
                Image.DecompressionBombWarning
            )

            with Image.open(file.stream) as image:

                # Memeriksa format gambar
                if image.format != expected_format:
                    return False, (
                        "Isi gambar tidak sesuai dengan ekstensi file."
                    )

                width, height = image.size

                # Memeriksa dimensi gambar
                if width <= 0 or height <= 0:
                    return False, "Dimensi gambar tidak valid."

                # Membatasi resolusi gambar
                if width * height > MAX_IMAGE_PIXELS:
                    return False, "Resolusi gambar terlalu besar."

                # Memeriksa integritas file
                image.verify()

        # Membuka kembali gambar untuk memastikan
        # seluruh data gambar dapat dibaca
        file.stream.seek(0)

        with Image.open(file.stream) as image:
            image.load()

        file.stream.seek(0)

        return True, None

    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning
    ):

        file.stream.seek(0)

        return False, (
            "File bukan gambar yang valid atau gambar rusak."
        )


# ==================================================
# 5. ROUTE DASHBOARD
# ==================================================

@app.route("/")
def dashboard():

    return render_template("dashboard.html")


# ==================================================
# 6. ROUTE PEMERIKSAAN BACKEND
# ==================================================

@app.route("/health")
def health():

    return jsonify({
        "status": "success",
        "message": "Backend CassavaCare berjalan"
    })


# ==================================================
# 7. ROUTE DETEKSI DAN UPLOAD GAMBAR
# ==================================================

@app.route("/deteksi", methods=["GET", "POST"])
def detect():

    if request.method == "POST":

        # Memeriksa apakah gambar dikirim
        if "image" not in request.files:

            return render_template(
                "detect.html",
                error="Gambar belum dipilih."
            )

        file = request.files["image"]

        # Memvalidasi gambar
        is_valid, error_message = validate_image(file)

        if not is_valid:

            return render_template(
                "detect.html",
                error=error_message
            )

        # Membersihkan nama file asli
        original_filename = secure_filename(file.filename)

        if not original_filename:

            return render_template(
                "detect.html",
                error="Nama file tidak valid."
            )

        # Mengambil ekstensi file
        extension = Path(original_filename).suffix.lower()

        # Membuat nama file unik
        filename = f"{uuid4().hex}{extension}"

        saved_path = UPLOAD_FOLDER / filename

        try:

            # Mengembalikan posisi file ke awal
            file.stream.seek(0)

            # Menyimpan gambar ke folder uploads
            file.save(saved_path)

        except OSError:

            app.logger.exception(
                "Gagal menyimpan gambar yang diunggah."
            )

            return render_template(
                "detect.html",
                error="Gagal menyimpan gambar. Silakan coba kembali."
            )

        # Menyimpan informasi upload ke database
        # Pencatatan tetap dipertahankan meskipun
        # halaman Riwayat tidak lagi digunakan.
        try:

            save_upload_record(
                original_filename=original_filename,
                stored_filename=filename
            )

        except sqlite3.Error:

            # Menghapus gambar jika database gagal
            saved_path.unlink(missing_ok=True)

            app.logger.exception(
                "Gagal menyimpan informasi upload ke database."
            )

            return render_template(
                "detect.html",
                error="Gagal menyimpan data ke database."
            )

        # Menampilkan konfirmasi upload
        return render_template(
            "detect.html",
            uploaded_image=filename,
            message=(
                "Gambar berhasil divalidasi dan diunggah. "
                "Proses klasifikasi CNN akan tersedia setelah "
                "model terintegrasi."
            )
        )

    return render_template("detect.html")


# ==================================================
# 8. ROUTE INFORMASI PENYAKIT
# ==================================================

@app.route("/penyakit")
def disease_information():

    try:

        # Mengambil informasi penyakit dari SQLite
        diseases = get_diseases()

        return render_template(
            "diseases.html",
            diseases=diseases
        )

    except sqlite3.Error:

        app.logger.exception(
            "Gagal mengambil informasi penyakit."
        )

        return render_template(
            "diseases.html",
            diseases=[],
            error="Gagal mengambil data informasi penyakit."
        )


# ==================================================
# 9. ROUTE TENTANG CASSAVACARE
# ==================================================

@app.route("/tentang")
def about():

    return render_template("about.html")


# ==================================================
# 10. PENANGANAN ERROR UPLOAD
# ==================================================

@app.errorhandler(413)
def file_too_large(error):

    return render_template(
        "detect.html",
        error="Ukuran gambar melebihi batas maksimal 10 MB."
    ), 413


# ==================================================
# 11. MENJALANKAN APLIKASI
# ==================================================

if __name__ == "__main__":

    # Membuat database dan tabel jika belum tersedia
    init_db()

    # Menjalankan Flask
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
