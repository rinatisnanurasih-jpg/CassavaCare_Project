
from pathlib import Path
from collections import Counter
import csv
import json

from PIL import Image, UnidentifiedImageError

# ==========================================
# 1. KONFIGURASI DATASET
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = (
    PROJECT_DIR
    / "data"
    / "cassava-leaf-disease-classification"
)

TRAIN_IMAGE_DIR = DATA_DIR / "train_images"

TRAIN_CSV = DATA_DIR / "train.csv"

LABEL_MAP_FILE = DATA_DIR / "label_num_to_disease_map.json"

TEST_IMAGE_DIR = DATA_DIR / "test_images"

IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
}

# ==========================================
# 2. MEMERIKSA KEBERADAAN FILE
# ==========================================

print("=" * 60)
print("PEMERIKSAAN DATASET CASSAVACARE")
print("=" * 60)

required_paths = [
    TRAIN_IMAGE_DIR,
    TRAIN_CSV,
    LABEL_MAP_FILE
]

for path in required_paths:

    if not path.exists():

        raise FileNotFoundError(
            f"File atau folder tidak ditemukan: {path}"
        )

print("\nSemua komponen dataset ditemukan.")

# ==========================================
# 3. MEMBACA PEMETAAN LABEL
# ==========================================

with open(
    LABEL_MAP_FILE,
    "r",
    encoding="utf-8"
) as file:

    label_map = json.load(file)

label_map = {
    int(key): value
    for key, value in label_map.items()
}

print("\nPEMETAAN KELAS")

for label, disease_name in sorted(label_map.items()):

    print(f"{label} = {disease_name}")

# ==========================================
# 4. MEMBACA FILE TRAIN.CSV
# ==========================================

records = []

with open(
    TRAIN_CSV,
    "r",
    encoding="utf-8-sig",
    newline=""
) as file:

    reader = csv.DictReader(file)

    required_columns = {"image_id", "label"}

    if not reader.fieldnames or not required_columns.issubset(
        set(reader.fieldnames)
    ):

        raise ValueError(
            "Kolom train.csv harus mencakup image_id dan label."
        )

    for row in reader:

        image_id = row["image_id"].strip()

        if not image_id:
            continue

        label = int(row["label"])

        if label not in label_map:
            raise ValueError(
                f"Label {label} tidak ditemukan di file pemetaan."
            )

        records.append({
            "image_id": image_id,
            "label": label
        })

print("\nINFORMASI LABEL")

print(f"Total data berlabel : {len(records)}")

# ==========================================
# 5. MENGHITUNG DISTRIBUSI KELAS
# ==========================================

label_counts = Counter(
    record["label"]
    for record in records
)

print("\nDISTRIBUSI DATA PER KELAS")

for label, disease_name in sorted(label_map.items()):

    total = label_counts.get(label, 0)

    percentage = (
        total / len(records) * 100
        if records else 0
    )

    print(
        f"{label} | {disease_name:<45} "
        f"| {total:>6} gambar "
        f"| {percentage:>6.2f}%"
    )

# ==========================================
# 6. MENGHITUNG GAMBAR DALAM FOLDER
# ==========================================

train_files = [
    path
    for path in TRAIN_IMAGE_DIR.iterdir()
    if path.is_file()
    and path.suffix.lower() in IMAGE_EXTENSIONS
]

print("\nINFORMASI FOLDER GAMBAR")

print(
    f"Jumlah gambar di train_images : {len(train_files)}"
)

print(
    f"Jumlah baris train.csv        : {len(records)}"
)

# ==========================================
# 7. MEMERIKSA GAMBAR YANG HILANG
# ==========================================

available_names = {
    path.name
    for path in train_files
}

missing_images = [
    record["image_id"]
    for record in records
    if record["image_id"] not in available_names
]

print("\nPEMERIKSAAN FILE")

print(
    f"Gambar yang tidak ditemukan : {len(missing_images)}"
)

if missing_images:

    print("Contoh gambar yang hilang:")

    for filename in missing_images[:10]:
        print("-", filename)

# ==========================================
# 8. MEMERIKSA GAMBAR CONTOH
# ==========================================

print("\nPEMERIKSAAN GAMBAR CONTOH")

sample_records = records[:20]

valid_samples = 0
invalid_samples = 0

for record in sample_records:

    image_path = (
        TRAIN_IMAGE_DIR
        / record["image_id"]
    )

    try:

        with Image.open(image_path) as image:

            image.verify()

        with Image.open(image_path) as image:

            width, height = image.size

            print(
                f"{record['image_id']} "
                f"| {width} x {height} "
                f"| Label {record['label']}"
            )

        valid_samples += 1

    except (
        OSError,
        ValueError,
        UnidentifiedImageError
    ):

        print(
            f"File rusak atau tidak dapat dibaca: "
            f"{record['image_id']}"
        )

        invalid_samples += 1

# ==========================================
# 9. MEMERIKSA TEST IMAGES
# ==========================================

if TEST_IMAGE_DIR.exists():

    test_files = [
        path
        for path in TEST_IMAGE_DIR.iterdir()
        if path.is_file()
        and path.suffix.lower() in IMAGE_EXTENSIONS
    ]

    print(
        f"\nJumlah gambar test_images: {len(test_files)}"
    )

else:

    print("\nFolder test_images tidak ditemukan.")

# ==========================================
# 10. RINGKASAN
# ==========================================

print("\n" + "=" * 60)
print("RINGKASAN PEMERIKSAAN")
print("=" * 60)

print(f"Total data berlabel       : {len(records)}")
print(f"Total file gambar         : {len(train_files)}")
print(f"Gambar hilang             : {len(missing_images)}")
print(f"Contoh gambar valid       : {valid_samples}")
print(f"Contoh gambar bermasalah  : {invalid_samples}")

if len(records) != len(train_files):

    print(
        "\nPERHATIAN: Jumlah gambar dan jumlah baris CSV berbeda."
    )

if missing_images or invalid_samples:

    print("\nDataset perlu diperiksa sebelum training.")

else:

    print("\nPemeriksaan awal dataset berhasil.")

print("=" * 60)