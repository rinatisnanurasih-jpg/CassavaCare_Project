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

from backend.model_service import predict_image


# ==================================================
# 1. KONFIGURASI LOKASI PROYEK
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

FRONTEND_DIR = BASE_DIR / "frontend"

UPLOAD_FOLDER = FRONTEND_DIR / "static" / "uploads"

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

    extension = Path(file.filename).suffix.lower()

    expected_format = ALLOWED_FORMATS.get(extension)

    if expected_format is None:
        return False, "Format harus JPG, JPEG, PNG, atau WEBP."

    try:
        file.stream.seek(0)

        with warnings.catch_warnings():

            warnings.simplefilter(
                "error",
                Image.DecompressionBombWarning
            )

            with Image.open(file.stream) as image:

                if image.format != expected_format:
                    return False, (
                        "Isi gambar tidak sesuai dengan ekstensi file."
                    )

                width, height = image.size

                if width <= 0 or height <= 0:
                    return False, "Dimensi gambar tidak valid."

                if width * height > MAX_IMAGE_PIXELS:
                    return False, "Resolusi gambar terlalu besar."

                image.verify()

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
# 5. FUNGSI MENGAMBIL INFORMASI PENYAKIT
# ==================================================

def enrich_prediction(model_result):
    """
    Menggabungkan hasil prediksi CNN dengan informasi
    penyakit dan rekomendasi dari database.
    """

    prediction = dict(model_result)

    # Nilai awal apabila informasi database tidak tersedia.
    prediction.update({
        "description": "",
        "symptoms": "",
        "recommendations": [],
        "recommendation_note": "",
        "recommendation_source": "",
        "recommendation_url": ""
    })

    try:

        diseases = get_diseases() or []

        # Menyamakan data agar bisa diproses sebagai dictionary.
        diseases = [
            dict(item)
            for item in diseases
        ]

        matched_disease = next(
            (
                disease
                for disease in diseases
                if str(disease.get("code", "")).upper()
                == str(model_result.get("code", "")).upper()
            ),
            None
        )

        if matched_disease:

            prediction["description"] = (
                matched_disease.get("description") or ""
            )

            prediction["symptoms"] = (
                matched_disease.get("symptoms") or ""
            )

            prediction["recommendations"] = (
                matched_disease.get("recommendations") or []
            )

            prediction["recommendation_note"] = (
                matched_disease.get("recommendation_note") or ""
            )

            prediction["recommendation_source"] = (
                matched_disease.get("recommendation_source") or ""
            )

            prediction["recommendation_url"] = (
                matched_disease.get("recommendation_url") or ""
            )

    except sqlite3.Error:

        app.logger.exception(
            "Gagal mengambil rekomendasi penyakit dari database."
        )

    return prediction


# ==================================================
# 6. ROUTE DASHBOARD
# ==================================================

@app.route("/")
def dashboard():

    return render_template("dashboard.html")


# ==================================================
# 7. ROUTE PEMERIKSAAN BACKEND
# ==================================================

@app.route("/health")
def health():

    return jsonify({
        "status": "success",
        "message": "Backend CassavaCare berjalan",
        "model": "CNN",
        "model_loaded": True
    })


# ==================================================
# 8. ROUTE DETEKSI DAN PREDIKSI CNN
# ==================================================

@app.route("/deteksi", methods=["GET", "POST"])
def detect():

    if request.method == "POST":

        # Memeriksa apakah gambar dikirim.
        if "image" not in request.files:

            return render_template(
                "detect.html",
                error="Gambar belum dipilih."
            )

        file = request.files["image"]

        # Memvalidasi gambar.
        is_valid, error_message = validate_image(file)

        if not is_valid:

            return render_template(
                "detect.html",
                error=error_message
            )

        # Membersihkan nama file asli.
        original_filename = secure_filename(file.filename)

        if not original_filename:

            return render_template(
                "detect.html",
                error="Nama file tidak valid."
            )

        # Mengambil ekstensi file.
        extension = Path(original_filename).suffix.lower()

        # Membuat nama file unik.
        filename = f"{uuid4().hex}{extension}"

        saved_path = UPLOAD_FOLDER / filename

        # Menyimpan gambar.
        try:

            file.stream.seek(0)

            file.save(saved_path)

        except OSError:

            app.logger.exception(
                "Gagal menyimpan gambar yang diunggah."
            )

            return render_template(
                "detect.html",
                error="Gagal menyimpan gambar. Silakan coba kembali."
            )

        # Mencatat upload ke database.
        try:

            save_upload_record(
                original_filename=original_filename,
                stored_filename=filename
            )

        except sqlite3.Error:

            saved_path.unlink(missing_ok=True)

            app.logger.exception(
                "Gagal menyimpan informasi upload ke database."
            )

            return render_template(
                "detect.html",
                error="Gagal menyimpan data ke database."
            )

        # ==========================================
        # MENJALANKAN PREDIKSI CNN
        # ==========================================

        try:

            model_result = predict_image(saved_path)

            prediction = enrich_prediction(model_result)

            app.logger.info(
                "Prediksi CNN: %s | Confidence: %.2f%%",
                prediction["code"],
                prediction["confidence"]
            )

            return render_template(
                "detect.html",
                uploaded_image=filename,
                original_filename=original_filename,
                uploaded_file_size=saved_path.stat().st_size,
                prediction=prediction,
                message="Gambar berhasil diunggah dan diprediksi oleh model CNN."
            )

        except Exception:

            app.logger.exception(
                "Terjadi kesalahan ketika model CNN memproses gambar."
            )

            return render_template(
                "detect.html",
                uploaded_image=filename,
                error=(
                    "Gambar berhasil disimpan, tetapi proses prediksi "
                    "mengalami kesalahan. Silakan coba kembali."
                )
            ), 500

    return render_template("detect.html")


# ==================================================
# 9. ROUTE INFORMASI PENYAKIT
# ==================================================

@app.route("/penyakit")
def disease_information():

    try:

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
# 10. ROUTE TENTANG CASSAVACARE
# ==================================================

@app.route("/tentang")
def about():

    return render_template("about.html")


# ==================================================
# 11. PENANGANAN ERROR UPLOAD
# ==================================================

@app.errorhandler(413)
def file_too_large(error):

    return render_template(
        "detect.html",
        error="Ukuran gambar melebihi batas maksimal 10 MB."
    ), 413


# ==================================================
# 12. MENJALANKAN APLIKASI
# ==================================================

if __name__ == "__main__":

    init_db()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        use_reloader=False
    )