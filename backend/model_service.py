from pathlib import Path

import numpy as np
import tensorflow as tf

from PIL import Image, UnidentifiedImageError


# ==========================================
# KONFIGURASI MODEL
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    BASE_DIR
    / "models"
    / "cassavacare_cnn_final.keras"
)

IMAGE_SIZE = (224, 224)


# ==========================================
# INFORMASI KELAS
# ==========================================

CLASS_INFO = [
    {
        "class_index": 0,
        "code": "CBB",
        "name": "Cassava Bacterial Blight"
    },
    {
        "class_index": 1,
        "code": "CBSD",
        "name": "Cassava Brown Streak Disease"
    },
    {
        "class_index": 2,
        "code": "CGM",
        "name": "Cassava Green Mottle"
    },
    {
        "class_index": 3,
        "code": "CMD",
        "name": "Cassava Mosaic Disease"
    },
    {
        "class_index": 4,
        "code": "HEALTHY",
        "name": "Healthy"
    }
]


# ==========================================
# MEMUAT MODEL SATU KALI
# ==========================================

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Model CNN tidak ditemukan: {MODEL_PATH}"
    )

model = tf.keras.models.load_model(
    str(MODEL_PATH),
    compile=False
)

if model.output_shape[-1] != len(CLASS_INFO):
    raise ValueError(
        "Jumlah output model tidak sesuai dengan "
        "jumlah kelas penyakit."
    )

print("CassavaCare CNN berhasil dimuat.")


# ==========================================
# PREPROCESSING GAMBAR
# ==========================================

def preprocess_image(image_path):

    try:

        with Image.open(image_path) as image:

            image = image.convert("RGB")

            image = image.resize(
                IMAGE_SIZE,
                Image.Resampling.BILINEAR
            )

            image_array = np.asarray(
                image,
                dtype=np.float32
            )

    except (UnidentifiedImageError, OSError) as error:

        raise ValueError(
            "File yang diberikan bukan gambar valid."
        ) from error

    # Normalisasi sesuai proses training CNN
    image_array = image_array / 255.0

    # Menambahkan dimensi batch
    image_array = np.expand_dims(
        image_array,
        axis=0
    )

    return image_array


# ==========================================
# FUNGSI PREDIKSI
# ==========================================

def predict_image(image_path):

    image_array = preprocess_image(image_path)

    predictions = model.predict(
        image_array,
        verbose=0
    )[0]

    predicted_index = int(
        np.argmax(predictions)
    )

    confidence = float(
        predictions[predicted_index]
    )

    predicted_class = CLASS_INFO[predicted_index]

    probabilities = []

    for index, probability in enumerate(predictions):

        probabilities.append({
            **CLASS_INFO[index],
            "probability": round(
                float(probability) * 100,
                2
            )
        })

    return {
        **predicted_class,
        "confidence": round(
            confidence * 100,
            2
        ),
        "probabilities": probabilities
    }