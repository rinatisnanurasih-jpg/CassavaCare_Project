
from pathlib import Path
import json

import numpy as np
from pathlib import Path
import json
import csv


from PIL import Image, UnidentifiedImageError
import tensorflow as tf



# ==========================================
# 1. KONFIGURASI
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    PROJECT_DIR
    / "models"
    / "cassavacare_mobilenetv2_final.keras"
)

DATA_DIR = (
    PROJECT_DIR
    / "data"
    / "cassava-leaf-disease-classification"
)

IMAGE_DIR = DATA_DIR / "train_images"

TEST_CSV = DATA_DIR / "splits" / "test_split.csv"

LABEL_MAP_PATH = (
    DATA_DIR / "label_num_to_disease_map.json"
)


# ==========================================
# 2. PEMETAAN KELAS
# ==========================================

EXPECTED_CLASSES = {
    0: "Cassava Bacterial Blight (CBB)",
    1: "Cassava Brown Streak Disease (CBSD)",
    2: "Cassava Green Mottle (CGM)",
    3: "Cassava Mosaic Disease (CMD)",
    4: "Healthy"
}


# ==========================================
# 3. MEMERIKSA FILE
# ==========================================

print("=" * 60)
print("PEMERIKSAAN MODEL MOBILENETV2 CASSAVACARE")
print("=" * 60)

required_files = [
    MODEL_PATH,
    IMAGE_DIR,
    TEST_CSV,
    LABEL_MAP_PATH
]

for path in required_files:

    if not path.exists():
        raise FileNotFoundError(
            f"File atau folder tidak ditemukan: {path}"
        )

print("\nSemua file pendukung ditemukan.")

print("Model:", MODEL_PATH)
print(
    "Ukuran model:",
    round(MODEL_PATH.stat().st_size / (1024 * 1024), 2),
    "MB"
)


# ==========================================
# 4. MEMERIKSA PEMETAAN LABEL
# ==========================================

with open(
    LABEL_MAP_PATH,
    "r",
    encoding="utf-8"
) as file:

    label_map = json.load(file)

label_map = {
    int(key): value
    for key, value in label_map.items()
}

print("\nPEMETAAN LABEL")

for index in sorted(label_map):

    print(index, "=", label_map[index])

if len(label_map) != 5:
    raise ValueError("Dataset seharusnya memiliki 5 kelas.")

if set(label_map.keys()) != set(EXPECTED_CLASSES.keys()):
    raise ValueError("Indeks kelas tidak sesuai.")

print("\nPemetaan kelas berhasil diperiksa.")


# ==========================================
# 5. MEMUAT MODEL
# ==========================================

print("\nMemuat model MobileNetV2...")

model = tf.keras.models.load_model(
    MODEL_PATH,
    compile=False
)

print("Model berhasil dimuat.")


# ==========================================
# 6. MEMERIKSA INPUT DAN OUTPUT
# ==========================================

print("\nINFORMASI MODEL")

print("Input shape :", model.input_shape)
print("Output shape:", model.output_shape)

if isinstance(model.input_shape, list):
    raise ValueError(
        "Model memiliki banyak input. Perlu penyesuaian."
    )

if isinstance(model.output_shape, list):
    raise ValueError(
        "Model memiliki banyak output. Perlu penyesuaian."
    )

if len(model.input_shape) != 4:
    raise ValueError("Model mengharapkan input gambar 4 dimensi.")

if model.input_shape[-1] != 3:
    raise ValueError("Model harus menggunakan gambar RGB.")

if model.output_shape[-1] != 5:
    raise ValueError(
        "Model tidak menghasilkan 5 kelas."
    )

HEIGHT = model.input_shape[1]
WIDTH = model.input_shape[2]

if HEIGHT is None or WIDTH is None:
    raise ValueError("Ukuran input model tidak tetap.")

print(f"\nUkuran gambar yang diperlukan: {HEIGHT}x{WIDTH}")


# ==========================================
# 7. MEMERIKSA LAYER OUTPUT
# ==========================================

last_layer = model.layers[-1]

activation = getattr(
    last_layer,
    "activation",
    None
)

activation_name = (
    getattr(activation, "__name__", "tidak diketahui")
    if activation is not None
    else "tidak diketahui"
)

print("\nLAYER TERAKHIR")

print("Nama layer:", last_layer.name)
print("Aktivasi  :", activation_name)



# ==========================================
# 8. MENGAMBIL SATU GAMBAR TEST
# ==========================================

with open(
    TEST_CSV,
    "r",
    encoding="utf-8-sig",
    newline=""
) as file:

    reader = csv.DictReader(file)

    sample = next(reader, None)


if sample is None:
    raise ValueError("Test dataset kosong.")


image_name = sample["image_id"]
actual_label = int(sample["label"])

# Membuat lokasi lengkap gambar
image_path = IMAGE_DIR / image_name

# Memastikan gambar tersedia
if not image_path.is_file():
    raise FileNotFoundError(
        f"Gambar tidak ditemukan: {image_path}"
    )


print("\nGAMBAR UJI")
print("Nama gambar:", image_name)
print("Lokasi gambar:", image_path)
print("Label asli:", actual_label)
print("Kategori:", label_map[actual_label])


# ==========================================
# 9. PREPROCESSING GAMBAR
# ==========================================

try:

    with Image.open(image_path) as image:

        image = image.convert("RGB")

        image = image.resize(
            (WIDTH, HEIGHT)
        )

        image_array = np.asarray(
            image,
            dtype=np.float32
        )

except (
    OSError,
    ValueError,
    UnidentifiedImageError
) as error:

    raise RuntimeError(
        f"Gambar tidak dapat dibaca: {error}"
    ) from error


# Preprocessing mengikuti MobileNetV2
image_array = (
    tf.keras.applications.mobilenet_v2.preprocess_input(
        image_array
    )
)

image_array = np.expand_dims(
    image_array,
    axis=0
)

print("\nInput siap digunakan:", image_array.shape)


# ==========================================
# 9. PREPROCESSING GAMBAR
# ==========================================

try:

    with Image.open(image_path) as image:

        image = image.convert("RGB")

        image = image.resize(
            (WIDTH, HEIGHT)
        )

        image_array = np.asarray(
            image,
            dtype=np.float32
        )

except (
    OSError,
    ValueError,
    UnidentifiedImageError
) as error:

    raise RuntimeError(
        f"Gambar tidak dapat dibaca: {error}"
    )

# Preprocessing mengikuti notebook MobileNetV2
image_array = tf.keras.applications.mobilenet_v2.preprocess_input(
    image_array
)

image_array = np.expand_dims(
    image_array,
    axis=0
)

print("\nInput siap digunakan:", image_array.shape)


# ==========================================
# 10. MELAKUKAN PREDIKSI
# ==========================================

print("\nMelakukan prediksi...")

prediction = model.predict(
    image_array,
    verbose=0
)

prediction = np.asarray(prediction)

if prediction.shape != (1, 5):
    raise ValueError(
        f"Bentuk output tidak sesuai: {prediction.shape}"
    )

scores = prediction[0]

print("\nHASIL OUTPUT MODEL")

for index, score in enumerate(scores):

    print(
        f"{index} - {label_map[index]}: {score:.6f}"
    )


# ==========================================
# 11. MEMERIKSA PROBABILITAS
# ==========================================

if not np.all(np.isfinite(scores)):
    raise ValueError("Output model mengandung nilai tidak valid.")

probability_sum = float(np.sum(scores))

print("\nJumlah output:", probability_sum)

if (
    activation_name == "softmax"
    and not np.isclose(probability_sum, 1.0, atol=0.01)
):
    raise ValueError(
        "Output softmax tidak berjumlah sekitar 1."
    )


# ==========================================
# 12. HASIL PREDIKSI
# ==========================================

predicted_index = int(np.argmax(scores))

predicted_name = label_map[predicted_index]

confidence = float(np.max(scores))

print("\n" + "=" * 60)
print("HASIL PEMERIKSAAN DAN PREDIKSI")
print("=" * 60)

print("Label sebenarnya :", label_map[actual_label])
print("Hasil prediksi   :", predicted_name)
print("Confidence       :", f"{confidence * 100:.2f}%")
print("Prediksi benar   :", predicted_index == actual_label)

print("\nModel berhasil melakukan inferensi.")
print("=" * 60)
