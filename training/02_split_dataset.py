
from pathlib import Path
from collections import defaultdict, Counter
import csv
import json
import random


# ==========================================
# 1. KONFIGURASI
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

SPLIT_DIR = DATA_DIR / "splits"

RANDOM_SEED = 42

TRAIN_RATIO = 0.70
VAL_RATIO = 0.15

VALID_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
}


# ==========================================
# 2. MEMERIKSA FILE
# ==========================================

print("=" * 60)
print("PEMBAGIAN DATASET CASSAVACARE")
print("=" * 60)

for path in [
    TRAIN_IMAGE_DIR,
    TRAIN_CSV,
    LABEL_MAP_FILE
]:
    if not path.exists():
        raise FileNotFoundError(
            f"File tidak ditemukan: {path}"
        )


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

print("\nJumlah kelas:", len(label_map))


# ==========================================
# 4. MEMBACA DATASET
# ==========================================

records = []
seen_images = set()

with open(
    TRAIN_CSV,
    "r",
    encoding="utf-8-sig",
    newline=""
) as file:

    reader = csv.DictReader(file)

    for row in reader:

        image_id = row["image_id"].strip()
        label = int(row["label"])

        if not image_id:
            raise ValueError("Ditemukan image_id kosong.")

        if image_id in seen_images:
            raise ValueError(
                f"Duplikasi image_id ditemukan: {image_id}"
            )

        if label not in label_map:
            raise ValueError(
                f"Label tidak dikenal: {label}"
            )

        image_path = TRAIN_IMAGE_DIR / image_id

        if image_path.suffix.lower() not in VALID_EXTENSIONS:
            raise ValueError(
                f"Format gambar tidak didukung: {image_id}"
            )

        if not image_path.is_file():
            raise FileNotFoundError(
                f"Gambar tidak ditemukan: {image_path}"
            )

        seen_images.add(image_id)

        records.append({
            "image_id": image_id,
            "label": label
        })


if not records:
    raise ValueError("Dataset tidak memiliki data.")


# ==========================================
# 5. MENGELOMPOKKAN BERDASARKAN LABEL
# ==========================================

grouped_records = defaultdict(list)

for record in records:

    grouped_records[record["label"]].append(record)


# ==========================================
# 6. PEMBAGIAN STRATIFIED
# ==========================================

rng = random.Random(RANDOM_SEED)

train_records = []
val_records = []
test_records = []

for label in sorted(label_map):

    class_records = grouped_records[label].copy()

    rng.shuffle(class_records)

    total = len(class_records)

    train_end = int(total * TRAIN_RATIO)

    val_end = train_end + int(total * VAL_RATIO)

    class_train = class_records[:train_end]

    class_val = class_records[train_end:val_end]

    class_test = class_records[val_end:]

    train_records.extend(class_train)
    val_records.extend(class_val)
    test_records.extend(class_test)

    print(
        f"{label_map[label]}:"
        f" Train={len(class_train)},"
        f" Val={len(class_val)},"
        f" Test={len(class_test)}"
    )


# ==========================================
# 7. MENGACAK HASIL PEMBAGIAN
# ==========================================

rng.shuffle(train_records)
rng.shuffle(val_records)
rng.shuffle(test_records)


# ==========================================
# 8. MENYIMPAN FILE CSV
# ==========================================

SPLIT_DIR.mkdir(parents=True, exist_ok=True)


def save_split(filename, data):

    output_path = SPLIT_DIR / filename

    with open(
        output_path,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=["image_id", "label"]
        )

        writer.writeheader()
        writer.writerows(data)

    print(
        f"Berhasil menyimpan: {output_path}"
    )


save_split(
    "train_split.csv",
    train_records
)

save_split(
    "validation_split.csv",
    val_records
)

save_split(
    "test_split.csv",
    test_records
)


# ==========================================
# 9. MEMERIKSA DISTRIBUSI DATA
# ==========================================

all_ids = (
    {item["image_id"] for item in train_records}
    | {item["image_id"] for item in val_records}
    | {item["image_id"] for item in test_records}
)

if len(all_ids) != len(records):
    raise RuntimeError(
        "Terdapat data yang hilang atau duplikasi antar subset."
    )

train_counter = Counter(
    item["label"] for item in train_records
)

val_counter = Counter(
    item["label"] for item in val_records
)

test_counter = Counter(
    item["label"] for item in test_records
)


print("\n" + "=" * 70)
print("HASIL PEMBAGIAN DATASET")
print("=" * 70)

print(
    f"{'KELAS':<43}"
    f"{'TRAIN':>9}"
    f"{'VAL':>8}"
    f"{'TEST':>8}"
)

for label, disease_name in sorted(label_map.items()):

    print(
        f"{disease_name:<43}"
        f"{train_counter[label]:>9}"
        f"{val_counter[label]:>8}"
        f"{test_counter[label]:>8}"
    )


print("-" * 70)

print(
    f"{'TOTAL':<43}"
    f"{len(train_records):>9}"
    f"{len(val_records):>8}"
    f"{len(test_records):>8}"
)

print("\nTotal seluruh data:", len(records))

print("RANDOM SEED:", RANDOM_SEED)

print("\nPembagian dataset berhasil.")

print("=" * 70)
