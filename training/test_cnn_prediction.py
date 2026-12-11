from pathlib import Path
import sys

# ==========================================
# MENENTUKAN ROOT PROJECT
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ==========================================
# IMPORT MODEL SERVICE
# ==========================================

from backend.model_service import predict_image


# ==========================================
# LOKASI DATASET
# ==========================================

IMAGE_DIR = (
    PROJECT_ROOT
    / "data"
    / "cassava-leaf-disease-classification"
    / "train_images"
)

if not IMAGE_DIR.exists():
    raise FileNotFoundError(
        f"Folder gambar tidak ditemukan: {IMAGE_DIR}"
    )


# ==========================================
# MENCARI GAMBAR SAMPEL
# ==========================================

extensions = [
    "*.jpg",
    "*.jpeg",
    "*.png",
    "*.webp"
]

image_files = []

for extension in extensions:
    image_files.extend(IMAGE_DIR.glob(extension))

image_files = sorted(image_files)

if not image_files:
    raise FileNotFoundError(
        "Tidak ada gambar yang ditemukan dalam dataset."
    )

sample_image = image_files[0]

print("\nGambar yang diuji:", sample_image.name)


# ==========================================
# MELAKUKAN PREDIKSI
# ==========================================

result = predict_image(sample_image)


# ==========================================
# MENAMPILKAN HASIL
# ==========================================

print("\nHASIL PREDIKSI CNN")
print("=" * 40)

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

print("\nPengujian prediksi berhasil!")