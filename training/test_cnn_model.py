from pathlib import Path
import tensorflow as tf

# Lokasi utama proyek
BASE_DIR = Path(__file__).resolve().parent.parent

# Lokasi model CNN
MODEL_PATH = (
    BASE_DIR
    / "models"
    / "cassavacare_cnn_final.keras"
)

print("TensorFlow:", tf.__version__)
print("Lokasi model:", MODEL_PATH)

# Periksa keberadaan model
if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Model tidak ditemukan: {MODEL_PATH}"
    )

print("Ukuran model:", round(
    MODEL_PATH.stat().st_size / (1024 * 1024), 2
), "MB")

# Memuat model
model = tf.keras.models.load_model(
    str(MODEL_PATH),
    compile=False
)

print("\nMODEL BERHASIL DIMUAT!")
print("Input shape:", model.input_shape)
print("Output shape:", model.output_shape)

from pathlib import Path

from backend.model_service import predict_image


# ==========================================
# LOKASI GAMBAR DATASET
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

IMAGE_DIR = (
    BASE_DIR
    / "data"
    / "cassava-leaf-disease-classification"
    / "train_images"
)


# ==========================================
# MENCARI GAMBAR SAMPEL
# ==========================================

image_files = []

for extension in [
    "*.jpg",
    "*.jpeg",
    "*.png",
    "*.webp"
]:

    image_files.extend(
        IMAGE_DIR.glob(extension)
    )


if not image_files:

    raise FileNotFoundError(
        f"Tidak ada gambar ditemukan di: {IMAGE_DIR}"
    )


sample_image = image_files[0]


# ==========================================
# MELAKUKAN PREDIKSI
# ==========================================

print("Gambar yang diuji:", sample_image.name)

result = predict_image(sample_image)


print("\nHASIL PREDIKSI CNN")
print("========================")

print("Kode kelas:", result["code"])
print("Nama penyakit:", result["name"])

print(
    "Confidence:",
    f'{result["confidence"]:.2f}%'
)


print("\nPROBABILITAS SETIAP KELAS")

for item in result["probabilities"]:

    print(
        f'{item["code"]}: '
        f'{item["probability"]:.2f}%'
    )